import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from mathutils import Quaternion as Q
# Vertical wall at y=0. His left is +x and his right, the high-stepping leg, is -x. No hold moves at any point.
HL=hold((.26,.20,1.80),1);HR=hold((-.50,.20,1.70),1);LOW=hold((.17,.05,.36),0);HIGH=hold((-.38,.05,.81),0)
for o in p:
    if o.name.startswith('Volume 01') or o.parent and o.parent.name.startswith('Volume 01'):o.hide_render=True  # It stands between the side camera and him.
# The folded knee bunches the shorts over the end of the leg tube, so start the tube inside the shorts.
for side,leg,dot in (('L','Leg','Leg dot'),('R','Leg.001','Leg dot.002')):
    p[dot].hide_render=True;o=p[leg];b=rig.pose.bones['thigh_'+side];head=rig.matrix_world@b.head;axis=(rig.matrix_world@b.tail-head).normalized()
    for v in o.data.vertices:
        w=o.matrix_world@v.co
        if (w-head).dot(axis)<.1:v.co=o.matrix_world.inverted()@(w+axis*.12)
X=V((1,0,0))
class Stepper(Body):
    """Places both knees by point, turns the shoes by angle and the head by self.head."""
    head=0
    def pose(self,h,at,free,kr=V((-.5,.1,1.2)),kl=V((.5,.3,.9)),toe=(.35,.2),nod=(.1,.1),el=0,**kw):
        super().pose(h,at,free,**kw)
        for i,(k,v) in enumerate(zip('LR',(kl,kr))):
            p[FEET[i]].rotation_quaternion=Q(Z,(1-2*i)*toe[i])@Q(X,nod[i])@self.flat[i];p['Knee guide.'+k].location=v
            p['Elbow guide.'+k].location=h+V(((1-2*i)*(.70+.1*el),.30+.35*el,.10-.1*el))
        bpy.context.view_layer.update();n=self.bones['neck'];r=n.matrix.to_quaternion();n.rotation_quaternion=n.rotation_quaternion@(r.inverted()@Q(Z,self.head)@r)  # Turn about the vertical, so the head stays level.
        bpy.context.view_layer.update()
c=Stepper(p);PT={}
TIGHT=V((.05,.30,1.17));BACK=V((-.075,.713,1.14));OVER=V((-.28,.38,1.25));TALL=V((-.25,.38,1.77))
JAM=HIGH+V((.02,.07,-.19));DROP=V((-.25,.20,.43))
# Where the right knee points: into the wall, forward with room, turned out, over the toes, almost straight.
K=dict(jam=V((-.60,-.17,1.30)),drop=V((-.55,-.12,.95)),room=V((-.30,-.10,1.60)),out=V((-1.1,.25,1.55)),over=V((-1.3,-.08,1.28)),tall=V((-1.0,-.1,1.35)))
def joints():
    for n,b in dict(sr='upperarm_R',sl='upperarm_L',er='lowerarm_R',el='lowerarm_L',tr='thigh_R',tl='thigh_L',kr='calf_R',kl='calf_L').items():PT[n]=rig.matrix_world@c.bones[b].head
    PT['h']=p['Hips'].matrix_world.translation.copy();PT['hw']=V((PT['h'].x,0,PT['h'].z));PT['hf']=PT['h']-V((0,.13,0));PT['kw']=V((PT['kr'].x,0,PT['kr'].z));PT['w0'],PT['w1']=(PT['kw']+Z*z for z in(-.10,.10))
    PT.update(t0=HIGH+V((-.055,.03,.004)),t1=HIGH+V((.055,.03,.004)),high=HIGH,ft=p[R].matrix_world.translation.copy())
def body(t,k=0,foot=JAM,knee=K['jam'],on=False,over=0,rise=0,flag=0,look=.25,head=0,shake=0,amp=1,toe=.7,nod=.12,turn=0,lift=0):
    """k moves the hips from tight to back, over brings them in above the high shoe, rise stands up on it."""
    h=TIGHT.lerp(BACK,k)+V((0,0,.03*sin(pi*k)));h=h.lerp(OVER,over)+V((0,.05,.0))*sin(pi*over);h=h.lerp(TALL,rise)
    h+=V((.007*sin(2.3*t),.005*sin(3.1*t),.006*sin(2.7*t)))*amp+V((0,0,lift))+V((.003*sin(41*t),0,.004*sin(47*t)))*shake
    at={A:HL,B:HR};free={}
    if on:at[R]=HIGH
    else:free[R]=foot
    if flag:free[L]=LOW.lerp(V((.12,.24,.98)),flag)+V((.06,.12,0))*sin(pi*flag)+V((.06*sin(2.9*t),.04*sin(2.3*t),0))*flag
    else:at[L]=LOW
    c.head=head+.02*sin(1.7*t)
    c.pose(h,at,free,kr=knee,kl=h+V((.55,-.5,-.45)),toe=(.35,toe),nod=(.10+.35*over*(1-flag)-.25*flag,nod),el=1-k if not over else over*(1-rise),
        lean=.04-.12*k*(1-over)+.01*sin(2.9*t),twist=turn+.015*sin(2.1*t),gaze=look+.03*sin(2.4*t));joints();return h
