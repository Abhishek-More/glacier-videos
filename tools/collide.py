"""blender -b <take>.blend -P tools/collide.py   Fails if solid things pass through each other in any frame.
Groups come from solid() in blender/bathroom.py. Depth is measured without the ink outlines."""
from collections import defaultdict
from pathlib import Path
import json, sys
import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

LIMIT = .001
TOGETHER = [{'head', 'band'}, {'torso', 'skirt', 'armL', 'armR'}, {'armL', 'foreL', 'gloveL'}, {'armR', 'foreR', 'gloveR'}]
RESTING = [{'counter', 'cream'}, {'counter', 'pot'}, {'flakes', 'drips'}]

s = bpy.context.scene
rows = json.loads((Path(bpy.data.filepath).parent / 'tracks.json').read_text())
groups = defaultdict(list)
for o in s.objects:
    if 'solid' in o:
        groups[o['solid']].append(o)
        for m in o.modifiers:
            if m.type == 'SOLIDIFY' and m.use_flip_normals:
                m.show_viewport = False


def mesh(objects, graph):
    points, triangles, n = [], [], 0
    for o in objects:
        e = o.evaluated_get(graph)
        if abs(e.matrix_world.determinant()) < 1e-9:
            continue  # Hidden by a zero scale.
        m = e.to_mesh()
        a = np.empty(len(m.vertices) * 3, 'f')
        m.vertices.foreach_get('co', a)
        world = np.array(e.matrix_world)
        a = a.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3]
        m.calc_loop_triangles()
        t = np.empty(len(m.loop_triangles) * 3, 'i')
        m.loop_triangles.foreach_get('vertices', t)
        e.to_mesh_clear()
        if a[:, 2].max() < -5:
            continue  # Parked out of sight.
        points.append(a)
        triangles.append(t.reshape(-1, 3) + n)
        n += len(a)
    if points:
        a = np.vstack(points)
        return a, np.vstack(triangles), a.min(0), a.max(0)


def depth(a, tree, low, high):
    """How far the points of one mesh sit inside another."""
    worst = 0
    for v in a[((a > low) & (a < high)).all(1)]:
        q, normal, _, d = tree.find_nearest(V(v))
        if (V(v) - q).dot(normal) < 0:
            worst = max(worst, d)
    return worst


found = {}
for r in rows:
    s.frame_set(r['frame'])
    graph = bpy.context.evaluated_depsgraph_get()
    shapes = {k: m for k, v in groups.items() if (m := mesh(v, graph))}
    trees, names = {}, list(shapes)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if any({a, b} <= x for x in TOGETHER + RESTING) or b == a + ' case' or a == b + ' case':
                continue
            (pa, ta, la, ha), (pb, tb, lb, hb) = shapes[a], shapes[b]
            if (la > hb).any() or (lb > ha).any():
                continue
            for k, (p, t, *_) in ((a, shapes[a]), (b, shapes[b])):
                if k not in trees:
                    trees[k] = BVHTree.FromPolygons(p.tolist(), t.tolist())
            if not trees[a].overlap(trees[b]):
                continue
            d = max(depth(pa, trees[b], lb, hb), depth(pb, trees[a], la, ha))
            if d > LIMIT:
                n, worst, at = found.get((r['shot'], a, b), (0, 0, 0))
                found[r['shot'], a, b] = (n + 1, max(d, worst), r['frame'] if d > worst else at)
for (shot, a, b), (n, d, at) in found.items():
    print(f'HIT {shot}: {a} / {b}, {n} frames, {d * 1000:.1f} mm at frame {at}')
print('COLLIDE', 'FAILED' if found else 'ok', len(rows), 'frames,', len(groups), 'groups')
if found:
    sys.exit(1)
