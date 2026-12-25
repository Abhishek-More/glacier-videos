from pathlib import Path
import bpy,sys,math,json
from math import sin,cos,pi,sqrt,exp
from mathutils import Quaternion as Q,Vector as V
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
kind,mode=sys.argv[-2:];proof=mode=='proof';assert out.name==kind
sys.path.insert(0,str(out.parents[2]/'blender'))
from climbing import Climber,FEET,HANDS,ease,knees,X,Y,Z
from frames import render_poses
s=bpy.context.scene;p=s.objects;cam=s.camera
for o in [*p,cam.data]:o.animation_data_clear()
s.frame_set(1);s.timeline_markers.clear();fps=s.render.fps=24
meta=json.loads((out/'words.json').read_text());N=math.ceil((meta['duration']+.65)*fps);s.frame_end=N
wall=p['Wall angle'];wall.rotation_euler.x=0
for o in p:
    if o.name in ('Sphere','Cylinder') or o.name.startswith('Hold '):o.hide_render=True
    if o.name.startswith(('Hold 10','Hold 14','Hold 16','Hold 17','Hold 18')):o.hide_render=False
bpy.context.view_layer.update();c=Climber(p);M=wall.matrix_world.copy();rig=p['Climber | rig']
L,R=FEET;A,B=HANDS

def hold(pt,hand=True,width=1):
    o=p['Hold 0'+('2' if hand else '3')+' | Tangerine sandstone'].copy();s.collection.objects.link(o)
    o.location=pt;o.scale.x*=width;o.hide_render=False;o.hide_viewport=False
def step(x,z,w=1):
    hold((x,0,z-.042),False,w);return V((x,.052,z))
def jug(x,z):
    hold((x,0,z-.083));return V((x,.244,z))
def blend(k,a,b,u,arc):
    if u<=0:locked[k]=a;return
    if u>=1:locked[k]=b;return
    free[k]=a.lerp(b,u)+V(arc)*sin(pi*u)
def ramp(a,b):return ease((t-a)/(b-a))

# The climber's right is -X, which is also the viewer's right: the camera is behind him.
hands={A:jug(.262,1.825),B:jug(-.595,1.562)};goal=jug(-.80,2.63)
low=step(.23,.23);high=step(-.42,.73,1.25)
hang=V((.185,.475,.795));over=V((-.38,.48,1.02));tall=V((-.336,.415,1.67));flag=V((.115,.165,.86))

# The high knee folds the shorts onto the hip end of the leg tube, so start the tube inside the shorts' leg.
for side,leg,dot in (('L','Leg','Leg dot'),('R','Leg.001','Leg dot.002')):
    p[dot].hide_render=True;o=p[leg];b=c.bones['thigh_'+side];head=rig.matrix_world@b.head
    axis=(rig.matrix_world@b.tail-head).normalized()
    for v in o.data.vertices:
        w=o.matrix_world@v.co
        if (w-head).dot(axis)<.1:v.co=o.matrix_world.inverted()@(w+axis*.12)

# Contacts are the glove centers, with the cuff in line with the forearm.
for side in 'LR':
    g=p['Glove.'+side];center=g.matrix_world@(sum(map(V,g.bound_box),V())/8)
    wrist=rig.matrix_world@c.bones['hand_'+side].head
    p['Wrist.'+side].location=p['Grip.'+side].matrix_world.to_quaternion().inverted()@(wrist-center)
def align_arm(side,pole):
    grip=p['Grip.'+side];hand=-p['Wrist.'+side].location
    upper=c.bones['upperarm_'+side];fore=c.bones['lowerarm_'+side]
    shoulder=rig.matrix_world@upper.head;delta=grip.location-shoulder;axis=delta.normalized()
    along=(delta.length_squared+upper.length**2-(fore.length+hand.length)**2)/(2*delta.length)
    assert along<upper.length,(t,side,'arm too short',delta.length)
    bend=(pole-axis*pole.dot(axis)).normalized()
    elbow=shoulder+axis*along+bend*sqrt(upper.length**2-along**2)
    p['Elbow guide.'+side].location=elbow
    grip.rotation_quaternion=hand.rotation_difference(grip.location-elbow)

