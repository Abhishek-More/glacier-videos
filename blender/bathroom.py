"""Glow Theory bathroom, in metres. Call bathroom() in an empty Blender scene, then Pip in a robe with a full face.

Pip stands at the origin facing -Y, behind the counter. Cameras sit where the mirror would be.
"""
from math import cos, hypot, pi, sin, sqrt
from pathlib import Path
import random
import sys

import bmesh
import bpy
from mathutils import Color, Matrix, Quaternion as Q, Vector as V
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from character import add_pip, check_reach
from climbing import Z

HEAD = .184  # Radius of Pip's head.
GLOVE = .061
WRAP = HEAD + .021  # A towel pressed on the face clears the headband, beads and flakes.
COUNTER = .98
_mats = {}


def rgb(hexval):
    return (*Color(tuple(c / 255 for c in bytes.fromhex(hexval))).from_srgb_to_scene_linear(), 1)


def paint(name, hexval, rough=None, glow=0, alpha=1):
    """Flat ink when rough is None, otherwise a lit surface. glow adds emission."""
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = rgb(hexval)
    n = m.node_tree.nodes
    if rough is None:
        n.clear()
        e = n.new('ShaderNodeEmission')
        e.inputs[0].default_value = rgb(hexval)
        e.inputs[1].default_value = 1 + glow
        m.node_tree.links.new(e.outputs[0], n.new('ShaderNodeOutputMaterial').inputs[0])
    else:
        b = n['Principled BSDF'].inputs
        b['Base Color'].default_value = rgb(hexval)
        b['Roughness'].default_value = rough
        b['Emission Color'].default_value = rgb(hexval)
        b['Emission Strength'].default_value = glow
        b['Alpha'].default_value = alpha
        if alpha < 1:
            m.surface_render_method = 'BLENDED'
    _mats[name] = m
    return m


def outline():
    if 'Glow outline' not in _mats:
        m = paint('Glow outline', '0B0714')
        m.use_backface_culling = True
    return _mats['Glow outline']


