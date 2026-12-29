import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from mathutils import Quaternion as Q
TILT=.44  # 25 degrees off vertical, leaning away from him. Contacts and hips below are in wall space; W() takes them to the world.
HIGH=.45  # He starts this far up the wall.
p['Wall angle'].rotation_euler.x=TILT;p['Move climber'].location.z=HIGH;bpy.context.view_layer.update();M=p['Move climber'].matrix_world.copy();W=lambda v:M@V(v);UPW=M.inverted().to_3x3()@Z
next(n for n in s.world.node_tree.nodes if n.type=='MIX_RGB').inputs[2].default_value=(.13,.20,.31,1)  # A lighter room behind the side views, so black legs read.
SIDE=[o for o in p if o.parent==p['Wall angle'] and o.location.x>.57]  # Everything right of this seam hides in the pure side views, so the wall shows as a clean leaning edge.
X=V((1,0,0));HL,HR=V((.40,.093,1.90)),V((-.36,.093,1.84))
for q in(HL,HR):hold(q+Z*HIGH,1)
FL,FR=V((.22,.012,.44)),V((-.22,.012,.41));PL,PR=V((.36,.078,1.21)),V((-.34,.078,1.17))  # Shoes and low palms press on bare wall.
over=lambda foot,z,x=0:V((x,foot.y+UPW.y/UPW.z*(z-foot.z),z))  # Hips straight above this shoe point.
MID=(FL+FR)/2;HUG=V((0,.165,1.22));OUT=over(MID,1.14)
red=bpy.data.materials.new('Mat | skid');red.use_nodes=True;n=red.node_tree.nodes['Principled BSDF'].inputs
n['Base Color'].default_value=n['Emission Color'].default_value=(1,.03,.03,1);n['Emission Strength'].default_value=.9
SKID=[]
for k in 'LR':  # Three thin marks above each shoe, as long as its slide.
    m=bpy.data.meshes.new('Skid.'+k);m.from_pydata([(a+b,0,z) for a in(-.045,0,.045) for b,z in((-.007,0),(.007,0),(.007,1),(-.007,1))],[],[(i,i+1,i+2,i+3) for i in(0,4,8)]);m.materials.append(red)
    o=bpy.data.objects.new(m.name,m);s.collection.objects.link(o);o.parent=p['Move climber'];SKID.append(o)
class Guides(Climber):
    """self.k: 0 has knees out to the sides against the wall, 1 has knees over the toes. self.head turns the head to his left."""
    k=0;head=0
    def pose(self,hips,contacts,free,**kw):
        super().pose(hips,contacts,free,**kw);k=self.k
        for i,side in enumerate('LR'):
            g=1-2*i;p['Knee guide.'+side].location=hips+V((g*.80,-.10,-.40)).lerp(V((g*.50,-.60,-.30)),k)
            p['Elbow guide.'+side].location=hips+V((g*.95,.25,.20))
        self.bones['neck'].rotation_quaternion=Q((0,1,0),self.head)@self.bones['neck'].rotation_quaternion
        bpy.context.view_layer.update()
