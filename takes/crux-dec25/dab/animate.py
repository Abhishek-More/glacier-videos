import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from math import sqrt,exp
from mathutils import Matrix,Quaternion as Q
from climbing import Climber,HANDS,GRAVITY,X,Y,Z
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
slate()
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


NEAR=V((-.02,.345,1.165));MID=V((.01,.5,1.11));gone_hand=None
def stand(dig=0,drag=0,near=0,up=0,shift=0):
    """Both feet on, hips from relaxed to close. up moves the left hand to the last hold."""
    global locked,free
    inward=.3+.7*near;h=MID.lerp(NEAR,inward)+V((-.062,0,-.012))*shift+V((.035,-.012,.055))*up
    locked.update({B:fixed,**foot});blend(A,main,goal,up,(.05,.16,.02))
    low=[TILT-.12-(.30-.05*i)*dig-.05*drag+.025*sin(2.6*t+i)*dig for i in (0,1)]
    body(h,.2*(1-inward)+.045*inward,.1*shift*up-.06*shift*(1-up),.42,low,.42,.44)

# Raise the mat until the lowest shoe of the real swing just brushes it.
dg=bpy.context.evaluated_depsgraph_get();low=[]
for n in range(20,300,4):
    locked={};free={};cut_loose(n/100);dg.update();shoe=p['Climbing shoe'].evaluated_get(dg)
    low.append((min((shoe.matrix_world@v.co).z for v in shoe.to_mesh().vertices),n/100))
touch,T0=min(low);floor.location.z+=touch+.014-max((floor.matrix_world@V(v)).z for v in floor.bound_box)
bpy.context.view_layer.update();print('Mat',round(touch,3),'brush at',T0,[(round(z-touch,3),n) for z,n in low if z-touch<.05])

span=lambda a,b,u:a+(b-a)*u
def pose(j,time,u,f):
    global t,locked,free
    t=time;locked={};free={}
    if j=='brush':cut_loose(span(T0-.16,T0+.16,u))
    elif j=='kept':cut_loose(T0+.16+.9*(t-1.89))
    elif j=='saw':cut_loose(T0+1.7+.9*(t-3.56))
    elif j=='dab':cut_loose(span(T0-.13,T0+.13,u))
    elif j=='touch':cut_loose(span(T0-.3,T0+.3,u))
    elif j in ('over','start'):stand()
    elif j=='loose':cut_loose(-.40+.8*(t-10.25))
    elif j=='low':cut_loose(span(.12,T0+.02,u))
    elif j=='toes':stand(ramp(12.95,13.7),ramp(13.5,14.3),.3*ramp(13.2,14.3))
    elif j=='reach':stand(1,1,.3+.7*ramp(14.4,14.9),ramp(14.6,15.3),1-.6*ramp(15,15.35))
    elif j=='stay':stand(1,1,1,1,.4*(1-ramp(15.4,16.4)))
    elif j=='nothing':stand(1,.6,1,1,.15*sin(2*t))
    elif j=='little':cut_loose(span(T0-.18,T0+.2,u))
    else:stand(.7,.5,1,1,.12*sin(1.9*t))
    motion=c.bake(f)
    for side in 'LR':p['Grip.'+side].keyframe_insert(data_path='rotation_quaternion',frame=f)
    return motion
foot3=lambda tau:None
locked={};free={};cut_loose(T0);bpy.context.view_layer.update()
at=min((p[k].matrix_world.translation.copy() for k in FEET),key=lambda v:v.z);print('Brush point',tuple(round(v,3) for v in at))
top=touch;near=(at.x,at.y,top+.17)
shots=[(0,'brush',(at.x-.05,at.y+.05,top+.3),2.0,.8,.08),
 (1.89,'kept',(0,.95,top+.9),4.8,.6,.03),
 (3.56,'saw',(0,.95,1.5),2.5,.3,-.03),
 (4.73,'dab',(at.x-.05,at.y+.13,top+.24),1.7,1.25,.06),
 (6.11,'touch',(0,.95,top+.9),4.8,1.25,.03),
 (7.60,'over',(0,.75,top+1.0),3.9,.7,.04),
 (8.87,'start',(0,.75,top+.95),3.7,.35,.04),
 (10.25,'loose',(0,.85,top+.9),4.4,1.15,.02),
 (11.20,'low',(0,1.1,top+.55),3.5,1.0,.05),
 (12.87,'toes',(.3,.3,.33),1.3,1.25,.06),
 (14.40,'reach',(0,.75,top+1.15),4.2,.7,.02),
 (15.35,'stay',(.03,.36,.36),1.95,.8,.12),
 (16.44,'nothing',(0,.6,top+.45),2.9,1.1,.05),
 (17.82,'little',(at.x-.2,at.y,top+.26),1.9,.4,.07),
 (19.49,'finish',(0,.8,1.0),3.6,.85,.0),
 (20.87,'end',(0,.75,top+1.15),4.8,.55,.03)]
shots=[(min(starts,key=lambda w:abs(w-a[0])),*a[1:]) for a in shots]
shoot(shots,'reach',pose,{'brush':at,'goal':M@goal,'foot':M@foot[L]},lambda at,d,a,v:(at,d-.35*v,a+.15*v))