def node(name, data=None, parent=None, at=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location, o.rotation_mode = parent, at, 'QUATERNION'
    return o


def solid(group, *objects):
    """Tag things that must not pass through other groups. tools/collide.py checks every frame."""
    for root in objects:
        for o in (root, *root.children_recursive):
            if o.type in ('MESH', 'CURVE'):
                o['solid'] = group
    return objects[0]


def geom(name, verts, faces, mat, parent=None, at=(0, 0, 0), bevel=0, ink=0, smooth=False, sub=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(data)
    bm.free()
    data.materials.append(mat)
    for f in data.polygons:
        f.use_smooth = smooth
    o = node(name, data, parent, at)
    if bevel:
        mod = o.modifiers.new('Radius', 'BEVEL')
        mod.width, mod.segments = bevel, 3
    if sub:
        mod = o.modifiers.new('Smooth', 'SUBSURF')
        mod.levels = mod.render_levels = sub
    if ink:
        inked(o, ink)
    return o


def inked(o, width=.004):
    """The same backface outline as Pip's."""
    o.data.materials.append(outline())
    mod = o.modifiers.new('Outline', 'SOLIDIFY')
    mod.thickness, mod.offset, mod.use_flip_normals = width, 1, True
    mod.material_offset = mod.material_offset_rim = len(o.data.materials) - 1
    return o


def box(name, at, size, mat, parent=None, bevel=0, ink=0):
    a, b, c = (v / 2 for v in size)
    verts = [(x, y, z) for z in (-c, c) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return geom(name, verts, faces, mat, parent, at, bevel, ink)


def lathe(name, profile, mat, parent=None, at=(0, 0, 0), ink=0, n=40):
    """Spin (radius, height) pairs around Z."""
    verts = [(r * cos(2 * pi * k / n), r * sin(2 * pi * k / n), z) for r, z in profile for k in range(n)]
    faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)
             for i in range(len(profile) - 1) for k in range(n)]
    faces += [tuple(range(n))[::-1], tuple(range((len(profile) - 1) * n, len(profile) * n))]
    return geom(name, verts, faces, mat, parent, at, ink=ink, smooth=True)


def orb(name, at, radius, mat, parent=None, ink=0, wobble=0, seed=0):
    r = radius if isinstance(radius, tuple) else (radius,) * 3
    rng = random.Random(seed)
    phase = [rng.uniform(0, 6) for _ in range(3)]
    verts, faces, n, m = [], [], 28, 16
    for i in range(1, m):
        a = pi * i / m
        for k in range(n):
            b = 2 * pi * k / n
            u = V((sin(a) * cos(b), sin(a) * sin(b), cos(a)))
            w = 1 + wobble * sin(5 * u.x + phase[0]) * sin(4 * u.y + phase[1]) * sin(5 * u.z + phase[2])
            verts.append([u[j] * r[j] * w for j in range(3)])
    verts += [(0, 0, r[2]), (0, 0, -r[2])]
    faces = [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(m - 2) for k in range(n)]
    faces += [(len(verts) - 2, k, (k + 1) % n) for k in range(n)]
    faces += [(len(verts) - 1, (m - 2) * n + (k + 1) % n, (m - 2) * n + k) for k in range(n)]
    return geom(name, verts, faces, mat, parent, at, ink=ink, smooth=True)


def tube(name, points, radius, mat, parent=None, at=(0, 0, 0), ink=0, closed=False):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = '3D', radius, 3, True
    s = c.splines.new('POLY')
    s.points.add(len(points) - 1)
    for p, q in zip(s.points, points):
        p.co = (*q, 1)
    s.use_cyclic_u = closed
    c.materials.append(mat)
    o = node(name, c, parent, at)
    return inked(o, ink) if ink else o


def tube_mesh(name, points, radius, mat):
    """A tapered line as a mesh, so it can be skinned."""
    n, last, verts = 6, len(points) - 1, []
    for k, p in enumerate(points):
        turn = (points[min(last, k + 1)] - points[max(0, k - 1)]).to_track_quat('Z', 'Y')
        r = radius * max(.15, sin(pi * min(1, .5 + .5 * k / last)))
        verts += [p + turn @ V((r * cos(2 * pi * j / n), r * sin(2 * pi * j / n), 0)) for j in range(n)]
    faces = [(k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j) for k in range(last) for j in range(n)]
    return geom(name, verts, faces, mat, smooth=True)


def text(body, at, size, mat, parent=None, depth=.0006):
    c = bpy.data.curves.new(body, 'FONT')
    c.body, c.size, c.extrude, c.align_x, c.align_y = body, size, depth, 'CENTER', 'CENTER'
    c.font = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf', check_existing=True)
    c.materials.append(mat)
    o = node(body, c, parent, at)
    o.rotation_quaternion = Q((1, 0, 0), pi / 2)
    return o


def area(name, at, aim, energy, size, hexval):
    light = bpy.data.lights.new(name, 'AREA')
    light.energy, light.shape, light.size, light.color = energy, 'DISK', size, rgb(hexval)[:3]
    o = node(name, light, None, at)
    o.rotation_quaternion = (V(aim) - V(at)).to_track_quat('-Z', 'Y')
    return o


def tiles(name, columns, rows, size, gap, colors, place, seed, lean=.02):
    """Hand-cut tiles in one mesh. place(u, v) puts a flat point on the wall; colours vary per tile."""
    rng = random.Random(seed)
    verts, faces, index = [], [], []
    w, h = size
    for i in range(columns):
        for j in range(rows):
            pick, tip, tilt, c = rng.randrange(len(colors)), rng.uniform(-lean, lean), rng.uniform(-lean, lean), .006
            for z, d in ((0, 0), (c, .008)):
                for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    x = i * (w + gap) + (z if a == 0 else w - z)
                    y = j * (h + gap) + (z if b == 0 else h - z)
                    verts.append(place(x, y, d + (tip * (a - .5) * w + tilt * (b - .5) * h if z else 0)))
            k = len(verts) - 8
            faces += [(k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5),
                      (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
            index += [pick] * 5
    o = geom(name, verts, faces, colors[0])
    for m in colors[1:]:
        o.data.materials.append(m)
    for f, m in zip(o.data.polygons, index):
        f.material_index = m
    return o


def bottle(at, body, cap, height=.16, radius=.034, parent=None, label=None, pump=False):
    root = node('Bottle', None, parent, at)
    r, h = radius, height
    lathe('Glass', [(r * .92, 0), (r, .008), (r, h * .72), (r * .82, h * .82), (r * .42, h * .87), (r * .42, h * .92)], body, root, ink=.0028)
    lathe('Cap', [(r * .5, h * .9), (r * .5, h * 1.06), (r * .42, h * 1.08)], cap, root, ink=.0028)
    if pump:
        tube('Neck', [(0, 0, h * 1.06), (0, 0, h * 1.24), (0, -r * 1.3, h * 1.22)], .006, cap, root, ink=.002)
    if label:
        lathe('Label', [(r * 1.012, h * .2), (r * 1.012, h * .56)], label, root)
    return root


def flower(at, mat, parent=None, size=.03):
    root = node('Flower', None, parent, at)
    for k in range(5):
        a = 2 * pi * k / 5
        orb('Petal', (size * cos(a), -.004, size * sin(a)), (size * .72, size * .3, size * .72), mat, root, ink=.002)
    orb('Heart', (0, -.012, 0), size * .5, paint('Butter', 'FFD77A'), root, ink=.002)
    return root


def clock(at):
    root = node('Clock', None, None, at)
    rim = lathe('Rim', [(.15, 0), (.165, .01), (.165, .03), (.145, .036)], paint('Apricot', 'FF9D6C', .35), root, ink=.005)
    dial = lathe('Dial', [(.143, .034), (.143, .038)], paint('Dial', 'FFF3E2'), root)
    for o in (rim, dial):
        o.rotation_quaternion = Q((1, 0, 0), pi / 2)
    for k in range(12):
        a = 2 * pi * k / 12
        box('Tick', (.118 * sin(a), -.039, .118 * cos(a)), (.007, .003, .026 if k % 3 == 0 else .012), paint('Aubergine ink', '2A1838'), root).rotation_quaternion = Q((0, 1, 0), a)
    hands = []
    for length, width in ((.07, .013), (.105, .009)):
        pivot = node('Hand', None, root, (0, -.043 - .004 * len(hands), 0))
        box('Pointer', (0, 0, length / 2 - .01), (width, .003, length), paint('Aubergine ink', '2A1838'), pivot, .001)
        hands.append(pivot)
    orb('Pin', (0, -.050, 0), .011, paint('Coral', 'FF6F61'), root)
    root['hands'] = [h.name for h in hands]
    return root


def set_clock(root, frame, minutes):
    for name, turn in zip(root['hands'], (minutes / 720, minutes / 60)):
        o = bpy.data.objects[name]
        o.rotation_quaternion = Q((0, 1, 0), 2 * pi * turn)
        o.keyframe_insert(data_path='rotation_quaternion', frame=frame)


def jar(parent=None, at=(0, 0, 0), open_=False):
    """Sixty dollar cream: origin at the base, label on -Y."""
    root = node('Cream', None, parent, at)
    glass = paint('Jar glass', 'FFA27E', .22, .16)
    gold = paint('Gold', 'F3C27A', .3, .16)
    lathe('Jar', [(.05, 0), (.058, .006), (.060, .02), (.060, .062), (.056, .07), (.048, .072)], glass, root, ink=.0035)
    lathe('Jar label', [(.0607, .017), (.0607, .056)], paint('Label', 'FFF6E8'), root)
    text('GLOW', (0, -.0625, .040), .024, paint('Aubergine ink', '2A1838'), root)
    text('very fancy cream', (0, -.0625, .0245), .0085, paint('Coral', 'FF6F61'), root)
    if open_:
        cream = paint('Cream', 'FFFDF6', .32, .5)
        lathe('Swirl', [(.049, .07), (.046, .077), (.034, .080), (.032, .088), (.019, .091), (.016, .099), (.003, .108)], cream, root, ink=.0028)
    else:
        lathe('Lid', [(.061, .072), (.064, .076), (.064, .101), (.058, .107)], gold, root, ink=.0035)
        orb('Knob', (0, 0, .112), (.014, .014, .009), gold, root, ink=.0028)
    return root


def price(parent, at):
    """A swing tag. Rotate the root to swing it."""
    root = node('Price', None, parent, at)
    tube('String', [(0, 0, 0), (.006, -.004, -.022), (0, -.006, -.04)], .0016, paint('Aubergine ink', '2A1838'), root)
    a, b, c = .066, .043, .02
    ring = [(-a, -b), (a, -b), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c)]
    geom('Tag', [(x, y, z - .082) for y in (-.003, .003) for x, z in ring],
         [tuple(range(6)), tuple(range(11, 5, -1))] + [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)],
         paint('Butter', 'FFD77A'), root, (0, -.006, 0), ink=.0035)
    text('$60', (0, -.0115, -.088), .056, paint('Aubergine ink', '2A1838'), root)
    return root


def cloth(name, width, height, mat, stripe, parent=None, at=(0, 0, 0), fold=.012, ink=.004, wrap=False):
    """A hanging towel with soft folds and two stripes, facing -Y."""
    nx, nz, verts, faces = 24, 20, [], []
    for y in (0, .016):
        for j in range(nz + 1):
            for i in range(nx + 1):
                u, v = i / nx - .5, j / nz
                verts.append((u * width * (1 - .06 * sin(pi * v)), y + fold * sin(u * 15 + .8 * v) * (1 - .5 * v), v * height - .012 * cos(u * 9) * (1 - v)))
    c, row = (nx + 1) * (nz + 1), nx + 1
    for j in range(nz):
        for i in range(nx):
            k = j * row + i
            faces += [(k, k + 1, k + row + 1, k + row), (c + k + row, c + k + row + 1, c + k + 1, c + k)]
    rim = [i for i in range(row)] + [j * row + nx for j in range(1, nz + 1)] + [nz * row + i for i in range(nx - 1, -1, -1)] + [j * row for j in range(nz - 1, 0, -1)]
    faces += [(a, c + a, c + b, b) for a, b in zip(rim, rim[1:] + rim[:1])]
    o = geom(name, verts, faces, mat, parent, at, smooth=True)
    o.data.materials.append(stripe)
    for k, f in enumerate(o.data.polygons):
        f.material_index = int(k // (2 * nx) in (3, 5))
    if wrap:  # The same towel curved round the head, with its back WRAP from the middle.
        o.shape_key_add(name='Flat')
        round_ = o.shape_key_add(name='Wrap')
        for k, v in enumerate(o.data.vertices):
            a = v.co.x / WRAP
            r = WRAP + (.012 if k < c else 0) + .0015 * (1 + sin(16 * a))
            round_.data[k].co = (r * sin(a), WRAP - r * cos(a), v.co.z)
    return inked(o, ink) if ink else o


def phone(parent=None):
    """Origin at the centre, screen on -Y. The video on it is soup."""
    root = node('Phone', None, parent)
    box('Case', (0, .003, 0), (.088, .012, .172), paint('Case', 'A48BE0', .4, .2), root, .005, .0035)
    box('Screen', (0, -.004, 0), (.078, .002, .16), paint('Screen', '3B2033'), root, .001)
    orb('Lens', (-.022, .012, .058), (.011, .004, .011), paint('Aubergine ink', '2A1838'), root)
    orb('Lens', (.004, .012, .058), (.011, .004, .011), paint('Aubergine ink', '2A1838'), root)
    ui = paint('Video UI', 'FFF6E8')
    box('Track', (0, -.0056, -.058), (.062, .001, .004), paint('Track', '8C6A85'), root)
    bar = node('Bar', None, root, (-.031, -.0062, -.058))
    bar.scale.x = .02
    box('Played', (.5, 0, 0), (1, .001, .004), paint('Coral', 'FF6F61'), bar)
    text('SOUP: PART 9', (0, -.006, .056), .0092, ui, root, .0002)
    dish = node('Soup', None, root, (0, -.006, .001))

    def disc(r, y, mat, x=0, z=0):
        return geom('Disc', [(x, y, z)] + [(x + r * cos(2 * pi * k / 40), y, z + r * sin(2 * pi * k / 40)) for k in range(40)],
                    [(0, k + 1, (k + 1) % 40 + 1) for k in range(40)], mat, dish)
    disc(.0362, 0, outline_flat())
    disc(.0348, -.0002, paint('Bowl', '8FD8D0'))
    disc(.0295, -.0004, paint('Broth edge', 'E07A2E'))
    disc(.0278, -.0006, paint('Broth', 'FFA63D'))
    for k in range(7):
        a, r = 2.4 * k, .006 + .0026 * k
        x, z = r * cos(a), r * sin(a)
        disc(.0052, -.0008 - k * .00005, paint('Carrot', 'FF6A2B') if k % 2 else paint('Pea', '86C35A'), x, z)
        disc(.0024, -.0012, paint('Carrot core', 'FFC07A') if k % 2 else paint('Pea light', 'C3E88D'), x, z)
    root['bar'], root['soup'] = bar.name, dish.name
    return root


def outline_flat():
    return paint('Aubergine ink', '2A1838')


def bathroom():
    s = bpy.context.scene
    r = s.render
    r.engine = 'BLENDER_EEVEE'
    s.eevee.taa_render_samples = 8
    s.eevee.shadow_ray_count = 3
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, 100, 24
    r.image_settings.color_mode, r.image_settings.compression = 'RGB', 10
    s.view_settings.view_transform = 'Standard'
    world = s.world = bpy.data.worlds.new('Evening')
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.23, .135, .25, 1)
    cam = s.camera = node('Portrait', bpy.data.cameras.new('Portrait'))
    cam.data.clip_start = .03
    cam.data.shift_y = -130 / 1920  # Captions sit at 1256 to 1378.

    plaster = paint('Plaster', '5B3A63', .85)
    wood = paint('Walnut', '7A4634', .55)
    gold = paint('Gold', 'F3C27A', .3, .16)
    white = paint('Porcelain', 'FFF1E6', .25, .2)
    rose = [paint(f'Tile {i}', c, .24) for i, c in enumerate(('B45C74', 'BE6A7E', 'A9546F', 'C67686', 'B1627C'))]
    cotton, peach, mint = paint('Cotton', 'FFE9DC', .9, .25), paint('Peach cotton', 'FF9D80', .9, .1), paint('Mint', '8FD8D0', .5, .12)
    lilac, coral = paint('Lilac', 'B79BEA', .5, .12), paint('Coral glass', 'FF7F6B', .3, .12)

    # Back wall: tiles to shoulder height, a rail, then plaster.
    back = 1.5
    box('Wall', (0, back + .06, 2), (7, .1, 5), plaster)
    box('Grout', (0, back + .006, .84), (7, .012, 1.68), paint('Grout', '6E3A54', .9))
    tiles('Zellige', 34, 10, (.150, .150), .009, rose, lambda x, z, d: (x - 2.7, back - d, z + .06), 4)
    box('Rail', (0, back - .02, 1.675), (7, .07, .045), wood, bevel=.01)
    for side in (-1, 1):
        box('Side wall', (side * 2.35, 0, 2), (.1, 6, 5), plaster)
        tiles('Side zellige', 24, 10, (.150, .150), .009, rose, lambda x, z, d, side=side: (side * (2.29 - d), x - 2.2, z + .06), 9 + side)
    tiles('Floor', 16, 16, (.29, .29), .008, [paint('Floor light', 'E9C9BE', .3), paint('Floor dark', '8B5673', .3)], lambda x, y, d: (x - 2.38, y - 2.6, d - .012), 2, .003)
    box('Subfloor', (0, 0, -.03), (7, 7, .03), paint('Grout', '6E3A54', .9))
    box('Ceiling', (0, 0, 3.3), (7, 7, .05), plaster)

    # Round window with a night sky.
    glass = lathe('Window', [(.36, 0), (.36, .01)], paint('Night', '2C3E7C', None, .1), at=(.98, back, 2.2))
    frame = tube('Window frame', [(.37 * cos(2 * pi * k / 48), 0, .37 * sin(2 * pi * k / 48)) for k in range(48)], .028, wood, at=(.98, back - .01, 2.2), closed=True)
    glass.rotation_quaternion = Q((1, 0, 0), pi / 2)
    box('Glazing', (.98, back - .02, 2.2), (.72, .02, .02), wood)
    box('Glazing', (.98, back - .02, 2.2), (.02, .02, .72), wood)
    orb('Moon', (1.1, back - .012, 2.33), (.075, .003, .075), paint('Moon', 'FFF0C2', None, .3))
    for x, z in ((.76, 2.4), (.86, 2.3), (.8, 2.07), (1.17, 2.12), (1.05, 2.0), (.9, 1.98), (1.24, 2.26)):
        orb('Star', (x, back - .013, z), (.007, .002, .007), paint('Moon', 'FFF0C2', None, .3))

    # Shelf: bottles, plant, candle, rolled towels.
    box('Shelf', (-.86, back - .11, 1.95), (1.02, .2, .035), wood, bevel=.008)
    for x in (-1.25, -.47):
        tube('Bracket', [(x, back, 1.80), (x, back - .1, 1.90), (x, back - .17, 1.93)], .009, gold)
    bottle((-1.27, back - .11, 1.967), lilac, gold, .20, .042, label=cotton)
    bottle((-1.15, back - .12, 1.967), mint, cotton, .15, .036, pump=True)
    bottle((-1.05, back - .10, 1.967), coral, gold, .24, .034, label=cotton)
    for k, (x, z) in enumerate(((-.86, .06), (-.73, .06), (-.795, .165))):
        roll = lathe('Rolled towel', [(.052, -.075), (.060, -.066), (.060, .066), (.052, .075)], (peach, cotton, mint)[k], at=(x, back - .11, 1.967 + z), ink=.003)
        roll.rotation_quaternion = Q((1, 0, 0), pi / 2)
        tube('Spiral', [(a * .0026 * cos(a), a * .0026 * sin(a), 0) for a in [j * .3 for j in range(66)]], .0022, wood, roll, (0, 0, .076))
    pot = lathe('Pot', [(.05, 0), (.072, .09), (.066, .095)], white, at=(-.5, back - .11, 1.967), ink=.003)
    rng = random.Random(3)
    leaf = [paint('Leaf', '4FA37A', .5, .05), paint('Leaf light', '7CC98F', .5, .05)]
    for k in range(17):  # Trailing plant.
        a, d = 2.4 * k, .5 + .5 * rng.random()
        stem = [V((.03 * cos(a), .03 * sin(a) * .5, .08)), V((.10 * d * cos(a), min(.05, .09 * d * sin(a)), .20 * d)), V((.19 * d * cos(a), min(.06, .15 * d * sin(a)), .10 - .28 * d * (k % 3)))]
        line = [stem[0] * (1 - u) ** 2 + stem[1] * 2 * u * (1 - u) + stem[2] * u * u for u in [j / 8 for j in range(9)]]
        tube('Stem', line, .003, leaf[0], pot)
        for j in (3, 5, 7, 8):
            q = orb('Leaf', line[j], (.027, .006, .017), leaf[(j + k) % 2], pot)
            q.rotation_quaternion = Q((0, 1, 0), rng.uniform(-1.2, 1.2)) @ Q((0, 0, 1), rng.uniform(-.6, .6))

    # Towel rail, bath with foam and a duck.
    tube('Towel rail', [(-1.32, back - .02, 1.44), (-1.32, back - .1, 1.44), (-.62, back - .1, 1.44), (-.62, back - .02, 1.44)], .012, gold)
    cloth('Hanging towel', .34, .58, cotton, peach, at=(-1.10, back - .125, .88), ink=.003)
    cloth('Hanging towel', .22, .40, mint, cotton, at=(-.77, back - .125, 1.06), ink=.003)
    rim = [(.62 * cos(2 * pi * k / 48), .34 * sin(2 * pi * k / 48), .62 + .05 * cos(2 * pi * k / 48) ** 2) for k in range(48)]
    tub = node('Tub', None, None, (1.18, 1.02, 0))
    body = lathe('Bath', [(.45, .1), (.52, .16), (.60, .40), (.62, .62)], white, tub, ink=.005)
    body.scale.y = .55
    tube('Bath rim', rim, .035, white, tub, closed=True, ink=.004)
    foam = paint('Foam', 'FFF8F4', .5, .22)
    for k in range(46):
        a, d = 2.4 * k, sqrt(k / 46)
        orb('Bubble', (.55 * d * cos(a), .27 * d * sin(a), .66 + .05 * (1 - d) + .02 * rng.random()), .045 + .045 * rng.random(), foam, tub)
    duck = node('Duck', None, tub, (-.30, -.20, .80))
    duck.rotation_quaternion = Q((0, 0, 1), -.5)
    yellow = paint('Duck yellow', 'FFD04D', .35, .2)
    orb('Duck body', (0, 0, 0), (.075, .055, .05), yellow, duck, ink=.004)
    orb('Duck head', (-.045, 0, .066), .04, yellow, duck, ink=.004)
    orb('Beak', (-.088, 0, .06), (.02, .018, .009), coral, duck, ink=.003)
    for y in (-.03, .03):
        orb('Duck eye', (-.068, y, .076), .007, outline_flat(), duck)

    # Counter with a basin, and small things on it.
    box('Cabinet', (0, -.66, .46), (3.1, .44, .92), paint('Cabinet', '4B7F86', .5), bevel=.012)
    for x in (-1.15, -.39, .39, 1.15):
        box('Door', (x, -.435, .46), (.70, .02, .76), paint('Door', '5A959B', .5), bevel=.01)
        orb('Handle', (x + .27, -.415, .52), .016, gold)
    stone = paint('Counter', 'F6D9C9', .4, .10)
    counter = box('Counter', (0, -.66, COUNTER - .03), (3.2, .54, .06), stone, bevel=.012, ink=.003)
    solid('counter', counter)
    lights(back)

    # The mirror wall. Only the side view shows it.
    wall = node('Mirror wall')
    box('Front wall', (0, -1.02, 2), (4.7, .1, 5), plaster, wall)
    box('Splash', (0, -.965, 1.1), (4.7, .012, .24), rose[1], wall)
    box('Mirror frame', (0, -.95, 1.83), (1.3, .05, 1.12), wood, wall, .02, .005)
    box('Mirror', (0, -.92, 1.83), (1.16, .012, .98), paint('Mirror', '9FB9D8', .08, .25), wall)
    for k in range(5):
        for x in (-.61, .61):
            orb('Bulb', (x, -.90, 1.43 + .2 * k), .032, paint('Bulb', 'FFE7B0', None, .8), wall)
    return cam, clock((-.02 + .30, back - .02, 2.28)), wall


def lights(back):
    area('Mirror key', (-.45, -1.55, 2.35), (0, .2, 1.4), 62, .55, 'FFD9B8')
    area('Fill', (1.3, -1.3, 1.7), (0, .4, 1.3), 22, .7, 'FFB3C4')
    area('Moonlight', (1.6, 1.1, 2.7), (-.2, .3, 1.1), 26, .5, '8FA9FF')
    area('Wall wash', (-.6, .55, 2.95), (-.7, back, 1.7), 34, .5, 'FFC08A')
    area('Bath glow', (1.2, .35, 2.4), (1.2, 1.2, .6), 16, .6, 'FFC6B0')
    for x, z in ((-.18, 2.62), (-1.62, 2.5)):
        cord = [(x, back - .28, 3.3), (x, back - .28, z + .1)]
        tube('Cord', cord, .005, outline_flat())
        lathe('Shade', [(.105, 0), (.09, .05), (.03, .10), (.015, .115)], paint('Shade', 'FF9D6C', .5, .25), at=(x, back - .28, z), ink=.004)
        orb('Globe', (x, back - .28, z - .012), .055, paint('Bulb', 'FFE7B0', None, .8))
        p = bpy.data.lights.new('Pendant', 'POINT')
        p.energy, p.color, p.shadow_soft_size = 7, rgb('FFC78F')[:3], .08
        node('Pendant', p, None, (x, back - .30, z - .1))


# ---------------------------------------------------------------- Pip

def on_head(x, z, lift=0):
    """A point on the front of the head, from the head centre. X is his left, which is screen right."""
    return V((x, -sqrt(max(1e-6, HEAD ** 2 - x * x - z * z)) - lift, z))


def decal(name, ring, mat, parent, lift=.002, about=None):
    """A flat shape wrapped onto the head. Its origin is its centre, so it can be scaled for blinks and talk."""
    cx, cz = about or (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring))
    base = on_head(cx, cz, lift)
    n, steps = len(ring), 5
    verts, faces = [V()], []
    for j in range(1, steps + 1):
        for i, (x, z) in enumerate(ring):
            verts.append(on_head(cx + (x - cx) * j / steps, cz + (z - cz) * j / steps, lift) - base)
            a, b = 1 + (j - 1) * n + i, 1 + (j - 1) * n + (i + 1) % n
            faces.append((0, a, b) if j == 1 else (a - n, a, b, b - n))
    return geom(name, verts, faces, mat, parent, base)


