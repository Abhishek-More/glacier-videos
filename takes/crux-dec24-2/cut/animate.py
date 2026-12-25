from pathlib import Path
import bpy,sys,math,json
from math import sin,cos,pi,sqrt,exp
from mathutils import Matrix,Quaternion as Q,Vector as V
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
kind,mode=sys.argv[-2:];proof=mode=='proof';assert kind==out.name
sys.path.insert(0,str(out.parents[2]/'blender'))
from climbing import Climber,FEET,HANDS,GRAVITY,ease,knees,X,Y,Z
from frames import render_poses
s=bpy.context.scene;p=s.objects;cam=s.camera
for o in [*p,cam.data]:o.animation_data_clear()
s.frame_set(1);s.timeline_markers.clear();fps=s.render.fps=24
meta=json.loads((out/'words.json').read_text());N=math.ceil((meta['duration']+.65)*fps);s.frame_end=N
TILT=.47  # 27 degrees past vertical, leaning over the climber.
wall=p['Wall angle'];wall.rotation_euler.x=-TILT
for o in p:
    if o.name in ('Sphere','Cylinder') or o.name.startswith(('Hold ','Volume 05')):o.hide_render=True
    if o.name.startswith(('Hold 10','Hold 12','Hold 16')):o.hide_render=False
bpy.context.view_layer.update();c=Climber(p);M=wall.matrix_world.copy();W=M.inverted()
# Keep the lights in front of the leaning wall, and drop the mat so a full hang clears it.
for o in p:
    if o.type=='LIGHT':o.matrix_world=M@o.matrix_world
floor=p['Cube'];floor.location+=V((0,-.42,-.8))
mat=bpy.data.materials.new('Mat | slate');mat.use_nodes=True;mat.diffuse_color=(.07,.1,.17,1);paint=mat.node_tree.nodes['Principled BSDF'].inputs
paint['Base Color'].default_value=(.045,.068,.12,1);paint['Roughness'].default_value=.9;paint['Emission Color'].default_value=(.008,.014,.028,1);paint['Emission Strength'].default_value=1
floor.data.materials[0]=mat
L,R=FEET;A,B=HANDS;rig=p['Climber | rig']

def hold(pt,hand=True,width=1):
    o=p['Hold 0'+('2' if hand else '3')+' | Tangerine sandstone'].copy();s.collection.objects.link(o)
    o.location=pt;o.scale.x*=width;o.hide_render=False;o.hide_viewport=False

def step(x,z,w=1.25):
    hold((x,0,z-.042),False,w);return V((x,.052,z))

def jug(x,z):
    hold((x,0,z-.083));return V((x,.232,z))

# The glove center is the contact, and the cuff follows the forearm (see align_arm).
full={}
for side in 'LR':
    g=p['Glove.'+side];center=g.matrix_world@(sum(map(V,g.bound_box),V())/8)
    wrist=rig.matrix_world@c.bones['hand_'+side].head
    p['Wrist.'+side].location=p['Grip.'+side].matrix_world.to_quaternion().inverted()@(wrist-center)
    full[side]=c.bones['upperarm_'+side].length+c.bones['lowerarm_'+side].length+p['Wrist.'+side].location.length

def align_arm(side,pole):
    grip=p['Grip.'+side];hand=-p['Wrist.'+side].location
    upper=c.bones['upperarm_'+side];fore=c.bones['lowerarm_'+side]
    shoulder=W@rig.matrix_world@upper.head;delta=grip.location-shoulder
    if delta.length>.996*full[side]:
        assert ('Grip.'+side) not in locked,('arm too short for its hold',side,t,delta.length/full[side])
        delta*=.996*full[side]/delta.length;grip.location=shoulder+delta
    axis=delta.normalized();along=(delta.length_squared+upper.length**2-(fore.length+hand.length)**2)/(2*delta.length)
    bend=(pole-axis*pole.dot(axis)).normalized()
    elbow=shoulder+axis*along+bend*sqrt(upper.length**2-along**2)
    p['Elbow guide.'+side].location=elbow
    grip.rotation_quaternion=hand.rotation_difference(grip.location-elbow)

def ramp(a,b):return ease((t-a)/(b-a))

def blend(k,a,b,u,arc):
    if u<=0:locked[k]=a;return
    if u>=1:locked[k]=b;return
    free[k]=a.lerp(b,u)+V(arc)*sin(pi*u)