def action():
    place=1;toe=shift=rise=free_low=reach=pull=shake=0;settle=99
    if t<13.28:
        # A small try with the leg, then the arms haul the body up about an inch and give out.
        pull=.30*ramp(2.55,3.05)*(1-ramp(3.3,3.8))+.42*ramp(4.3,5.3)+.58*ramp(5.98,6.75);pull*=1-ramp(7.55,8.25)
        shake=ramp(4.9,6.6)*(1-ramp(7.55,8.1));settle=t-8.1
    elif t<17.99:
        place=ramp(13.75,15.5);shift=ramp(15.7,16.85);rise=ramp(16.65,17.98);toe=ramp(16.5,16.88);free_low=ramp(16.86,17.75)
    else:
        shift=ramp(19.62,22.62);rise=ramp(24.45,27.85);toe=ramp(24.4,25.2);free_low=ramp(25.12,27.3);reach=ramp(30.62,31.62)
    locked.update(hands)
    if reach:del locked[B];blend(B,hands[B],goal,reach,(-.13,.15,0))
    blend(R,V((-.17,.20,.36)),high,place,(-.02,.13,.05))
    after=max(0,t-27.3);swing=sin(4.1*after)*exp(-1.3*after) if t>18 else 0
    if free_low:free[L]=low.lerp(flag,free_low)+V((.05,.10,-.02))*sin(pi*free_low)+V((.05*swing-.06*reach,.03*swing,.02*reach))
    else:locked[L]=low
    h=hang.lerp(over,shift).lerp(tall,rise)
    h+=V((0,.06,.07))*sin(pi*shift);h+=V((0,-.055,.052))*pull+V((.0032*sin(47*t),0,.0036*sin(41*t+1)))*shake
    if 0<settle<3:h.z-=.016*sin(9*settle)*exp(-3.2*settle)
    h+=V((-.022,-.012,.006))*ramp(30.05,31.1)*(t>18)      # Weight goes further over the shoe before the hand leaves.
    h.z-=.016*sin(pi*ease((t-31.5)/.8))
    breath=sin(3.42*t);h+=V((.007*sin(2.7*t),.009*breath,.006*cos(3*t)))
    lean=.10+.07*pull+.10*shift-.13*rise+.012*breath
    twist=.05-.12*shift+.06*rise+.12*reach+.016*cos(2.8*t)
    down=ramp(1.2,1.7)*(1-ramp(2.6,3.2))+ramp(9.3,9.9) if t<13.28 else 1-ramp(16.6,17.5) if t<17.99 else ramp(19.5,20.3)*(1-ramp(25.2,26.6))
    gaze=.17-.42*down+.12*pull+.24*ramp(29.9,30.7)+.04*sin(2.9*t)
    pitch=(.10+.30*shift+.42*toe-.22*free_low,.16-.10*shift+.45*(1-place))
    c.pose(h,locked,free,lean=lean,twist=twist,gaze=gaze,pitch=pitch,yaw=.42,spread=.5)
    p['Hips'].rotation_quaternion=Q(Y,-.25*(1-shift)+.03*reach)@p['Hips'].rotation_quaternion
    c.bones['neck'].rotation_quaternion=c.bones['neck'].rotation_quaternion@Q(Y,TURN*(.5*down+.25*reach))
    p[R].rotation_quaternion=Q(Z,-.10)@Q(X,pitch[1])@c.flat[1]      # Toe into the wall, so the heel stays under the hip.
    # Knees track the toes: beside the ribs when the foot is high, out to the side when the hips sit on it.
    r=(V((-.45,.2,.85))*place+V((-.75,.1,.1))*(1-place)).lerp(V((-.90,.50,.30)),shift).lerp(V((-.8,-.25,.1)),rise)
    p['Knee guide.R'].location=(h+p[R].location)/2+r*.8
    l=V((.80,-.12,.12)).lerp(V((.6,.2,.35)),shift).lerp(V((.75,-.1,.1)),free_low)
    p['Knee guide.L'].location=(h+p[L].location)/2+l*.8
    bpy.context.view_layer.update()
    align_arm('L',V((.62,.40,-.55)).lerp(V((.55,.70,-.15)),rise)+V((.2,.12,.12))*pull)
    align_arm('R',V((-.80,.25,-.50)).lerp(V((-.80,.40,-.15)),rise).lerp(V((-.75,.45,-.35)),reach)+V((-.24,.10,.15))*pull+V((.45,1.3,-.2))*sin(pi*reach))      # The elbow passes behind the shoulder line.
    bpy.context.view_layer.update()