def oval(x, z, w, h, mat, parent, lift=.002, tilt=0):
    pts = []
    for k in range(40):
        a = 2 * pi * k / 40
        u, v = w * cos(a), h * sin(a)
        pts.append((x + u * cos(tilt) - v * sin(tilt), z + u * sin(tilt) + v * cos(tilt)))
    return decal('Oval', pts, mat, parent, lift)


def stroke(points, thick, mat, parent, lift=.003):
    """A line on the head whose origin is its centre."""
    c = V((sum(p[0] for p in points) / len(points), 0, sum(p[1] for p in points) / len(points)))
    base = on_head(c.x, c.z, lift)
    return tube('Stroke', [on_head(x, z, lift) - base for x, z in points], thick, mat, parent, base)


def bow(x, z, w, h, n=18):
    """Points along an arch: h above zero is a hill."""
    return [(x + w * (2 * k / n - 1), z + h * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1)]


class Pip:
    """Pip in a robe and spa headband. Pose with stand() and hand(), then face(). Every call keys every frame."""
    eyes = ('open', 'happy', 'shut')
    mouths = ('flat', 'sad', 'smile', 'grin', 'oh', 'wobble')

    def __init__(self):
        s = bpy.context.scene
        self.o = o = add_pip(s, 'beauty', shirt='#FFB09A')
        self.rig = o['Climber | rig']
        self.bones = self.rig.pose.bones
        self.arm = self.bones['upperarm_L'].length + self.bones['lowerarm_L'].length - .006
        self.wrist = {k: o['Wrist.' + k].location.copy() for k in 'LR'}
        # Centre each glove on its grip so a hand goal is where the palm is.
        for k in 'LR':
            g = o['Glove.' + k]
            mid = g.matrix_world @ (sum(map(V, g.bound_box), V()) / 8)
            self.wrist[k] = self.rig.matrix_world @ self.bones['hand_' + k].head - mid
            o['Wrist.' + k].location = self.wrist[k]
        self._head()
        self._robe()
        solid('head', o['Pip | head'])
        solid('torso', o['Pip | kit'])
        for k in 'LR':
            solid('glove' + k, o['Glove.' + k])

    def _head(self):
        s, o = bpy.context.scene, self.o
        sw = self.swivel = o['Head | swivel']
        stand = sw.matrix_world.copy()
        sw.constraints['Copy Rotation'].mute = True
        sw.rotation_mode = 'QUATERNION'
        s.view_layers[0].update()
        sw.matrix_world = stand
        s.view_layers[0].update()
        self.neutral = sw.rotation_quaternion.copy()
        for c in sw.children:
            if not c.name.startswith('Pip | head'):
                c.hide_render = c.hide_viewport = True
        h = o['Pip | head']
        middle = h.matrix_world @ (sum(map(V, h.bound_box), V()) / 8)
        f = self.mount = node('Face', None, sw)
        s.view_layers[0].update()
        f.matrix_world = Matrix.Translation(middle)
        s.view_layers[0].update()

        ink, paper = paint('Face ink', '0B0714'), paint('Face white', 'FFFFFF')
        iris, blush, deep = paint('Iris', '6B4A8C'), paint('Blush', 'FFB3A6'), paint('Blush line', 'F08A80')
        self.parts = {}
        for side in (-1, 1):
            x = .070 * side
            eye = node('Eye', None, f, on_head(x, -.012))
            for ax, az, w, hgt, m, lift in ((0, 0, .0245, .034, ink, .003), (0, -.014, .0165, .0135, iris, .004),
                                            (-.007, .013, .0092, .0105, paper, .0052), (.008, -.012, .0042, .0044, paper, .0052)):
                q = oval(x + ax, -.012 + az, w, hgt, m, f, lift)
                q.parent, q.location = eye, q.location - eye.location
            shut = [stroke(bow(x, -.018, .025, -.012), .0050, ink, f)]
            happy = [stroke(bow(x, -.030, .025, .026), .0062, ink, f)]
            brow = stroke(bow(x, .043, .021, .008), .0046, ink, f, .004)
            cheek = [oval(.108 * side, -.060, .027, .014, blush, f, .0022)]
            cheek += [stroke([(.108 * side + d - .003, -.066), (.108 * side + d + .003, -.055)], .0017, deep, f, .003) for d in (-.010, 0, .010)]
            self.parts[side] = dict(open=[eye], shut=shut, happy=happy, brow=brow, cheek=cheek)
        tongue = paint('Tongue', 'FF7F78')
        smile = [(.030 * cos(a), -.062 + (.004 if a < pi else .036) * sin(a)) for a in [2 * pi * k / 40 for k in range(40)]]
        self.lips = dict(
            flat=[stroke(bow(0, -.066, .017, 0), .0050, ink, f)],
            sad=[stroke(bow(0, -.078, .021, .013), .0052, ink, f)],
            smile=[stroke(bow(0, -.058, .024, -.014), .0052, ink, f)],
            grin=[decal('Grin', smile, ink, f, .003), oval(0, -.086, .015, .007, tongue, f, .0045)],
            oh=[oval(0, -.074, .013, .017, ink, f, .003), oval(0, -.081, .008, .007, tongue, f, .0045)],
            wobble=[stroke([(.026 * (k / 12 - 1), -.070 + .0055 * sin(k * .8)) for k in range(25)], .0050, ink, f)])
        # Terry headband with a bow.
        band = paint('Headband', 'FF8E9E')
        shade = paint('Headband shade', 'D9637E')
        tilt = Q((1, 0, 0), -.30)
        for r, z0, z1, m in ((HEAD + .008, .052, .108, outline_flat()), (HEAD + .011, .057, .103, band), (HEAD + .0118, .057, .068, shade)):
            n, verts, faces = 64, [], []
            for z in (z0, (z0 + z1) / 2, z1):
                verts += [tilt @ V((sqrt(r * r - z * z) * cos(2 * pi * k / n), sqrt(r * r - z * z) * sin(2 * pi * k / n), z)) for k in range(n)]
            faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in (0, 1) for k in range(n)]
            solid('band', geom('Headband', verts, faces, m, f, smooth=True))
        tie = node('Bow', None, f, (.052, -.085, .185))
        tie.rotation_quaternion = Q((0, 1, 0), .26)
        for side in (-1, 1):
            loop = orb('Loop', (.047 * side, 0, .006), (.045, .020, .033), band, tie, ink=.0045)
            loop.rotation_quaternion = Q((0, 1, 0), -.32 * side)
            orb('Crease', (.030 * side, -.020, .004), (.012, .003, .006), shade, tie)
        orb('Bow knot', (0, -.008, 0), (.017, .019, .019), band, tie, ink=.0045)

        solid('band', tie)
        # Dry skin: jittered cells, drawn as cracks, with a few lifting flakes.
        rng = random.Random(11)
        crack, dull = paint('Crack', '7E5F5C'), paint('Dry patch', 'F1DDCB')
        size, point = .042, {}

        def corner(i, j):
            if (i, j) not in point:
                point[i, j] = (i * .5 * size + rng.uniform(-.008, .008), j * .45 * size + rng.uniform(-.008, .008))
            return point[i, j]
        clear = [(.070, -.012, .040, .047), (-.070, -.012, .040, .047), (0, -.070, .036, .025), (.07, .046, .029, .015), (-.07, .046, .029, .015)]
        self.cracks = node('Cracks', None, f)
        for side in (-1, 1):
            oval(.112 * side, -.066, .040, .036, dull, self.cracks, .0014)
        oval(0, .036, .034, .022, dull, self.cracks, .0014)
        oval(.01, -.128, .046, .020, dull, self.cracks, .0014)
        for i in range(-9, 10):
            for j in range(-9, 6):
                for di, dj in ((1, 0), (0, 1)):
                    if (di and (i + 2 * j) % 3 == 0) or (dj and (i + j) % 2):  # Uneven bricks, not a grid.
                        continue
                    (ax, az), (bx, bz) = corner(i, j), corner(i + di, j + dj)
                    mx, mz = (ax + bx) / 2, (az + bz) / 2
                    if any(hypot(q[0], q[1]) > .164 or q[1] > .062 for q in ((ax, az), (bx, bz))):
                        continue
                    if any(((x - cx) / rw) ** 2 + ((z - cz) / rh) ** 2 < 1 for cx, cz, rw, rh in clear for x, z in ((ax, az), (bx, bz), (mx, mz))):
                        continue
                    k = V((bz - az, ax - bx)) * rng.uniform(-.16, .16)
                    stroke([(ax, az), (mx + k.x, mz + k.y), (bx, bz)], rng.uniform(.0013, .0027), crack, self.cracks, .0016)
        self.scabs = node('Peeling', None, f)
        for x, z, a in ((.128, -.040, .4), (.100, -.096, -.5), (-.118, -.034, 2.5), (-.098, -.100, 3.5), (.018, .030, 1.2), (-.03, -.122, 4.2), (.135, -.075, 0)):
            out = on_head(x, z).normalized()
            q = flake(self.scabs, on_head(x, z, .004), .013)
            q.rotation_quaternion = out.to_track_quat('Z', 'Y') @ Q((0, 0, 1), a) @ Q((1, 0, 0), .45)
        # Water beads and cream streaks sit on the same cheeks.
        self.beads = node('Beads', None, f)
        for x, z, r in ((.105, -.050, .0095), (.125, -.080, .007), (.088, -.098, .0085), (-.108, -.052, .0085), (-.125, -.084, .0095), (-.080, -.104, .0065),
                        (.030, .034, .0075), (-.028, .040, .006), (.040, -.128, .0075), (-.030, -.135, .0065), (.142, -.030, .006), (-.142, -.036, .0065)):
            bead(self.beads, on_head(x, z), r)
        cream = paint('Cream', 'FFFDF6', .32, .5)
        self.cream = []
        for side in (-1, 1):
            blob = node('Cream streak', None, f, on_head(.110 * side, -.068))
            for k in range(3):
                pts = bow(.112 * side + .004 * k, -.048 - .019 * k, .031 - .005 * k, .007)
                q = tube('Smear', [on_head(x, z, .003) - blob.location for x, z in pts], .0095 - .001 * k, cream, blob, ink=.0022)
            self.cream.append(blob)

    def _robe(self):
        """Parts drawn in the rest pose and skinned to the same bones as the shirt."""
        kit, rest = self.o['Pip | kit'], self.rig.data.bones
        collar, robe, dark = paint('Robe trim', 'FFF3EA'), paint('Robe', 'FFB09A'), paint('Robe shade', 'E0806F')
        bm = bmesh.new()  # No shorts or waistband under the robe, so none can poke through it.
        bm.from_mesh(kit.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in (0, 1, 2)], context='FACES')
        # The fitted shirt becomes a loose top, fullest just above the belt.
        loose = ((1.0, 1.0), (1.08, 1.06), (1.12, 1.24), (1.2, 1.34), (1.28, 1.29), (1.4, 1.10), (1.46, 1.0), (2, 1.0))
        for v in bm.verts:
            (z0, f0), (z1, f1) = next((p, q) for p, q in zip(loose, loose[1:]) if v.co.z <= q[0])
            f = f0 + (f1 - f0) * (v.co.z - z0) / (z1 - z0)
            v.co.x *= f
            v.co.y = .01 + (v.co.y - .01) * (1 + .5 * (f - 1))
        bm.to_mesh(kit.data)
        skin = BVHTree.FromBMesh(bm)
        bm.free()
        kit.data.materials[4] = robe  # The shirt's painted side shadow and hem.

        def wear(o, weight):
            for v in o.data.vertices:
                for name, w in weight(v.co):
                    (o.vertex_groups.get(name) or o.vertex_groups.new(name=name)).add([v.index], w, 'REPLACE')
            mod = o.modifiers.new('Armature', 'ARMATURE')
            mod.object = self.rig
            o.modifiers.move(len(o.modifiers) - 1, 0)
            o.parent = self.o['Move climber']
            return o

        def torso(co):
            z = [('pelvis', 1.02), ('spine01', 1.12), ('spine02', 1.23), ('spine03', 1.36)]
            near = sorted(z, key=lambda p: abs(p[1] - co.z))[:2]
            d = [1 / (.01 + abs(p[1] - co.z)) for p in near]
            return [(p[0], w / sum(d)) for p, w in zip(near, d)]

        def hips(co):
            return [('pelvis', 1)]

        def front(x, z, lift):
            hit = skin.ray_cast(V((x, -2, z)), V((0, 1, 0)))[0]
            return V((x, (hit.y if hit else -.10) - lift, z))

        # Shawl collar: one padded roll from behind the neck down each side, his left over his right.
        path = [(0, .098, 1.560), (.070, .070, 1.566), (.100, .010, 1.560), (.104, -.055, 1.520), (.090, None, 1.44),
                (.058, None, 1.345), (.012, None, 1.235), (-.045, None, 1.14), (-.080, None, 1.090)]
        out = [(0, .8, .6), (.45, .5, .75), (.6, 0, .8), (.3, -.7, .65)] + [(0, -1, 0)] * 5
        wide = (.026, .028, .031, .036, .042, .043, .038, .031, .027)

        def along(rows, u):
            """A smooth curve through evenly spaced rows."""
            k = min(len(rows) - 2, int(u * (len(rows) - 1)))
            t = u * (len(rows) - 1) - k
            a, b, c, d = (V(rows[max(0, min(len(rows) - 1, i))]) for i in range(k - 1, k + 3))
            return b + (c - a) * t / 2 + (a - 2.5 * b + 2 * c - d / 2) * t * t + (1.5 * (b - c) + (d - a) / 2) * t ** 3
        for side in (-1, 1):
            rows = [V((side * x, y, z)) if y is not None else front(side * x, z, 0) for x, y, z in path]
            verts, faces, n, m = [], [], 48, 14
            for k in range(n + 1):
                u = k / n
                c, normal = along(rows, u), along([(side * x, y, z) for x, y, z in out], u).normalized()
                run = (along(rows, min(1, u + .01)) - along(rows, max(0, u - .01))).normalized()
                across, w = run.cross(normal).normalized(), along([(w, 0, 0) for w in wide], u).x
                lift = (.010 + (.011 if side > 0 else 0) * min(1, max(0, (u - .4) * 5))) * min(1, (1.03 - u) * 7)  # Tucked under the belt.
                for j in range(m):
                    t = 2 * pi * j / m
                    p = c + across * w * cos(t)
                    if c.z < 1.46:
                        p.y = front(p.x, p.z, 0).y
                    verts.append(p + normal * (lift + .011 * sin(t)))
            faces = [(k * m + j, k * m + (j + 1) % m, (k + 1) * m + (j + 1) % m, (k + 1) * m + j) for k in range(n) for j in range(m)]
            faces += [tuple(range(m)), tuple(range(n * m, n * m + m))]
            inked(solid('torso', wear(geom('Collar', verts, faces, collar, smooth=True), torso)), .0042)
        # The gap between the two sides shows Pip, who is ink like his neck.
        gap = [(1.235 + .0275 * k, min(.100, .012 + .42 * .0275 * k)) for k in range(11)]
        verts = [front(x * w / 4, z, .011) for z, w in gap for x in range(-4, 5)] + [V((.100 * x / 4, -.045 + .02 * abs(x) / 4, 1.572)) for x in range(-4, 5)]
        verts += [V((.085 * x / 4, .060, 1.572)) for x in range(-4, 5)]
        faces = [(k * 9 + j, k * 9 + j + 1, k * 9 + j + 10, k * 9 + j + 9) for k in range(12) for j in range(8)]
        wear(geom('Chest', verts, faces, paint('Face ink', '0B0714'), smooth=True), torso)

        def patch(name, x0, x1, z0, z1, m, lift):
            verts = [front(x0 + (x1 - x0) * i / 4, z0 + (z1 - z0) * j / 4, lift) for j in range(5) for i in range(5)]
            faces = [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in range(4) for i in range(4)]
            o = wear(geom(name, verts, faces, m, smooth=True), torso)
            o.modifiers.new('Body', 'SOLIDIFY').thickness = .006
            inked(o, .0030)
        patch('Pocket', .082, .148, 1.185, 1.262, robe, .008)
        patch('Pocket band', .079, .151, 1.250, 1.272, collar, .013)
        for x, z, dx, h in ((-.150, 1.125, -.012, .060), (-.118, 1.120, -.004, .040), (.060, 1.120, .006, .045), (.110, 1.120, .012, .065), (.150, 1.125, .012, .040)):
            wear(tube_mesh('Gather', [front(x + dx * k / 6, z + h * k / 6, .002) for k in range(7)], .0022, dark), torso)
        # Wide sleeves with deep turned-back cuffs.
        for k in 'LR':
            for name, u0, u1, r0, r1, m in (('upperarm_', .02, 1.04, .049, .058, robe), ('lowerarm_', -.04, .62, .057, .065, robe), ('lowerarm_', .46, .73, .070, .073, collar)):
                b = rest[name + k]
                a, d = b.head_local, b.tail_local - b.head_local
                turn = d.to_track_quat('Z', 'Y')
                n = 24
                prof = [(.0, u0), (r0 * .8, u0), (r0, u0 + .04), (r1, u1 - .03), (r1 * .88, u1), (.0, u1 - .02)]
                verts = [a + d * u + turn @ V((r * cos(2 * pi * j / n), r * sin(2 * pi * j / n), 0)) for r, u in prof for j in range(n)]
                faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
                o = geom('Sleeve', verts, faces, m, smooth=True)
                solid(('arm' if name[0] == 'u' else 'fore') + k, wear(o, lambda co, g=name + k: [(g, 1)]))
                inked(o, .0045)
            # A round elbow hides the joint between the two sleeves.
            o = orb('Elbow', (0, 0, 0), .061, robe)
            for v in o.data.vertices:
                v.co += rest['lowerarm_' + k].head_local
            solid('fore' + k, wear(o, lambda co, g='lowerarm_' + k: [(g, 1)]))
            inked(o, .0045)
        # Skirt, hem and belt. The waist follows the body, then the skirt opens into an oval with soft folds.
        n = 72

        def around(a, lift, open_, z=1.10):
            u = V((cos(a), sin(a), 0))
            body = (skin.ray_cast(u * 2 + V((0, .01, z)), -u)[0] - V((0, .01, z))).length
            oval = .25 * .215 / hypot(.215 * cos(a), .25 * sin(a))
            return u * (body * (1 - open_) + oval * open_ + lift + .008 * open_ * sin(11 * a)) + V((0, .01 - .05 * open_, 0))  # Room for the knees in front.

        def spread(z):
            """How far the skirt has opened at a height."""
            return max(0, min(1, (1.06 - z) / .40)) ** .7
        for name, prof, m in (('Skirt', [(.004, 1.09), (.010, 1.04), (.012, .98), (.014, .90), (.015, .82), (.016, .74), (.017, .64), (.018, .52), (.008, .515)], robe),
                              ('Hem', [(.016, .59), (.026, .585), (.027, .515), (.010, .505)], collar), ('Belt', [(.008, 1.042), (.029, 1.047), (.033, 1.076), (.029, 1.106), (.004, 1.112)], dark)):
            verts = [around(2 * pi * j / n, lift, 0 if name == 'Belt' else spread(z)) + V((0, 0, z)) for lift, z in prof for j in range(n)]
            faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]
            o = geom(name, verts, faces, m, smooth=True)
            solid('skirt', wear(o, hips))
            inked(o, .0045)

        def on_skirt(a, z, lift):
            return around(a, .014 + lift, spread(z)) + V((0, 0, z))
        # The front edge carries the collar's line on down to the hem.
        verts = [on_skirt(-pi / 2 - .42 + .16 * i / 3 - .10 * k / 16, 1.05 - .50 * k / 16, .006) for k in range(17) for i in range(4)]
        faces = [(k * 4 + i, k * 4 + i + 1, k * 4 + i + 5, k * 4 + i + 4) for k in range(16) for i in range(3)]
        o = wear(geom('Front edge', verts, faces, collar, smooth=True), hips)
        o.modifiers.new('Body', 'SOLIDIFY').thickness = .006
        inked(o, .0038)
        for a, h in ((-2.55, .16), (-2.2, .10), (-1.25, .12), (-.95, .20), (-.6, .13)):
            wear(tube_mesh('Fold', [on_skirt(a + .03 * k / 8, 1.04 - h * k / 8, .002) for k in range(9)], .0022, dark), hips)
        # Belt tied in a bow with two loose ends.
        x, y = -.030, around(-pi / 2, .039, 0).y
        for side in (-1, 1):
            rows, w = [], .017
            for k in range(9):
                u = k / 8
                c = V((x + side * (.010 + .040 * u ** .8), 0, 1.065 - (.175 + .025 * side) * u))
                c.y = min(y - .004, around(-pi / 2 + .2 * side, .030, spread(c.z)).y) - (.004 if side > 0 else 0)
                rows += [c + V((-w * (.7 + .5 * u), 0, .006 * side * u)), c + V((w * (.7 + .5 * u), 0, -.006 * side * u))]
            o = wear(geom('Belt end', rows, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(8)], dark, smooth=True), hips)
            o.modifiers.new('Body', 'SOLIDIFY').thickness = .007
            inked(o, .0040)
            for name, at, r, m, tip in (('Belt loop', (.046, -.004, -.004), (.043, .015, .024), dark, .0042), ('Loop crease', (.036, -.019, -.004), (.018, .002, .0045), paint('Belt crease', 'B85C55'), 0)):
                o = orb(name, (0, 0, 0), r, m)
                droop = Q((0, 1, 0), .30 * side)
                for v in o.data.vertices:
                    v.co = V((x, y, 1.076)) + droop @ (v.co + V((side * at[0], at[1], at[2])))
                wear(o, hips)
                if tip:
                    inked(o, tip)
        o = orb('Belt knot', (0, 0, 0), (.018, .017, .021), dark)
        for v in o.data.vertices:
            v.co += V((x, y - .010, 1.076))
        inked(wear(o, hips), .0042)
        # Slippers instead of climbing shoes.
        for name, o in self.o.items():
            if name.startswith(('Climbing shoe', 'Upper', 'Shoe rand', 'Velcro', 'Heel loop')):
                o.hide_render = o.hide_viewport = True
        for k in 'LR':
            b = rest['foot_' + k].head_local
            for at, r, m in ((V((0, -.075, -.052)), (.066, .125, .040), robe), (V((0, -.125, -.030)), (.058, .060, .042), collar)):
                o = orb('Slipper', (0, 0, 0), r, m)
                for v in o.data.vertices:
                    v.co += b + at
                wear(o, lambda co, g='foot_' + k: [(g, 1)])
                inked(o, .0045)

    # -------- posing
    def stand(self, frame, t, at=(0, 0), heading=0, lean=0, tilt=0, low=0, still=1):
        """Breathing and weight shift, feet planted."""
        o, b = self.o, sin(2.1 * t) * still
        self.root, self.turn = V((*at, 0)), Q(Z, heading)
        key(o['Move climber'], frame, self.root, self.turn)
        hips = V((.012 * b, .006 * sin(1.3 * t) * still, .955 + .004 * sin(2.7 * t) * still - low))
        key(o['Hips'], frame, hips, Q((0, 1, 0), tilt + .012 * b) @ Q((1, 0, 0), lean + .010 * sin(2.7 * t) * still))
        plants = {}
        for i, k in enumerate('LR'):
            g = 1 - 2 * i
            foot = V((.15 * g, 0, 0))
            key(o['Pivot.' + k], frame, foot, Q(Z, .14 * g))
            key(o['Knee guide.' + k], frame, hips + V((.16 * g, -.6, -.4)))
            key(o['Elbow guide.' + k], frame, hips + V((.62 * g, .10, .12)))
            plants['Pivot.' + k] = list(self.root + self.turn @ foot)
        bpy.context.view_layer.update()
        self.idle = {k: hips + V(((1 - 2 * i) * .27, -.10, .02 + .006 * sin(2.7 * t + i))) for i, k in enumerate('LR')}
        return plants

    def hand(self, k, frame, goal=None, elbow=None):
        """Put a palm at goal, in Pip's own space. The glove continues the forearm."""
        o = self.o
        goal = V(goal) if goal is not None else self.idle[k]
        if elbow is not None:
            key(o['Elbow guide.' + k], frame, V(elbow))
        grip, base, rot = o['Grip.' + k], self.wrist[k], Q()
        inv = o['Move climber'].matrix_world.inverted()
        for _ in range(9):
            bpy.context.view_layer.update()
            shoulder = inv @ (self.rig.matrix_world @ self.bones['upperarm_' + k].head)
            reach = goal + rot @ base - shoulder
            at = goal + reach * (self.arm / reach.length - 1) if reach.length > self.arm else goal
            key(grip, frame, at, rot)
            bpy.context.view_layer.update()
            bend = inv @ (self.rig.matrix_world @ self.bones['lowerarm_' + k].head)
            rot = rot.slerp((-base).rotation_difference(at - bend), .8)
        key(grip, frame, at, rot)
        bpy.context.view_layer.update()
        return self.root + self.turn @ at

    def look(self, frame, yaw=0, pitch=0, roll=0):
        """Positive yaw turns to his left (screen right), positive pitch looks down."""
        key(self.swivel, frame, rotation=Q(Z, yaw) @ Q((1, 0, 0), pitch) @ Q((0, 1, 0), roll) @ self.neutral)
        bpy.context.view_layer.update()

    def on_face(self, x, z, lift=0):
        """A point on the skin, in Pip's own space. Call after look()."""
        bpy.context.view_layer.update()
        return self.o['Move climber'].matrix_world.inverted() @ (self.mount.matrix_world @ on_head(x, z, lift))

    def around(self, turn, z, distance):
        """A point beside the head, in Pip's own space: turn radians to his left of straight ahead, z from the middle."""
        bpy.context.view_layer.update()
        middle = self.o['Move climber'].matrix_world.inverted() @ self.mount.matrix_world.translation
        return middle + Q(Z, turn) @ V((0, -distance, z))

    def touch(self, x, z, gap=0):
        """Where a palm rests against the skin at (x, z), without sinking in. Call after look()."""
        bpy.context.view_layer.update()
        out = on_head(x, z).normalized() * (HEAD + GLOVE + gap)
        return self.o['Move climber'].matrix_world.inverted() @ (self.mount.matrix_world @ out)

    def face(self, frame, t, eyes='open', mouth='flat', brow=0, glance=(0, 0), wide=1, dry=0, beads=0, cream=(0, 0), blush=1, peel=None):
        """brow above zero worries, below zero frowns. dry, beads and cream run 0 to 1."""
        blink = max(0, 1 - abs((t + .4) % 2.7 - 1.35) / .085)
        for side, p in self.parts.items():
            for name in self.eyes:
                for q in p[name]:
                    on = name == eyes
                    q.scale = (1, 1, max(.06, 1 - .94 * blink) * wide) if on and name == 'open' else (on,) * 3
                    q.keyframe_insert(data_path='scale', frame=frame)
            eye = p['open'][0]
            x, z = .070 * side + glance[0], -.012 + glance[1]
            key(eye, frame, on_head(x, z))
            b = p['brow']
            key(b, frame, on_head(.070 * side, .040 + .008 * abs(brow) + .010 * (wide - 1), .004), Q((0, 1, 0), side * .42 * brow))
            for q in p['cheek']:
                q.scale = (blush,) * 3
                q.keyframe_insert(data_path='scale', frame=frame)
        for name, parts in self.lips.items():
            for q in parts:
                q.scale = (name == mouth,) * 3
                q.keyframe_insert(data_path='scale', frame=frame)
        # Cracks close by sinking into the head.
        for o, on in ((self.cracks, dry), (self.scabs, dry if peel is None else peel), (self.beads, beads)):
            o.scale = (.955 + .045 * on,) * 3 if on > .01 else (0, 0, 0)
            o.keyframe_insert(data_path='scale', frame=frame)
        for o, on in zip(self.cream, cream):
            o.scale = (on,) * 3
            o.keyframe_insert(data_path='scale', frame=frame)

    def check(self, frame):
        bpy.context.view_layer.update()
        check_reach(self.o, frame)


