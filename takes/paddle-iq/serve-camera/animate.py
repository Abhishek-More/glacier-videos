from pathlib import Path
import bpy, sys, json
from mathutils import Quaternion as Q, Vector as V
from bpy_extras.object_utils import world_to_camera_view
from math import pi, sin, cos
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parents[2]/'blender'))
from paddle_court import court
from pickleball import Shot,X,Y,Z,ease,check_take
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
cam,ball,player=court()
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):
        obj.scale.z=2.2
        obj.location.z*=2.2
H=V((1.5,7.42,0));O=V((4.7578,-7.9671,0));A=V((.88046,7.62438,0))
blue=player(H);red=player(O,pi,rival=True)
R=1.81259283; B=R+1.3919751; T=R+1.62471238; K=T+.9923761
serve=Shot(blue,'serve',(2,-13.45,8.3),(20,0,0))
ret=Shot(red,'drive',(2.78021,-14.95648,7.7),(30,0,0),incoming=serve.outgoing,arrival=R)
blue.origin=A
drop=Shot(blue,'drop',(2.65,-11.2,4.62),(16,0,0),incoming=ret.outgoing,arrival=T-R)
blue.origin=H
mark=ret.outgoing.at(B-R)[0];land=drop.outgoing.at(K-T)[0];first=serve.outgoing.at(1.4875412)[0]
assert 3.048<first.x<6.096 and -6.706<first.y<-2.134 and 6<mark.y<6.5 and -2.13<land.y<0
assert max(mark.z,land.z,first.z)<.038
print('Bounces',first,mark,land,flush=True)
# Physical time is shared across angles. The bad and good replays diverge only at the feet.
# Each interval pins its important contact to an exact output frame.
shots=[(0,'jam',B-.006,B+.025),(.94,'load',-.43,0),(1.73,'shoulder',0,.61),(2.50,'panic',B-.25,B+.06),(3.65,'laces',B-.041,B+.061),
 (5.08,'go',-.48,0),(5.86,'hit',0,.66),(6.89,'rush',.66,1.79),(7.86,'ouch',B-.27,B+.09),
 (9.6,'back',1.78,.65),(10.78,'steps',.65,1.78),(12.21,'opp',R-.41,R),(12.97,'strike',R,R+.085),
 (13.98,'follow',R+.085,B-.25),(16.14,'track',B-.25,B),(17.53,'stuck',B,B),(18.99,'reset',1.8,.62),
 (20.1,'serve',-.25,0),(20.52,'hold',0,1.66),(22.33,'space',B-.42,B),(23.12,'gap',B,B+.08),
 (24.45,'swing',B+.08,T),(25.32,'drop',T,T+.18),(26.08,'third',T+.18,K),(27.25,'soft',K,K+.26),(27.86667,'end',0,0)]
N=round(shots[-1][0]*30);s.frame_start=1;s.frame_end=N
proof='proof' in sys.argv
samples=[]; rows=[]
for time,j,*_ in shots[:-1]:s.timeline_markers.new(j,frame=1+round(time*30))

def rush(t,f):
    # Two quick forward steps, then a belated squat as the return drops between the feet.
    step1=ease((t-.68)/.47);step2=ease((t-1.15)/.54)
    feet=[V((.27,-.96*step1,.12*sin(pi*step1))),V((-.27,-1.335*step2,.14*sin(pi*step2)))]
    run=ease((t-.63)/1.12); jam=ease((t-B+.39)/.37)*(1-ease((t-B-.06)/.34))
    bob=sin(pi*step1)+sin(pi*step2)
    hips=V((-.071*sin(2*pi*run),-1.145*run,.82-.105*sin(pi*run)+.043*bob-.227*jam))
    grip=hips+V((.17+.19*jam,-.38+.125*sin(2*pi*run),.23-.192*jam))
    free=hips+V((-.18-.24*jam,-.34-.12*sin(2*pi*run),.24+.105*jam))
    pose=blue._bake(f,feet,hips,.18*sin(2*pi*run)+.09*jam,.16+.18*sin(pi*run)+.32*jam,grip,Q(Y,.55+2.13*jam),free,.12*sin(2*pi*run),'rush',t,ball.location)
    swivel,neutral=blue.head
    swivel.rotation_quaternion=swivel.rotation_quaternion.slerp(Q(Z,.14)@Q(X,-.245)@neutral,jam)
    swivel.keyframe_insert(data_path='rotation_quaternion',frame=f)
    return pose

def rally(t,f,good):
    blue.origin=A if good and t>=T-.64 else H
    if t<R-.62:
        motion=serve.sample(ball,t,f) if t<=.64 else {'players':{},'ball':serve.outgoing.bake(ball,t,f)}
    elif good and t>=T-.64:
        motion=drop.sample(ball,t-T,f)
    else:motion=ret.sample(ball,t-R,f)
    if blue.paddle.name not in motion['players']:
        name,pose=blue.move((A-H).xy,t-R,f,watch=ball.location) if good else rush(t,f)
        motion['players'][name]=pose
    if red.paddle.name not in motion['players']:
        name,pose=red.move((0,0),t if t<R else t-T,f,watch=ball.location)
        motion['players'][name]=pose
    return motion

def screen(p):
    v=world_to_camera_view(s,cam,V(p));return [round(v.x*1080),round((1-v.y)*1920)]