class Slab(Body,Guides):pass
c=Slab(p);PT={'w0':W((.58,0,.16)),'w1':W((.58,0,2.30))};PT['plumb']=PT['w0']+Z*(PT['w1'].z-PT['w0'].z)
def body(t,k,hands=None,slip=(0,0),lift=V(),look=.3,head=0,twist=0,feet=None,amp=1,lean=None,free=None,heel=0):
    """k moves the hips from hugging (0) to above the shoes (1). slip slides each shoe down the wall."""
    f=feet or {L:FL,R:FR};h=HUG.lerp(OUT,k)+lift+V((.007*sin(2.3*t),.006*sin(3.1*t)+.006,.007*sin(2.7*t)))*amp-Z*.9*sum(slip)/2
    on=dict({A:HL,B:HR} if hands is None else hands);free=dict(free or {});pitch=-.18-.62*k
    for key,v,q in zip(FEET,slip,(0,1)):
        if v:free[key]=f[key]-Z*v
        elif key not in free:on[key]=f[key]
        o=SKID[q];o.location=V((f[key].x,.004,f[key].z-v+.05));o.scale.z=max(v,1e-4);o.hide_render=not v
    c.k=k;c.head=head+.02*sin(1.7*t)
    c.pose(h,on,free,lean=(.02-.17*k if lean is None else lean)+.01*sin(2.9*t),twist=twist+.015*sin(2.1*t),gaze=look+.03*sin(2.4*t),pitch=(pitch,pitch+heel),yaw=.18)
    hip=p['Hips'].matrix_world.translation.copy();foot=(p[L].matrix_world.translation+p[R].matrix_world.translation)/2
    PT.update(hip=hip,foot=V((hip.x,foot.y,foot.z)),top=V((hip.x,foot.y,hip.z+.42)),over=V((hip.x,foot.y,hip.z)),back=hip+M.to_3x3()@V((0,.34,0)))
    for n,k_ in(('L',L),('R',R)):q=M.inverted()@p[k_].matrix_world.translation;PT['p'+n]=W(q+V((0,-.01,-.03)));PT['q'+n]=W(q+V((0,.38,-.03)))
def travel(a,b,v,arc=.12):v=ease(v);return a.lerp(b,v)+V((0,arc*sin(pi*v),0))
def limbs(moves):
    """moves: limb -> (from, to, progress). Splits them into planted and moving."""
    on={};free={}
    for k,(a,b,v) in moves.items():
        if v<=0:on[k]=a
        elif v>=1:on[k]=b
        else:free[k]=travel(a,b,v)
    return on,free
LOW={A:PL,B:PR}
slide=lambda t,a,v:tuple(max(1e-3,b+v*t*r+.012*sin(23*t+q)) for b,r,q in((a+.02,1,0),(a+.01,1.12,1.3)))
view=None
def pose(j,t,u,f):
    global view
    if j!=view:
        view=j
        for o in SIDE:o.hide_render=j in EDGE;o.keyframe_insert('hide_render',frame=f)
    a=t-(starts[CUT[j]])
    if j=='slide':body(t,0,slip=slide(a,.07,.13),look=.28)
    elif j=='skid':body(t,0,slip=slide(a,.02,.24),look=.2)
    elif j=='off':v=min(1,a/.55);w=.03*sin(9*a)*math.exp(-2*a);body(t,0,slip=(.12+.22*v*v+w,.14+.21*v*v-w),lift=V((.02*sin(5*a),0,-.05*ease(v))),look=.45)
    elif j=='lean':body(t,.08-.08*cos(3.4*a),look=.3+.2*sin(2*a))
    elif j=='slab':body(t,.04,look=.45)
    elif j=='close':v=ease(u/.8);body(t,.30*(1-v),look=.35-.10*v,head=.45*v)
    elif j=='safer':body(t,0,lift=V((.03*sin(3.4*a),0,.02*sin(4*a))),head=.45,look=.25)
    elif j=='look':body(t,.10+.10*sin(4*a),look=.3)
    elif j=='leanin':body(t,.75*(1-ease((u-.08)/.75)))
    elif j=='miss':v=ease((t-starts[39])/.9);body(t,.35*(1-ease(a/.45)),look=.3,slip=(.05*v,.06*v))
    elif j=='slip':body(t,0,slip=slide(max(0,a-.16),.0,.22) if a>.16 else (0,0))
    elif j=='slip2':v=min(1,a/.6);body(t,0,slip=(.05+.22*v*v,.07+.22*v*v),lift=V((0,0,-.04*v)),look=.45)
    elif j=='hipsout':body(t,.45*ease(u/.9))
    elif j=='away':body(t,.15+.75*ease((u-.05)/.8))
    elif j=='over':body(t,.30+.70*ease((t-starts[56]-.10)/(starts[61]-starts[56]-.12)))
    elif j=='low':
        on,free=limbs({A:(HL,PL,(u-.08)/.45),B:(HR,PR,(u-.36)/.45)});body(t,1,on,free=free,look=.3-.25*ease(u))
    elif j=='light':
        v=.5-.5*cos(2*pi*a/.37);q=PL+V((0,.055,.012))*v;body(t,1,{B:PR},free={A:q+V((0,.001,0))},look=-.1)
    elif j=='balance':body(t,1,LOW,lift=V((.05*sin(4.2*a),0,0)),look=.1,twist=.06*sin(4.2*a))
    elif j=='weight':body(t,1,LOW,lift=over(MID,1.14-.07*sin(pi*ease(u/.85)))-OUT,look=-.05)
    elif j=='press':body(t,1,LOW,lift=over(MID,1.14-.05*ease(u/.7))-OUT)
    elif j=='hold':
        up=FL+V((0,0,.17));v=(u-.05)/.42;r=ease((u-.42)/.5);on,free=limbs({L:(FL,up,v)});z=1.14+.09*r;foot=FR.lerp(up,.15+.5*r)
        body(t,1,{A:PL+Z*.18,B:HIGHER},lift=over(foot,z,-.05+.10*r)-OUT,feet={L:on.get(L,up),R:FR},free=free,look=.1+.2*r,heel=.6*r)
    elif j=='trust':v=ease((u-.55)/.35);body(t,1,{B:HIGHER},lift=over(MID,1.09+.08*ease(u/.45))-OUT,free={A:TALL+V((.02*sin(3*t),.01,.02*sin(2.6*t)))},look=-.55+.55*v,head=.3+.3*v,twist=.15+.2*v,lean=-.12)
    else:body(t,1-.28*sin(pi*max(0,min(1,(t-starts[92])/.9)))**2,{B:HIGHER},lift=over(MID,1.17)-OUT,free={A:TALL+V((.10,.06,.16))*sin(pi*min(1,a/1.1))**2+V((.02*sin(3*t),.01,.02*sin(2.6*t)))},look=0,head=1.3,twist=.75+.03*sin(3*a),lean=-.20)
    for o in SKID:
        for prop in('location','scale','hide_render'):o.keyframe_insert(prop,frame=f)
    return c.bake(f)