def key(o, frame, at=None, rotation=None, scale=None):
    if at is not None:
        o.location = at
        o.keyframe_insert(data_path='location', frame=frame)
    if rotation is not None:
        o.rotation_quaternion = rotation
        o.keyframe_insert(data_path='rotation_quaternion', frame=frame)
    if scale is not None:
        o.scale = scale if isinstance(scale, tuple) else (scale,) * 3
        o.keyframe_insert(data_path='scale', frame=frame)


def flake(parent, at, size):
    """A curled chip of dry skin."""
    n, verts, faces = 7, [], []
    rng = random.Random(round(size * 1e5) + len(bpy.data.objects))
    ring = [(size * rng.uniform(.65, 1.1) * cos(2 * pi * k / n), size * rng.uniform(.65, 1.1) * sin(2 * pi * k / n)) for k in range(n)]
    verts = [V((0, 0, 0))] + [V((x, y, 9 * (x * x + y * y))) for x, y in ring]
    faces = [(0, k + 1, (k + 1) % n + 1) for k in range(n)]
    o = geom('Flake', verts, faces, paint('Flake', 'FFF4E6'), parent, at)
    mod = o.modifiers.new('Body', 'SOLIDIFY')
    mod.thickness = size * .12
    return inked(o, .0018)


def bead(parent, at, r):
    """A water bead lying on a surface that faces -Y."""
    root = node('Bead', None, parent, at)
    root.rotation_quaternion = (-V(at)).to_track_quat('Y', 'Z') if V(at).length else Q()
    orb('Drop', (0, 0, 0), (r, r * .55, r * 1.18), paint('Water', '7FD0F5'), root, ink=.0018)
    orb('Drop shade', (r * .12, -r * .12, -r * .30), (r * .74, r * .50, r * .74), paint('Water deep', '4FA9E8'), root)
    orb('Drop glint', (-r * .32, -r * .52, r * .38), (r * .24, r * .12, r * .32), paint('Face white', 'FFFFFF'), root)
    return root


