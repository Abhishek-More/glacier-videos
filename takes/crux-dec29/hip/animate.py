import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from mathutils import Quaternion as Q
TILT=.22  # 13 degrees past vertical. Contacts and hips below are in wall space; W() takes them to the world.
p['Wall angle'].rotation_euler.x=-TILT;bpy.context.view_layer.update();M=p['Wall angle'].matrix_world.copy();W=lambda v:M@V(v)
for o in p:
    if o.type=='LIGHT':o.matrix_world=M@o.matrix_world
# His left is +x and his right is -x. No hold moves at any point in the video.
HL=hold((.455,.093,1.99),1);HR=hold((-.32,.093,1.76),1);G=hold((-.32,.093,2.54),1)
thin=s.collection.objects[-1];thin.scale.z*=.6;thin.location.z=G.z-.081*.6  # A slimmer target, so the gap under it is easy to see.
FL=hold((.30,.05,.62),0);FR=hold((-.24,.05,.66),0)
bpy.context.view_layer.update()
X=V((1,0,0));TURN=1.42;SQ=V((-.02,.50,1.33));IN=V((-.05,.262,1.47))
class Guides(Climber):
    """Turns feet, knees, elbows and head by self.k: 0 is square to the wall, 1 is right hip in."""
    k=0;head=0
    def pose(self,hips,contacts,free,**kw):
        super().pose(hips,contacts,free,**kw);k=self.k
        for i,side in enumerate('LR'):
            g=1-2*i;a=g*.40+(1.22-g*.40)*k
            p[FEET[i]].rotation_quaternion=Q(Z,a)@Q(X,.10)@self.flat[i]
            foot=p[FEET[i]].location;b=g*.75+(1.45-g*.75)*k;p['Knee guide.'+side].location=(hips+foot)/2+1.2*V((sin(b),-cos(b),.1))
            p['Elbow guide.'+side].location=hips+V((g*.75,.30,.10)).lerp(V((.85,1.05,.48) if i==0 else (-.5,.75,-.1)),k)
        self.bones['neck'].rotation_quaternion=Q((0,1,0),self.head)@self.bones['neck'].rotation_quaternion
        bpy.context.view_layer.update()
class Turner(Body,Guides):pass
c=Turner(p);PT={k:W(v) for k,v in dict(hl=HL,hr=HR,g=G,fl=FL,fr=FR).items()}
at={A:HL,B:HR,L:FL,R:FR}
def joints():
    for n,b in dict(sr='upperarm_R',sl='upperarm_L',er='lowerarm_R',el='lowerarm_L',tr='thigh_R',tl='thigh_L',kr='calf_R',kl='calf_L').items():PT[n]=rig.matrix_world@c.bones[b].head
    q=M.inverted()@PT['sr'];PT['sw']=W((q.x,0,q.z));u=(PT['tr']-PT['tl'])*.75;PT['h0'],PT['h1']=PT['tl']-u,PT['tr']+u
def body(t,k,right=None,amp=1,shift=V(),look=.35,shake=0,head=-.55):
    """k turns him in. right is a wall point for the free right hand; None keeps it on its first hold."""
    h=SQ.lerp(IN,k)+V((0,.04*sin(pi*k),0))+V((.008*sin(2.3*t),.006*sin(3.1*t),.006*sin(2.7*t)))*amp+shift+V((.004*sin(41*t),.003*sin(37*t),.004*sin(47*t)))*shake
    c.k=k;c.head=.02*sin(1.7*t)+head*k;on=dict(at);free={}
    if right is not None:
        del on[B]
        if (right-G).length<1e-6:on[B]=G
        else:free[B]=right
    c.pose(h,on,free,lean=-.03*(1-k)+.01*sin(2.9*t),twist=TURN*k+.015*sin(2.1*t),gaze=look+.03*sin(2.4*t));joints();return h
def stretch(t,k,push=1,**kw):
    """Right arm at full length toward the goal, from wherever the shoulder is."""
    body(t,k,**kw);s0=M.inverted()@PT['sr'];d=G+V((0,.02,0))-s0;body(t,k,s0+d.normalized()*min(d.length,FULL-.03*(1-push)),**kw)