def camera(j,u,t,f):
    b=ball.location.copy();e=ease(u);J=V((1.5,6.26,0))
    def look(p,axis,dist,lens=44):
        offset=V(axis).normalized()*dist
        cam.location=V(p)+offset;cam.rotation_quaternion=(-offset).to_track_quat('-Z','Y');cam.data.lens=lens
    if j=='jam':look(J+Z*.61,(.12+.17*e,-1,.32),3.13-.16*e)
    if j=='load':look(H+V((.145,-.13,.91)),(.79,-1,.18),3.5-.12*e)
    if j=='shoulder':
        focus=V((1.93,6.48,1.25)).lerp(V((2.61,2.5,1.91)),e)
        offset=V((1.84+.43*e,9.38-.46*e,1.88+.31*e))-focus
        look(focus,offset,offset.length,31)
    if j=='panic':look(J+Z*.70,(-.62+.15*e,-1,.21),3.3-.16*e)
    if j=='laces':look(mark+V((-.08,.03,.065)),(.12,-1,.64),2.14-.12*e)
    if j=='go':look(H+V((.19,-.21,.87)),(1,-.75,.1),3.47-.15*e)
    if j=='hit':look(H+V((.13,-.27,.86)),(.52,-1,.34),3.91)
    if j=='rush':look(blue.objects['Hips'].location+H+Z*.052,(1,-.45,.135),3.86)
    if j=='ouch':look(blue.objects['Hips'].location+H+V((0,-.21,.65)),(.24,-1,.035),1.72-.25*e)
    if j in ('back','reset'):look(V((1.5,6.76,.25)),(-.65,-.52,1.7),4.74)
    if j=='steps':look(V((1.5,6.78,.675)),(1,-.07,.45),4.82-.14*e)
    if j in ('opp','strike'):look(O+V((-.24,.14,.87)),(-.53,1,.23),3.62-.16*e if j=='opp' else 3.29)
    if j=='follow':
        # Travel behind the ball on a constant bearing, not a spinning ball POV.
        look(b+Z*.08,(.44,-1,.40+.15*e),2.08+.62*e,36)
    if j=='track':look(J+V((0,-.49,.50)),(1,-.44,.21),3.77-.17*e)
    if j=='stuck':
        theta=-.49+.94*e;look(mark+Z*.13,(sin(theta),-cos(theta),.57),2.06-.12*sin(pi*u))
    if j=='serve':look(H+V((.18,-.16,.82)),(.71,-1,.3),3.6)
    if j=='hold':look(H+V((0,-.29,.70)),(-.51,-1,.65),4.24-.15*e)
    if j in ('space','gap'):look(V((1.21,6.85,.72)),(1,-.13,.5),5.17 if j=='space' else 5.17-.28*e)
    if j=='swing':look(A+V((.28,-.24,.73)),(.6,-1,.14),3.38-.18*e)
    if j=='drop':look(A+V((.36,-.37,.76)),(1,-.34,.13),3.68)
    if j=='third':look(V((2.95,1.22,.68)),(-.018,.39,1),17.7-.55*e,32)
    if j=='soft':look(land+V((.09,-.28,.23)),(.6,-1,.56),2.96-.1*e)
    for prop in ['location','rotation_quaternion']:cam.keyframe_insert(data_path=prop,frame=f)
    cam.data.keyframe_insert(data_path='lens',frame=f)

for (start,j,begin,end),(stop,*_) in zip(shots,shots[1:]):
    i0=round(start*30);i1=round(stop*30);good=start>=20
    stride=1 if j in ('shoulder','follow','stuck','rush','steps','swing','drop','load','go','serve','third','back','reset','hold','space','track','opp') else 2
    ids=sorted({i0,i0+(i1-i0)//2,i1-1}) if proof else list(range(i0,i1,stride))
    for i in ids:
        u=(i-i0)/(i1-i0);t=begin+(end-begin)*u;f=i+1
        motion=rally(t,f,good);camera(j,u,t,f)
        mouth=s.objects['Mouth']
        mouth.scale.z=.006+.018*ease((t-B+.32)/.22)*(not good)
        mouth.keyframe_insert(data_path='scale',frame=f)
        s.frame_set(f)
        feet=[screen(blue.objects['Pivot.'+side].matrix_world@V((0,-.063,.06))) for side in 'LR']
        # Proofs are isolated stills with the intervening steps absent. Check continuity on the full take.
        row=dict(frame=f,shot=j,cut=f if proof else j,u=u,t=t,ball=screen(ball.location),feet=feet,mark=screen(mark),goal=screen(land),motion=motion)
        if j=='third':row['route']=[screen(drop.outgoing.at((t-T)*k/30)[0]) for k in range(31)]
        rows.extend([row]*(1 if proof else min(stride,i1-i)))
        if i==i0:samples.append(i)
assert proof or len(rows)==N
check_take(s,rows)
print('Checked',len(rows),'frames',flush=True)
for j in [a[1] for a in shots[:-1]]:
    part=[r for r in rows if r['shot']==j];print(j,[r['ball'] for r in (part[0],part[len(part)//2],part[-1])],part[0]['feet'],flush=True)
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5
s.render.resolution_percentage=30 if proof else 100
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else 'serve.blend')),compress=True)
render_poses()
