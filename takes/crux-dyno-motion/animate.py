"""Blender -b <approved dyno.blend> --python-exit-code 1 -P animate.py -- [proof|render]"""
from pathlib import Path
import json, math, sys
import bpy
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view

out = Path(__file__).resolve().parent
sys.path.insert(0, str(out.parents[1] / 'blender'))
from climbing import Climber, Dyno, center, knees
from frames import render_poses

scene = bpy.context.scene
p, cam = scene.objects, scene.camera
for obj in [*p, cam.data]:
    obj.animation_data_clear()
scene.frame_set(1)
scene.render.fps = 30
scene.render.resolution_percentage = 100
scene.eevee.taa_render_samples = 5
# Extend the studio behind the two wide side views.
panels = [obj for obj in p if obj.name.startswith('Plywood panel')]
edge = min(obj.location.x for obj in panels)
for panel in panels:
    for col in range(5 if panel.location.x == edge else 1):
        for row in range(3 if panel.location.z > 2.8 else 1):
            if not col and not row: continue
            extra = panel.copy()
            scene.collection.objects.link(extra)
            extra.location += V((-1.2*col, 0, 1.22*row))
# Keep the dark silhouette readable down the unlit end of the wall.
fill = bpy.data.lights.new('Side wall wash', 'AREA')
fill.energy, fill.shape, fill.size, fill.color = 105, 'DISK', 4, (.52,.75,1)
wash = bpy.data.objects.new(fill.name, fill)
scene.collection.objects.link(wash)
wash.location = (-3,2,1.4)
wash.rotation_euler = V((0,-1,0)).to_track_quat('-Z','Y').to_euler()
world = scene.world.node_tree
mix = world.nodes.new('ShaderNodeMixRGB')
bg = world.nodes['Background'].inputs[0]
mix.inputs[1].default_value = bg.default_value
mix.inputs[2].default_value = (.025,.048,.09,1)
world.links.new(world.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0])
world.links.new(mix.outputs[0],bg)
scene.frame_end = math.ceil((json.loads((out / 'words.json').read_text())['duration'] + .65) * 30)
start = {'Grip.L': V((.29, .093, 1.845)), 'Grip.R': V((-.30, .086, 1.87)),
         'Pivot.L': V((.26, .054, .34)), 'Pivot.R': V((-.26, .045, .34))}
target = V((0, .126, 2.94))
for i, name, offset in [(1,'Grip.L',(.011,.093,.049)), (2,'Grip.R',(.024,.086,.081)),
                         (3,'Pivot.L',(.008,.045,.048)), (4,'Pivot.R',(.002,.054,.047)),
                         (7,None,(.011,.126,.094))]:
    hold = next(o for o in p if o.name.startswith(f'Hold {i:02} '))
    hold.location = (start[name] if name else target) - V(offset)
bpy.context.view_layer.update()
climber = Climber(p)
moves = [Dyno(climber, start, target, miss=d) for d in (.66, .805, 0)]
print('Release speeds', [tuple(v.velocity) for v in moves], flush=True)
# Edit time, angle, attempt, source seconds relative to release, aim, distance and yaw.
shots = [
    (0, 'gap', 0, .207, (0,.63,1.93), 4.28, 1.04),
    (2.18, 'away', 0, .315, (0,.75,1.64), 4.96, 1.02),
    (5.07, 'launch', 1, -.74, (0,.31,1.49), 5.25, .48),
    (6.76, 'hard', 1, .075, (0,.65,1.68), 5.35, .99),
    (10.06, 'freeze', 1, .23, (0,.70,2.48), 3.66, 1.16),
    (11.96, 'drift', 1, -.255, (0,.67,1.65), 4.86, 1.23),
    (13.36, 'base', 2, -.74, (0,.28,1.72), 5.6, .2),
    (16.52, 'bend', 2, -.712, (0,.29,.88), 3.13, .31),
    (17.55, 'push', 2, -.32, (0,.18,.64), 2.66, .27),
    (18.85, 'guide', 2, -.173, (0,.26,1.65), 2.79, .29),
    (20.08, 'hips', 2, -.128, (0,.38,1.32), 3.96, 1.12),
    (22.43, 'rise', 2, 0, (0,.24,1.65), 4.98, .31),
    (24.02, 'jug', 2, .193, (0,.19,2.71), 2.45, -.19),
    (25.73, 'elbows', 2, .268, (0,.29,2.51), 3.18, .48),
    (27.22, 'replay', 2, -.74, (0,.31,1.63), 5.46, -.32),
    (29.1, 'profile', 2, -.58, (0,.38,1.67), 5.37, 1.06),
    (32.52, 'held', 2, .39, (0,.28,1.79), 4.72, -.36),
]
ends = [.315,.575,.075,.538,.23,.23,-.712,-.32,-.173,-.128,0,.193,.268,.81,1.14,.39,2.3]
scene.timeline_markers.clear()
for cut, view, *_ in shots:
    scene.timeline_markers.new(view, frame=round(cut*30)+1)