TALL=V((.42,.60,1.22));HIGHER=V((-.36,.078,1.34))
sidecam=((0,.26,1.13),4.55,1.5,.0);EDGE=('lean','miss','over','weight')
shots=[(0,'slide',(.02,.25,.92),4.2,1.0,.06),(4,'skid',(0,.10,.36),1.75,.55,.18),(9,'off',(0,.25,.78),4.05,.30,.0),(12,'lean',(0,.26,1.10),4.5,1.5,.0),(18,'slab',(0,.25,1.13),4.5,.45,.10),
 (22,'close',(.02,.24,1.71),2.2,1.35,.05),(25,'safer',(0,.25,1.20),4.6,-.45,.45),(27,'look',(0,.22,1.22),1.6,.95,.08),(32,'leanin',(0,.28,1.17),4.4,1.10,.55),(36,'miss',*sidecam),
 (42,'slip',(0,.10,.36),1.75,-.75,.15),(47,'slip2',(0,.25,.82),4.15,-.50,.05),(48,'hipsout',(0,.30,1.15),2.1,1.05,.05),(52,'away',(0,.28,1.17),4.4,1.10,.55),(56,'over',*sidecam),
 (62,'low',(0,.30,1.50),3.0,.40,.10),(66,'light',(.26,.18,1.23),1.35,.95,.12),(70,'balance',(0,.32,1.16),4.8,-.40,.15),(71,'weight',*sidecam),(76,'press',(0,.12,.34),1.6,.80,.12),
 (80,'hold',(0,.30,.68),2.6,-.75,.08),(83,'trust',(0,.30,1.18),4.5,1.0,.70),(89,'end',(.04,.40,1.50),2.85,.98,.04)]
CUT={r[1]:r[0] for r in shots};shots=[(k,j,W(v),*r) for k,j,v,*r in shots]
if __name__=='__main__':shoot(shots,'slab',pose,PT,lambda at,d,a,v:(at,d-.25*v,a+.45*v),also=[starts[59],starts[80]+.3])