main=jug(.35,1.53);goal=jug(.43,1.98);fixed=jug(-.43,1.97)
foot={L:step(.31,.36),R:step(-.29,.25)};aim=foot[L]

# Shoulder and hip-joint offsets from the Hips control are fixed, so arms and legs can be solved directly.
locked={};free={};t=0
c.pose(V((0,.6,1)),{},{A:main,B:fixed,**foot})
arm=[W@rig.matrix_world@c.bones['upperarm_'+k].head-V((0,.6,1)) for k in 'LR']
leg=[W@rig.matrix_world@c.bones['thigh_'+k].head-V((0,.6,1)) for k in 'LR']

def turn(lean,twist):return Q(Z,twist)@Q(X,lean)

def hang(phi,x=0,twist=0,reach=.982):
    """Hips on straight arms at world angle phi from plumb. Positive is away from the wall."""
    r=turn(TILT+phi,twist);mid=(fixed+goal)/2;down=W.to_3x3()@V((0,sin(phi),-cos(phi)));lo,hi=.6,1.5
    for _ in range(24):
        d=(lo+hi)/2;h=mid+down*d+X*x
        long=max((h+r@o-g).length/full[k] for o,g,k in zip(arm,(goal,fixed),'LR'))
        lo,hi=(d,hi) if long<reach else (lo,d)
    return h

PHI=-.07;SLIP=(.07,0)  # Right shoe goes first, left one a moment later.
def direction(v):
    v=M.to_3x3()@v;return math.atan2(v.y,-v.z),v.x,v.length

def simulate():
    """Torso on the hands with two separate legs on the hips, world gravity, light joint drag."""
    h=hang(PHI);r=turn(TILT+PHI,0);start=[direction(foot[k]-h-r@leg[i]) for i,k in enumerate((L,R))]
    L1=1.08;l=(.67,.6);mass=.44;m=.15;a,w=PHI,.42;q=[start[0][0],start[1][0]];v=[0,0];dt=1/960;rows=[]
    for n in range(int(8/dt)):
        now=n*dt;rows.append((a,*q));inertia=mass*L1*L1;torque=-(mass)*GRAVITY*L1*sin(a)-.16*w;on=[now>=e for e in SLIP]
        for i in (0,1):
            if on[i]:
                d=a-q[i];pull=-GRAVITY*sin(q[i])-.55*l[i]*(v[i]-w)-1.1*l[i]*(q[i]-a-.1);co,si=cos(d),sin(d)
                inertia+=m*L1*L1*(1-co*co);torque-=m*L1*(GRAVITY*sin(a)+co*(pull+L1*si*w*w)+si*l[i]*v[i]**2)
        acc=torque/inertia
        for i in (0,1):
            if on[i]:
                d=a-q[i];pull=-GRAVITY*sin(q[i])-.55*l[i]*(v[i]-w)-1.1*l[i]*(q[i]-a-.1)
                v[i]+=dt*(pull-L1*(cos(d)*acc-sin(d)*w*w))/l[i];q[i]+=dt*v[i]
        w+=dt*acc;a+=dt*w
    return start,rows
start,path=simulate()
def sway(tau):
    x=max(0,tau)*960;i=min(int(x),len(path)-2);u=min(1,x-i);return [a+(b-a)*u for a,b in zip(path[i],path[i+1])]

def body(h,lean,twist,look,pitch,yaw,spread,calm=1):
    b=sin(3.42*t);h=h+V((.007*sin(2.7*t),.008*b,.006*cos(3*t)))*calm
    c.pose(h,locked,free,lean=lean+.012*b*calm,twist=twist+.014*cos(2.8*t),gaze=look+.04*sin(2.9*t),pitch=pitch,yaw=yaw,spread=spread)
    align_arm('L',V((.7,.42,-.55)));align_arm('R',V((-.7,.42,-.35)))
    bpy.context.view_layer.update()