def project(point):
    v = world_to_camera_view(scene, cam, point)
    return [round(v.x * 1080), round((1 - v.y) * 1920)]

def glove(side):
    obj = p['Glove.'+side]
    return project(obj.matrix_world @ (sum(map(V,obj.bound_box),V()) / 8))

proof = 'proof' in sys.argv
sample_times = [0,1.9,3.33,4.98,5.07,5.91,6.54,7.77,9.86,10.4,12.38,13.2,14,16.95,17.85,19.38,20.53,22.02,22.84,23.76,24.43,26.23,27.24,27.64,27.89,27.94,28.04,28.18,28.29,28.51,28.92,29.56,30.87,31.18,31.72,32.09,32.7,34.1]
samples = [round(t*30) for t in sample_times]
tracks = []
for i in samples if proof else range(scene.frame_end):
    t, frame = i/30, i+1
    j = max(k for k, shot in enumerate(shots) if round(shot[0]*30) <= i)
    cut, view, attempt, first, aim, distance, angle = shots[j]
    end = shots[j+1][0] if j+1<len(shots) else scene.frame_end/30
    u = max(0, (t-cut)/(end-cut))
    physical = first + (ends[j]-first)*u
    if view == 'profile':
        physical = -.58 + (t-cut)*.24 if t<31.1 else -.10 + (t-31.1)*.49/1.42
    if view == 'replay': physical = t - 27.96
    if not proof and tracks and tracks[-1]['view']==view and (view=='freeze' or (view=='base' and i%4)):
        tracks.append(tracks[-1]); continue
    scene.frame_set(frame)
    axis = V((math.sin(angle),math.cos(angle),.235 if view=='jug' else .065)).normalized()
    focus = V(aim)
    if view == 'away': focus.y += .59 * u
    if view == 'hard': focus.y += .62 * u
    cam.location = focus + distance * axis
    cam.rotation_quaternion = (-axis).to_track_quat('-Z', 'Y')
    for prop in ('location','rotation_quaternion'): cam.keyframe_insert(data_path=prop,frame=frame)
    motion = moves[attempt].sample(physical, frame)
    loc = lambda name: p[name].matrix_world.translation
    rig = p['Climber | rig']
    tracks.append(dict(frame=frame,view=view,cut=cut,seconds=physical,motion=motion,
                       knees=knees(p),com=list(center(p)),hip3=list(loc('Hips')),hips=project(loc('Hips')),
                       hand=glove('L'),right=glove('R'),target=project(target),
                       feet=[project(loc('Pivot.'+k)) for k in 'LR'],
                       elbows=[project(rig.matrix_world @ rig.pose.bones['upperarm_'+k].tail) for k in 'LR']))
(out/'tracks.json').write_text(json.dumps(tracks))
(out/'samples.json').write_text(json.dumps([i/30 for i in samples]))
scene.frame_set(1)
bpy.context.preferences.filepaths.save_version = 0
if proof:
    scene.render.resolution_percentage=30
    scene.eevee.taa_render_samples=2
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else 'dyno.blend')),compress=True)
if proof or 'render' in sys.argv: render_poses()
