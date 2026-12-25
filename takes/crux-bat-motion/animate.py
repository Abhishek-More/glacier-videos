from pathlib import Path
from math import sin,cos,exp,sqrt,pi
import sys,json,bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Quaternion as Q,Vector as V
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parents[1]/'blender'))
from climbing import Climber, FEET, HANDS, ease, knees, GRAVITY, X,Y,Z
from frames import render_poses
scene=bpy.context.scene;cam=scene.camera;p=scene.objects
src=Path(bpy.data.filepath).parent
rows=json.loads((src/'tracks.json').read_text());angles={}
for r in rows:
    if r['view'] in angles:continue
    scene.frame_set(r['frame']);angles[r['view']]=(cam.location.copy(),cam.rotation_quaternion.copy())
for o in [*p,cam.data]:o.animation_data_clear()
for obj in list(p):
    if obj.name.startswith('Plywood panel') and obj.location.z<0:
        for drop in (1.22,2.44):
            tile=obj.copy();scene.collection.objects.link(tile);tile.location.z-=drop
scene.frame_end=len(rows);scene.frame_set(1);scene.timeline_markers.clear()
athlete=Climber(p);basis=athlete.basis
# Pivot on the top of the shoe where it bears on the lip, not the sole.
hooks={}
for i,side in enumerate('LR'):
    sign=1-2*i
    rotation=Q(Z,sign*.04)@Q(X,-.09)@athlete.flat[i]
    patch=V((0,.054,.067))
    p['Toe edge.'+side].location-=rotation.inverted()@patch
    hooks[FEET[i]]=V((sign*.165,.054,.1265))

def screen(pt):
    v=world_to_camera_view(scene,cam,pt);return [round(1080*v.x),round(1920*(1-v.y))]
def glove(k):
    obj=p['Glove.'+k];return screen(obj.matrix_world@(sum(map(V,obj.bound_box),V())/8))

def move(t):
    # Load the toe hooks, arrest the residual swing, then demonstrate taking both hands away.
    show=max(0,t-21.43);release=ease(show/.57);brace=ease((t-18.9)/2.46)*(1-release)
    def pendulum(dt,radius,damping):return sin(sqrt(GRAVITY/radius)*dt)*exp(-damping*dt)
    sway=.112*pendulum(t+.21,1.12,.77)-.091*pendulum(show,1.12,.94)
    flex=ease((t-13.89)/1.15);taut=ease((t-15.73)/1.14)
    hips=V((sway+.008*sin(1.45*t),.224+.033*pendulum(t,.91,.83)+.007*cos(1.54*t)-.038*brace,
            1.005-.016*flex+.016*taut-.014*brace-.64*sway*sway))
    free={}
    for i,sign in enumerate((1,-1)):
        dt=max(0,show-.15*i)
        lower=ease(dt/.66);carry=pendulum(dt,.52,1.75)
        open_arm=ease((t-19.1-.12*i)/1.94)*(1-lower)
        side=sign*(.349+.036*i+.035*cos(2.17*t+i)+.24*open_arm+.124*carry)
        down=1.048-.012*i-.32*open_arm-.02*sin(1.57*t+i)+.03*carry
        free[HANDS[i]]=hips+V((side+.11*pendulum(t+.15*i,.51,.87)-.38*sway,
                                  -.087+.034*cos(2.02*t+i)-.095*open_arm+.085*carry,down))
    athlete.pose(hips,hooks,free,twist=.045*sin(1.21*t)+.4*sway,lean=.032*cos(t*1.33),gaze=.06+.20*brace,
                 pitch=[-.044-.084*flex,-.048-.078*ease((t-14.04)/1.19)],yaw=.04,spread=.21)

proof='proof' in sys.argv
samples=sorted(set(round(t*30) for t in [0,.53,1.96,2.87,4.25,5.95,7.75,9.44,10.86,12.7,13.9,15.3,16.6,17.88,20.72,21.38,21.91,22.43,23.42,24.2,25.48,27,28.9,30.68]))
tracks=[];last=None
for i in samples if proof else range(len(rows)):
    t=i/30;f=i+1;r=rows[i];view=r['view'];new=view!=last
    if new:scene.timeline_markers.new(view,frame=f)
    if not proof and not new and i%2 and not (t<1.3 or 21.32<t<23.51):tracks.append(tracks[-1]);continue
    scene.frame_set(f);last=view
    cam.location,cam.rotation_quaternion=angles[view]
    if view in ('free','head','wave','steady','end','coach','inverted'):
        cam.location+=cam.rotation_quaternion@V((0,-.046,.23 if view!='wave' else .38))
    for prop in ['location','rotation_quaternion']:cam.keyframe_insert(data_path=prop,frame=f)
    move(t);motion=athlete.bake(f)
    tracks.append(dict(frame=f,view=view,cut=r['cut'],motion=motion,knees=knees(p),hips=screen(p['Hips'].matrix_world.translation),
                       hand=glove('L'),right=glove('R'),target=screen(basis@V((0,.07,.13))),hook=[screen(basis@a) for a in hooks.values()]))
(out/'tracks.json').write_text(json.dumps(tracks));(out/'samples.json').write_text(json.dumps([k/30 for k in samples]))
scene.frame_set(1);bpy.context.preferences.filepaths.save_version=0
if proof:scene.render.resolution_percentage=30;scene.eevee.taa_render_samples=2
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else 'bat.blend')),compress=True)
render_poses()