REST=TILT+.12  # Slack shoes sit heel-high. TILT is level with the ground.
def dangle(tau,i,h,r):
    """Foot position and pitch of a leg that left its hold SLIP[i] seconds into the event."""
    a=sway(tau)[1+i];since=max(0,tau-SLIP[i]);_,x,far=start[i];gone=ease(since/.5)
    # The toe skates back off the edge before the leg can fall past it.
    size=far-.13*ease(since/.18)+(.97-.05*i-far+.13)*ease((since-.1)/.55)-.1*gone*max(0,sin(a))
    side=x*(1-gone)+(1-2*i)*(.085+.03*i)*gone+.03*sin(2.3*since+i)*gone
    flat=sqrt(max(0,size*size-side*side))
    return h+r@leg[i]+W.to_3x3()@V((side,flat*sin(a),-flat*cos(a))),(REST+(a+.5+.12*i-.12)*gone+.35*ease(since/.12)*(1-gone))

def cut_loose(tau):
    """tau=0 is the instant the first shoe lets go."""
    locked[B]=fixed;blend(A,main,goal,ease((tau+.3)/.96),(.05,.16,.02))
    phi=sway(tau)[0];gone=ease(tau/.6);fade=exp(-.2*max(0,tau))
    twist=.30*sin(2.05*max(0,tau))*fade*gone;x=-.045*ease((tau+.6)/.7)*(1-ease((tau-.4)/.9))+.05*sin(2.5*max(0,tau))*fade*gone
    h=hang(phi,x,twist,.982+.004*sin(3*t));r=turn(TILT+phi,twist);pitch=[REST,REST+.05]
    for i,k in enumerate((L,R)):
        if tau<=SLIP[i]:locked[k]=foot[k]
        else:free[k],pitch[i]=dangle(tau,i,h,r)
    body(h,TILT+phi,twist,.42-.5*gone,pitch,.42-.2*gone,.42-.24*gone,0)

NEAR=V((-.02,.345,1.165));MID=V((.01,.5,1.11))
def action():
    if t<1.426:return cut_loose(.3+.5*t)
    if t<2.643:return cut_loose(-.13+.42*(t-1.426))
    if t<3.686:return cut_loose(.12+.8*(t-2.643))
    if t<8.069:return cut_loose(.95+t-3.686)
    if t<10.156:return cut_loose(-.42+.68*(t-8.069))
    slack=hang(PHI,0,0,.982+.004*sin(3*t));lean=TILT+PHI
    if t<16:
        sag=.12*ramp(10.3,11.5)+.88*ramp(11.75,12.75) if t<13.565 else .25+.75*ramp(13.72,14.75)
        locked.update({A:main,B:fixed,**foot});h=MID.lerp(slack,sag);h.z-=.02*sin(pi*sag)
        return body(h,.2+(lean-.2)*sag,.03*(1-sag),.42,[TILT-.12+.24*sag,TILT-.08+.25*sag],.42,.42)
    if t<17.113:return cut_loose(-.6+.62*(t-16))
    if t<18.713:return cut_loose(-.17+.33*(t-17.113))
    # Same holds, same reach, this time with the toes pulling.
    tau=5.2+t-18.713;on=[ramp(19.93,20.66),ramp(18.9,19.68)];set_=on[1]
    dig=ramp(21.08,21.75);drag=ramp(22.3,23.3);tight=ramp(24.3,25.1);near=ramp(25.6,26.85)
    phi=sway(tau)[0]*(1-set_)+PHI*set_;loose=hang(phi,.0,0,.982+.004*sin(3*t));inward=.12*dig+.14*drag+.12*tight+.62*near
    h=loose.lerp(NEAR,inward);lean=(TILT+phi)*(1-inward)+.045*inward
    shift=ramp(27.75,28.7)-ramp(30,31.2);up=ramp(28.9,30.1)
    h+=V((-.062,.0,-.012))*shift+V((.035,-.012,.055))*up
    twist=.1*shift*up-.06*shift*(1-up);r=turn(lean,twist)
    locked[B]=fixed;blend(A,main,goal,ramp(28.98,30.08),(.05,.16,.02));pitch=[]
    for i,k in enumerate((L,R)):
        low=REST-(.36-.05*i)*dig-.05*drag+.025*sin(2.6*t+i)*dig
        if on[i]>=1:locked[k]=foot[k];pitch.append(low);continue
        q,a=dangle(tau,i,h,r);free[k]=q.lerp(foot[k],on[i])+V((0,.12,.05))*sin(pi*on[i]);pitch.append(a+(low-a)*on[i])
    body(h,lean,twist,.1+.32*set_+.1*up,pitch,.22+.2*set_,.2+.24*set_)