strain=lambda t:.5+.5*sin(6.5*t-1)
def tryit(t,v=None,**kw):
    """The shoe strains up to its limit under the hold. v below 1 lets it fall."""
    v=1 if v is None else v;b=strain(t);f=DROP.lerp(JAM+V((0,0,-.06*(1-b))),v)+V((.004*sin(39*t),0,.005*sin(45*t)))*v
    body(t,0,f,lift=.02*b*v,knee=K['drop'].lerp(K['jam'],v),shake=v,**kw)
def pose(j,t,u,f):
    if j=='drop':q=t-starts[16];tryit(t,1-ease((q-.30)/.28)+.04*sin(16*(q-.58))*math.exp(-4*(q-.58))*(q>.58),look=.0)
    elif j=='flex':tryit(t,.14+.14*sin(5*t),look=-.35,head=-1.15)
    elif j=='look':tryit(t,ease(u/.5),look=.1)
    elif j=='arms':v=ease((u-.08)/.75);body(t,v,DROP.lerp(JAM,.85),K['jam'].lerp(K['room'],v))
    elif j=='back':v=ease((u-.05)/.6);body(t,v,DROP.lerp(JAM,.85),K['jam'].lerp(K['room'],v))
    elif j=='room':v=ease((u-.1)/.7);body(t,1,(JAM-V((0,0,.12))).lerp(HIGH+V((.02,.14,.02)),v),K['room'])
    elif j=='out':v=ease((u-.1)/.65);body(t,1,HIGH+V((.02,.14,.0)),K['room'].lerp(K['out'],v),toe=.1+.2*v)
    elif j=='toe':
        v=ease(u/.68);body(t,1,HIGH.lerp(HIGH+V((.02,.14,.0)),1-v)+V((0,0,.05*sin(pi*v))),K['out'],on=v>=1,toe=.2,nod=.12+.2*(1-v))
    elif j=='placed':body(t,1,None,K['out'],on=True,toe=.2,over=.10*ease(u),look=-.3,head=-.9)
    elif j in('in','over'):v=.10+.90*ease((u-.05)/.75) if j=='in' else .55+.45*ease((u-.02)/.6);body(t,1,None,K['out'].lerp(K['over'],v),on=True,toe=.2,over=v)
    elif j=='stand':
        v=ease((u-.05)/.8);body(t,1,None,K['over'].lerp(K['tall'],v),on=True,toe=.2,over=1,rise=v,flag=ease((u-.12)/.7))
    elif j=='tall':v=.72+.28*ease(u/.55);body(t,1,None,K['over'].lerp(K['tall'],v),on=True,toe=.2,over=1,rise=v,flag=1,look=.3)
    elif j=='end':v=ease(u/.35);body(t,1,None,K['tall'],on=True,toe=.2,over=1,rise=1,flag=1,look=.3-.25*v,head=-1.3*v,turn=-.5*v)
    else:tryit(t,look=.1)
    cam.data.shift_x=-.13 if j in SIDE else 0;cam.data.keyframe_insert(data_path='shift_x',frame=f)
    assert min(PT['kr'].y,PT['kl'].y)>.036,(j,f,'knee in the wall',PT['kr'],PT['kl'])
    return c.bake(f)
SIDE='tight','noroom','back','in'
# Edge-on: the camera sits almost in the plane of the wall, so any space in front of it shows.
side=((0,.10,1.25),3.7,-pi/2,.02);near=((-.32,.24,1.04),1.75,-1.05,.36)
shots=[(0,'stuck',(-.20,.3,.94),2.4,-.35,.10),(6,'short',(-.34,.12,.80),1.25,-.08,.05),(9,'lift',(-.10,.3,1.22),3.3,-.75,.10),(14,'higher',(-.30,.15,.95),1.7,-.25,-.35),
 (16,'drop',(-.10,.3,1.05),2.8,-.05,.10),(23,'flex',(-.12,.35,1.42),3.2,-1.0,.33),(25,'look',(-.05,.3,1.12),1.8,-.55,.05),
 (30,'tight',*side),(36,'jam',*near),(41,'noroom',(-.05,.09,1.00),2.0,-pi/2,.02),(45,'arms',(-.05,.38,1.62),2.75,-1.05,.38),(49,'back',*side),
 (54,'room',*near),(57,'out',(-.20,.3,1.20),2.7,-.20,.10),(61,'toe',(-.36,.12,.88),1.3,-.50,.12),(67,'placed',(-.05,.45,1.33),3.7,-.85,.12),
 (68,'in',*side),(73,'over',(-.30,.3,1.16),2.7,-.10,.05),(77,'stand',(-.24,.3,1.30),4.0,-.35,.06),(80,'tall',(-.30,.3,1.22),2.5,-.75,.08),(85,'end',(-.30,.3,1.68),4.7,-1.38,.05)]
shoot(shots,'stand',pose,PT,lambda at,d,a,v:(at+V((-.06,0,.38*v)),d+.55*v,a+.15*v))
