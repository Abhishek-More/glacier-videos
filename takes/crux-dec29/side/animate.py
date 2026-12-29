import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from mathutils import Quaternion as Q
Y=V((0,1,0));X=V((1,0,0));RIGHT,LEFT,UP_,DOWN=-pi/2,pi/2,0,pi  # Facing the wall, his right is -X.
def turned(pt,face,name='Hold 02',off=(.024,.086,.081),k=(1,1,1)):
    """A hold copy whose good edge faces this way in the plane of the wall. off is the contact, measured before the turn."""
    o=next(o for o in p if o.name.startswith(name)).copy();s.collection.objects.link(o);r=Q(Y,face)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=r;o.scale=V(a*b for a,b in zip(o.scale,k));o.location=V(pt)-r@V(off);o.hide_render=o.hide_viewport=False;return o
class Roll(Climber):
    """Tips the whole torso sideways. Positive roll takes the head to his left."""
    roll=0
    def pose(self,*a,**kw):
        super().pose(*a,**kw);h=p['Hips'];h.rotation_quaternion=Q(Y,self.roll)@h.rotation_quaternion;bpy.context.view_layer.update()
class Side(Body,Roll):pass
S=V((-.46,.118,1.58));big=turned(S,RIGHT,'Hold 07',(0,.118,.113),(.85,1,.75))
H0=hold((.54,.093,1.24),1);N1=V((.62,.115,1.92));turned(N1,UP_,off=(.024,.115,.112),k=(1,.6,1))
FR=V((-.36,.05,.26));FL=V((-.04,.05,.36))
for q in (FR,FL):turned(q,.6,'Hold 03',(.005,.05,.047))
U1=V((-.30,.093,2.44));turned(U1,LEFT,k=(1.5,1,1));U2=V((.26,.093,2.76));turned(U2,DOWN)
bpy.context.view_layer.update();c=Side(p);c.settle()
on={A:H0,B:S,L:FL,R:FR}
verts=[big.matrix_world@(m.matrix_world@v.co-big.instance_collection.instance_offset) for m in big.instance_collection.all_objects if m.name.startswith('Resin') for v in m.data.vertices]
lo,hi=min(v.z for v in verts),max(v.z for v in verts)
EDGE=[min((v for v in verts if v.y>.06 and abs(v.z-(lo+(hi-lo)*(n+.5)/8))<.04),key=lambda v:v.x) for n in range(8)]
pts={'s':S,'n':N1,'h':H0,'u1':U1,'u2':U2,'fr':FR,'fl':FL,'sho':S.copy(),**{'e%d'%n:v for n,v in enumerate(EDGE)}}
def face(z):
    """A palm on the front of the hold at this height, off its good edge."""
    return V((-.335,.205-.045*((z-S.z)/.25)**2,z))
def wrong(z,t,free=None,sag=0):
    """Hanging under the hold and pulling down: the palm slides, the hips go with it."""
    h=V((-.02,.44,.84+.55*(z-1.36)-sag))+V((.008*sin(23*t),.006*sin(3.1*t),.006*sin(19*t)));c.roll=-.04
    c.pose(h,{A:H0,L:FL,R:FR},{B:free or face(z)},lean=.08,twist=.05*sin(2.1*t),gaze=.30+.04*sin(2.4*t),pitch=(.10,.10),yaw=.62,spread=.62)
def along(q,w):
    """Smooth path through these points, so a moving glove goes over the lip of a hold and not through it."""
    n=len(q)-1;i=min(int(w*n),n-1);v=w*n-i;a,b,c_,d=(q[max(0,min(n,m))] for m in range(i-1,i+3))
    return .5*(2*b+(c_-a)*v+(2*a-5*b+4*c_-d)*v*v+(3*b-a-3*c_+d)*v**3)
LOOSE=V((.70,.37,1.20))
def shoulder():return rig.matrix_world@rig.pose.bones['upperarm_R'].head
def side(t,far,at=on,free=None,look=.10,bend=0,up=0,D=.633):
    """Straight right arm on the outer edge. far 0..1 swings him from in front of the hold out to his left."""
    c.roll=.04+.21*far;h=V((.10,.56-.18*far+.01*sin(1.9*t),.98+up-.06*far+.008*sin(2.3*t)));reach=D-bend+.002*sin(2.6*t)
    kw=dict(lean=.08+.01*sin(2.7*t),twist=-.10+.02*sin(2.1*t),gaze=look+.03*sin(2.4*t),pitch=(.10,.10),yaw=.30,spread=.45)
    for _ in range(6):c.pose(h,at,free or {},**kw);v=shoulder()-S;h.x+=math.sqrt(max(.01,reach**2-v.y**2-v.z**2))-v.x
    c.pose(h,at,free or {},**kw)