# start, view, world target, distance, yaw, elevation. Each start is a word start in words.json.
shots=[(0,'fly',(.0,.95,.72),3.9,.75,.02),
 (1.426,'slip',(0,.72,.12),3.1,.8,.08),
 (2.643,'away',(0,1.02,.62),4.1,1.2,.0),
 (3.686,'swing',(0,1.05,.6),4.1,.5,.02),
 (5.008,'round',(0,1.05,.6),4.1,1.05,-.05),
 (6.191,'arms',(0,1.0,1.35),2.4,.35,-.05),
 (8.069,'loose',(0,1.0,.62),4.2,1.38,.0),
 (10.156,'steep',(0,.75,.75),4.2,1.45,.0),
 (11.547,'sag',(0,.7,.73),2.95,1.35,.02),
 (13.565,'peel',(0,.5,.32),2.5,1.0,.1),
 (16,'grab',(.1,1.0,1.4),2.5,.7,.0),
 (17.113,'skid',(0,.72,.12),3.0,.95,.08),
 (18.713,'back',(0,.9,.6),4.1,.6,.03),
 (19.895,'toes',(0,.6,.12),2.7,.62,.1),
 (21.078,'pull',(.3,.36,.33),1.6,1.15,.1),
 (22.295,'drag',(.31,.28,.33),1.15,1.38,.03),
 (24.278,'squeeze',(0,.74,.9),2.6,.95,.02),
 (25.53,'hips',(0,.85,.72),4.1,1.4,.0),
 (27.547,'tension',(.08,.36,.3),1.95,.8,.12),
 (28.939,'reach',(0,.8,.95),3.8,.7,.0),
 (30.26,'stay',(0,.45,.4),2.6,.6,.08),
 (32.069,'end',(0,.75,.9),3.8,.85,.0)]
moving='hips'
starts=[w['start'] for w in meta['words']];assert all(min(abs(a[0]-w) for w in starts)<.002 for a in shots)

def screen(pt):
    q=world_to_camera_view(s,cam,pt);return [round(1080*q.x),round(1920*(1-q.y))]
def glove(k):
    o=p['Glove.'+k];return o.matrix_world@(sum(map(V,o.bound_box),V())/8)
rows=[];samples=[]
for z,(cut,j,target,d,yaw,el) in enumerate(shots):
    i0=round(cut*fps);i1=round(shots[z+1][0]*fps) if z+1<len(shots) else N
    s.timeline_markers.new(j,frame=i0+1);ids=sorted({i0,(i0+i1)//2,i1-1});samples.extend(ids)
    for i in ids if proof else range(i0,i1):
        f=i+1;t=max(i/fps,cut);u=(i-i0)/(i1-i0-1);a=yaw;e=el;dist=d;at=V(target);v=ease(u)
        if j==moving:dist-=.6*v;a-=.2*v;at.z+=.06*v
        s.frame_set(f);axis=V((sin(a)*cos(e),cos(a)*cos(e),sin(e)))
        cam.location=at+dist*axis;cam.rotation_quaternion=(-axis).to_track_quat('-Z','Y')
        for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
        locked={};free={};action();motion=c.bake(f)
        for side in 'LR':
            grip=p['Grip.'+side];at_=glove(side);bone=c.bones['lowerarm_'+side];w=rig.matrix_world@bone.tail
            assert (at_-grip.matrix_world.translation).length<.001,(f,side)
            assert (at_-w).normalized().dot((w-rig.matrix_world@bone.head).normalized())>.999,(f,side)
            grip.keyframe_insert(data_path='rotation_quaternion',frame=f)
        rows.append(dict(frame=f,view=j,cut=cut,u=u,motion=motion,hips=screen(p['Hips'].matrix_world.translation),
            hand=screen(glove('L')),right=screen(glove('R')),feet=[screen(p[k].matrix_world.translation) for k in FEET],
            target=screen(M@aim),goal=screen(M@goal),knees=knees(p),wall=[screen(M@V((.75,.003,h))) for h in (.15,2.02)]))
assert proof or len(rows)==N
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples));s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
if proof:s.render.resolution_percentage=30;s.eevee.taa_render_samples=2
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else kind+'.blend')),compress=True)
print('Baked',kind,len(rows),flush=True);render_poses()