FULL=sum(c.bones[n].length for n in('upperarm_R','lowerarm_R'))+p['Wrist.R'].location.length-.004
# Still points for the drawn arrows: where joints start and end, the swing of each heel, the first miss, and the lean of the wall.
for n in range(9):
    body(0,n/8);bpy.context.view_layer.update()
    for q in 'LR':PT[f'h{q}{n}']=rig.matrix_world@c.bones['foot_'+q].head
    if n in(0,8):PT.update({a+str(n//8):PT[b].copy() for a,b in(('s','sr'),('t','tr'),('u','kl'),('v','kr'))})
stretch(0,0);PT['old']=p['Grip.R'].matrix_world.translation.copy();PT['under']=W(G+V((0,.03,-.105)))
PT['base']=W((-.75,0,.55));PT['lean']=W((-.75,0,2.45));PT['plumb']=V((PT['base'].x,PT['base'].y,PT['lean'].z))
def miss(t,u=0,**kw):stretch(t,0,1-.6*(.5+.5*sin(5.2*t+1.2)),look=.50,shake=1,**kw)
def reach(t,v,**kw):
    v=ease(v);body(t,1,HR.lerp(G,v)+V((-.07*sin(pi*v),.13*sin(pi*v),0)) if 0<v<1 else G if v>=1 else None,look=.35+.25*v,**kw)
def pose(j,t,u,f):
    if j in('miss','hips','face','far'):miss(t)
    elif j=='short':
        q=t-starts[10];stretch(t,0,1-.9*(q<0)*ease(-q/.25)*ease((.5+q)/.25) if q<0 else 1-.25*(.5+.5*sin(6*t)),look=.50,shake=1)
    elif j=='right':
        v=ease((u-.15)/.6);body(t,0);sh=M.inverted()@PT['sr'];d=G-sh;a=sh+d.normalized()*(FULL-.03);body(t,0,None if v>=1 else a.lerp(HR,v)+V((0,.10*sin(pi*v),0)),look=.50-.3*v)
    elif j=='turn':body(t,ease((u-.08)/.74))
    elif j=='toes':body(t,ease((u-.10)/.75))
    elif j=='knees':body(t,ease((u-.05)/.70),look=.1)
    elif j=='closer':body(t,ease((u-.12)/.62))
    elif j=='straight':body(t,1,look=.3)
    elif j=='again':reach(t,span(0,1,(u-.05)/.85))
    elif j=='bent':body(t,0,shift=V((0,-.10,.10)),look=.2,shake=1.6)
    elif j=='rest':
        body(t,1);d=(M.inverted().to_3x3()@V((0,0,-1)))*.55;body(t,1,M.inverted()@PT['sr']+d+V((-.21+.03*sin(2.9*t),.04,0)),look=.15,head=.5)
    else:body(t,1,G,look=.45)
    return c.bake(f)
close=((-.24,.10,2.34),1.55,-.55,.0);side=((-.14,.27,2.08),2.6,-1.15,.0);front=((-.08,.32,1.98),3.1,-.45,.0)
shots=[(0,'miss',*front),(7,'short',*close),(15,'hips',(-.02,.55,1.38),1.9,-.40,.12),(20,'face',(-.05,.36,1.74),3.8,-1.25,.02),(25,'far',*side),
 (32,'right',(-.08,.25,1.92),3.2,-.40,.0),(38,'turn',(-.05,.30,1.70),3.7,-.80,.05),(45,'toes',(-.10,.10,.66),2.1,-.12,.45),(49,'knees',(-.07,.22,1.0),2.6,-.35,.10),
 (55,'closer',*side),(63,'straight',(.10,.25,1.90),3.0,.22,.0),(70,'again',*front),(73,'same',(-.02,.2,1.54),5.2,-.25,.0),(78,'longer',*close),
 (83,'steep',(0,.22,1.72),4.7,-1.30,.0),(89,'bent',(0,.25,1.86),3.4,-.20,.0),(94,'rest',(.08,.28,1.87),3.5,.95,.28)]
shots=[(k,j,W(v),*r) for k,j,v,*r in shots]
shoot(shots,'turn',pose,PT,lambda at,d,a,v:(at,d-.25*v,a+.18*v),also=[starts[10]-.1,starts[10]+.05,starts[42]])