def mat(t,hand,x=.05,y=.50,look=.25,roll=0,sway=.012):
    """Standing on the mat facing the wall, right hand somewhere useful."""
    c.roll=roll;b=sin(2.2*t);h=V((x+sway*b,y,.94+.005*sin(2.9*t)))
    c.pose(h,{L:V((x+.17,y,c.sole)),R:V((x-.17,y+.03,c.sole))},{A:h+V((.28,-.08,-.04+.012*b)),B:V(hand)},lean=.02,twist=.04*b,gaze=look+.03*sin(1.9*t),pitch=(0,0),yaw=.35,spread=.35)
def pose(j,t,u,f):
    c.out(j=='before')
    if j=='pull':wrong(span(1.74,1.56,u),t)
    elif j=='skid':wrong(span(1.56,1.36,u),t)
    elif j=='off':
        w=ease(u/.45);wrong(1.36,t,face(1.36).lerp(V((-.50,.46,.80+.02*sin(5*t))),w),.04*w)
    elif j=='name':mat(t,S+V((-.10+.012*sin(3*t),.10,.02*sin(2.2*t))))
    elif j=='edge':mat(t,V((S.x-.03,S.y+.01,span(hi-.06,lo+.06,ease(u*1.6)))))
    elif j=='down':wrong(span(1.74,1.52,u),t)
    elif j=='little':wrong(span(1.52,1.34,u),t)
    elif j=='across':side(t,.15*ease(u),bend=.07*(1-ease(u*1.4)))
    elif j=='arm':side(t,.2)
    elif j=='lean':side(t,.05+.65*ease(u*1.2))
    elif j in('feet','balance'):side(t,.7)
    elif j=='more':side(t,.25+.70*ease(u*1.1))
    elif j=='secure':side(t,.95+.05*sin(3*t))
    elif j=='free':
        w=ease((u-.1)/.6);k={x:v for x,v in on.items() if x!=A}
        if w<=0:side(t,.8,look=.15)
        else:side(t,.8,k,{A:along([H0,V((.56,.17,1.34)),V((.64,.33,1.32)),LOOSE],w)+V((0,0,.02*sin(4*t)*w))},look=.15)
    elif j=='reach':
        w=ease((u-.05)/.6);k={x:v for x,v in on.items() if x!=A}
        if w>=1:side(t,.45,{**k,A:N1},look=.35,up=.13)
        else:side(t,.8-.35*ease(w*2),k,{A:along([LOOSE,V((.68,.38,1.62)),V((.64,.30,2.01)),V((.62,.15,2.01)),N1],w)+V((0,0,.02*sin(4*t)*(1-w)))},look=.35,up=.13*ease(w*2))
    elif j=='before':c.roll=0;c.stand(-1.35,t,lift=.10,look=.15)
    elif j=='read':mat(t,V((-.22,.92,.90)),y=1.0,look=.45)
    else:mat(t,S,x=.06,look=.30,roll=.07+.05*sin(2.2*t),sway=.04)
    pts['sho']=shoulder();return c.bake(f)
shots=[(0,'pull',(-.18,.3,1.42),3.2,-.35,.0),(6,'skid',(-.30,.15,1.50),1.8,-.20,.02),(10,'off',(-.08,.3,1.20),3.5,-.25,.02),
 (12,'name',(-.22,.3,1.45),2.7,-.45,.03),(17,'edge',(-.40,.1,1.57),1.55,-.25,.03),(22,'down',(-.18,.25,1.52),2.7,-.05,.0),(27,'little',(-.34,.15,1.50),1.75,-.75,.03),
 (31,'across',(-.36,.15,1.55),1.7,-.80,.03),(35,'arm',(-.10,.25,1.46),2.7,.0,.0),(39,'lean',(.04,.3,.99),4.7,.15,.02),
 (47,'feet',(-.12,.15,.42),1.9,-.10,.08),(54,'balance',(.02,.3,.95),4.7,-.12,.02),(62,'more',(.06,.3,1.00),4.4,.12,.02),(66,'secure',(-.20,.2,1.52),2.1,-.30,.03),
 (72,'free',(.12,.3,1.42),3.0,.25,.0),(78,'reach',(.10,.3,1.62),3.6,.10,.0),
 (84,'before',(.0,1.35,1.24),4.3,-.14,.03),(87,'read',(.08,.1,1.98),4.7,.0,.0),(93,'plan',(.05,.3,1.78),4.9,-.22,.0)]
shoot(shots,'lean',pose,pts,lambda at,d,a,v:(at,d-.35*v,a-.10*v),also=[starts[20],starts[79],starts[97]])