# ---------------------------------------------------------------- Inside the skin

def droplet(parent=None, case=0):
    """A water drop with a face, facing -Y, about 20 cm tall. case adds a suitcase on that side, 1 or -1."""
    root = node('Droplet', None, parent)
    prof = [(.098 * sin(a) * abs(cos(a / 2)) ** .9 + .0005, .022 - .107 * cos(a)) for a in [pi * k / 24 for k in range(25)]]
    body = lathe('Water body', prof, paint('Droplet', '55BDF2', .18, .42), root, ink=.006, n=48)
    solid(root.name, body)
    ink = paint('Face ink', '0B0714')
    for g in (-1, 1):
        orb('Drop eye', (.028 * g, -.078, .004), (.010, .006, .015), ink, root)
        orb('Drop shine', (.028 * g - .003, -.0845, .009), (.004, .002, .005), paint('Face white', 'FFFFFF'), root)
        orb('Drop blush', (.050 * g, -.066, -.020), (.011, .005, .006), paint('Blush line', 'F08A80'), root)
    orb('Glint', (-.034, -.056, .046), (.010, .006, .019), paint('Face white', 'FFFFFF'), root).rotation_quaternion = Q((0, 1, 0), .45)
    lips = {'up': bow(0, -.022, .014, -.009, 10), 'down': bow(0, -.032, .014, .009, 10)}
    for name, pts in lips.items():
        root[name] = tube('Drop mouth', [(x, -.0835, z) for x, z in pts], .0032, ink, root).name
    if case:
        bag = node('Suitcase', None, root, (.098 * case, -.035, -.045))
        shell = box('Case body', (0, 0, 0), (.075, .034, .055), paint('Leather', 'D9744A', .5, .2), bag, .008, .0045)
        solid(root.name + ' case', shell)
        for x in (-.022, .022):
            box('Strap', (x, 0, 0), (.008, .037, .057), paint('Butter', 'FFD77A'), bag)
        tube('Case handle', [(-.014, 0, .026), (-.012, 0, .042), (.012, 0, .042), (.014, 0, .026)], .004, ink, bag)
    return root


