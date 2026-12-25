"""blender -b <take>.blend -P tools/audit.py   Checks every saved pose, the gloves (climbing) and that only one shot moves the camera."""
from pathlib import Path
import json, sys
import bpy
from mathutils import Vector as V
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'blender'))
s = bpy.context.scene; p = s.objects; cam = s.camera; out = Path(bpy.data.filepath).parent
rows = json.loads((out / 'tracks.json').read_text())
assert s.render.fps == 24 and len(rows) == s.frame_end and all(r['frame'] == i for i, r in enumerate(rows, 1))
climbing = 'Climber | rig' in p and 'pickleball' not in s
if climbing:
    from climbing import check_pose
    rig = p['Climber | rig']; bones = rig.pose.bones
else:
    from pickleball import check_take
    check_take(s, rows)
shots = {}; worst = 1
for r in rows:
    s.frame_set(r['frame'])
    shots.setdefault(r.get('view', r.get('shot')), set()).add((tuple(cam.location), tuple(cam.rotation_quaternion), cam.data.lens))
    if not climbing:
        continue
    check_pose(p, r['frame'], r['motion'])
    for k in 'LR':
        g = p['Glove.' + k]; mid = g.matrix_world @ (sum(map(V, g.bound_box), V()) / 8)
        elbow, wrist = (rig.matrix_world @ bones[f'{n}_{k}'].head for n in ('lowerarm', 'hand'))
        a = (wrist - elbow).normalized().dot((mid - wrist).normalized()); worst = min(worst, a)
        assert a > .8, ('glove off the forearm', r['frame'], k, round(a, 3))
moves = [k for k, v in shots.items() if len(v) > 1]
assert len(moves) == 1, ('exactly one shot should move the camera', moves)
print('AUDIT ok', out.name, len(rows), 'frames, moving shot', moves[0], *(['gloves', round(worst, 3)] if climbing else []))