TURN=-.8
shots=[(0,'stuck',(-.05,.3,.96),3.15,.14,.10),
(1.183,'shoe',(-.16,.25,.86),1.95,-.30,.16),
(2.365,'try',(-.03,.3,1.02),3.75,-.32,.10),
(4.104,'pull',(-.08,.35,1.42),2.4,.30,.06),
(5.983,'inch',(-.12,.3,1.05),2.8,-.12,.08),
(7.443,'sink',(-.03,.3,1.0),3.6,.36,.12),
(9.252,'hips',(.16,.4,.80),1.7,.12,.10),
(10.365,'went',(-.40,.13,.80),1.35,-.34,.20),
(11.548,'gap',(-.06,.3,.96),2.8,.02,.06),
(13.287,'name',(-.06,.3,1.06),3.5,.20,.12),
(15.096,'place',(-.38,.14,.78),1.55,.28,.22),
(16.139,'demo',(-.12,.3,1.42),4.6,-.18,.10),
(18.017,'hands',(-.15,.35,1.47),2.4,-.24,.10),
(19.478,'push',(.15,.2,.55),2.2,.42,.16),
(20.80,'shift',(.10,.3,.80),2.35,.10,.10),
(22.609,'over',(-.34,.28,.86),2.2,-.10,.08),
(23.896,'press',(-.42,.14,.80),1.35,.34,.20),
(25.60,'stand',(-.18,.3,1.25),4.0,.22,.10),
(26.829,'arms',(-.22,.35,1.90),2.5,-.28,.08),
(28.730,'weight',(-.18,.25,1.20),2.75,.26,.10),
(30.539,'reach',(-.38,.3,1.70),3.35,-.20,.08),
(32.139,'end',(-.36,.3,1.74),3.8,.24,.10)]
moving='shift'

def screen(pt):
    q=world_to_camera_view(s,cam,pt);return [round(1080*q.x),round(1920*(1-q.y))]
rows=[];samples=[]
for z,(cut,j,target,d,yaw,el) in enumerate(shots):
    i0=round(cut*fps);i1=round(shots[z+1][0]*fps) if z+1<len(shots) else N
    s.timeline_markers.new(j,frame=i0+1);ids=sorted({i0,(i0+i1)//2,i1-1});samples.extend(ids)
    for i in ids if proof else range(i0,i1):
        f=i+1;t=i/fps;u=(i-i0)/(i1-i0-1);at=V(target);a=yaw
        if j==moving:at.x-=.36*ease(u);at.z+=.05*ease(u);a-=.14*ease(u)
        s.frame_set(f);axis=V((sin(a)*cos(el),cos(a)*cos(el),sin(el)))
        cam.location=M@at+d*axis;cam.rotation_quaternion=(-axis).to_track_quat('-Z','Y')
        for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
        locked={};free={};action();motion=c.bake(f)
        for side in 'LR':
            grip=p['Grip.'+side];g=p['Glove.'+side];center=g.matrix_world@(sum(map(V,g.bound_box),V())/8)
            bone=c.bones['lowerarm_'+side];wrist=rig.matrix_world@bone.tail;elbow=rig.matrix_world@bone.head
            assert (center-grip.matrix_world.translation).length<.001,(f,side,center,grip.location)
            assert (center-wrist).normalized().dot((wrist-elbow).normalized())>.999,(f,side)
            grip.keyframe_insert(data_path='rotation_quaternion',frame=f)
        for k in 'LR':
            knee=rig.matrix_world@c.bones['calf_'+k].head;assert knee.y>.12,(f,k,'knee in wall',knee)
        rows.append(dict(frame=f,view=j,cut=cut,u=u,motion=motion,hips=screen(p['Hips'].matrix_world.translation),
            feet=[screen(p[k].matrix_world.translation) for k in FEET],target=screen(M@high),goal=screen(M@goal),knees=knees(p),
            hip_x=round(p['Hips'].location.x,3)))
assert proof or len(rows)==N
for r in rows:
    if r['view'] in ('over','press'):assert abs(r['hip_x']-high.x)<.06,(r['frame'],r['hip_x'],'hips are not over the shoe')
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples));s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
if proof:s.render.resolution_percentage=30;s.eevee.taa_render_samples=2
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else kind+'.blend')),compress=True)
print('Baked',kind,len(rows),flush=True);render_poses()