def mood(drop, frame, up):
    for name, on in (('up', up), ('down', not up)):
        key(bpy.data.objects[drop[name]], frame, scale=float(on))


SKIN = V((20, 0, 0))


def skin():
    """A cut through dry skin: rounded cells like bricks, with gaps, on a pink base. Returns the root and the cream."""
    root = node('Skin', None, None, SKIN)
    rng = random.Random(8)
    cells = [paint(f'Cell {i}', c, .45, .34) for i, c in enumerate(('FFC3A6', 'FFB595', 'FFCDB4', 'F9AC92'))]
    for row in range(3):
        for k in range(-6, 7):
            x = k * .30 + (.15 if row % 2 else 0)
            if row == 2 and k in (-1, 1) or row == 1 and k in (-1, 0) or row == 0 and k in (0,):
                continue  # The way out.
            w = .262 + rng.uniform(-.012, .012)
            c = orb('Cell', (x, 0, .10 + row * .165), (w / 2, .17, .068), cells[rng.randrange(4)], root, ink=.007, wobble=.05, seed=row * 20 + k)
            solid('cells', c)
            for v in c.data.vertices:  # Square the ends off.
                v.co.x = (w / 2) * (abs(v.co.x) / (w / 2)) ** .55 * (1 if v.co.x > 0 else -1)
                v.co.z = .068 * min(1, (abs(v.co.z) / .068)) ** .7 * (1 if v.co.z > 0 else -1)
    base = paint('Under skin', 'C9506A', .5, .22)
    verts, faces, n = [], [], 60
    for k in range(n + 1):
        x = -2.4 + 4.8 * k / n
        top = -.03 + .035 * sin(6 * x) + .02 * sin(13 * x + 1)
        verts += [(x, -.16, -1.6), (x, -.16, top), (x, .5, top + .02), (x, .5, -1.6)]
    faces = [(4 * k + a, 4 * k + b, 4 * k + 4 + b, 4 * k + 4 + a) for k in range(n) for a, b in ((0, 1), (1, 2), (2, 3))]
    geom('Under skin', verts, faces, base, root, smooth=False)
    for k in range(26):
        orb('Fibre', (rng.uniform(-1.1, 1.1), -.165, rng.uniform(-1.1, -.10)), (.02 + .05 * rng.random(), .012, .012), paint('Fibre', 'E4758A', .5, .1), root)
    for k, z in enumerate((-.42, -.74, -1.08)):  # Vessels.
        tube('Vessel', [(-2.3 + .12 * j, -.17, z + .05 * sin(.9 * j + 2 * k)) for j in range(39)], .022, paint('Vessel', 'A3344F', .5, .2), root)
    # Cream layer. Slide the root along X to spread it.
    layer = node('Cream layer', None, root, (0, 0, .545))
    verts, faces, nx, ny = [], [], 90, 12
    for i in range(nx + 1):
        x = -3.2 * i / nx
        nose = min(1, (i / 5) ** .5) if i < 5 else 1
        for j in range(ny + 1):
            a = pi * j / ny
            h = (.135 + .022 * sin(7 * x) + .012 * sin(17 * x)) * nose
            verts.append((x, -.25 * cos(a) * (.4 + .6 * nose), -.02 + h * sin(a) ** .6))
    faces = [(i * 13 + j, i * 13 + j + 1, i * 13 + j + 14, i * 13 + j + 13) for i in range(nx) for j in range(ny)]
    faces.append(tuple(range(13)))
    slab = geom('Cream slab', verts, faces, paint('Cream', 'FFFDF6', .32, .5), layer, smooth=True, ink=.007)
    solid('slab', slab)
    box('Backdrop', (0, 1.6, .8), (9, .05, 8), paint('Backdrop', '4A2B5C', .9), root)
    area('Skin key', SKIN + V((-1.1, -2.2, 2.2)), SKIN + V((0, 0, .3)), 120, .8, 'FFE0C8')
    area('Skin rim', SKIN + V((1.6, .9, 1.9)), SKIN + V((0, 0, .3)), 60, .8, '8FA9FF')
    area('Skin fill', SKIN + V((.8, -2.4, -.3)), SKIN + V((0, 0, 0)), 22, 1.2, 'FF9FB4')
    return root, layer
