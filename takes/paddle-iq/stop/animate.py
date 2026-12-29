import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from paths import put
import pickleball
# Two of coral's drives. The first lands beside your shoes while you sprint; you are planted for the second and block it into their kitchen.
P,S=.42,1.25;PACE=S/P;C=.55*P;X0=2.6;H1=4.3;LINE=V((X0,2.62,0));STOP=V((X0,4.7,0));WIDE=[V((.38,0,0)),V((-.38,0,0))]
you=add(STOP,you=True);mate=add((5.1,6.9,0),rgb=GREEN);foe=add((3.4,-5.6,0),pi,True);foe2=add((1.3,-5.9,0),pi,True,AMBER)
LAND=V((X0+.35,H1-.47,RADIUS));feed=aimed(foe.contact('drive'),LAND,.70);TB=bounce(feed)
TV=.70;second=aimed(foe.contact('drive'),you.contact('drop'),TV);block=hit(you,'drop',(2.9,-1.25,RADIUS),.90,incoming=second,arrival=TV)
SENT=1.15;before=aimed((3.0,6.2,.8),foe.contact('drive'),SENT);TE=.80;last=aimed(foe.contact('drive'),LINE+V((.36,-.5,RADIUS)),TE)
over=lambda path:next(path.at(k/480)[0].z for k in range(1,600) if path.at(k/480)[0].y*path.launch[0][1]<0)
print('info land',TB,tuple(feed.at(TB)[0]),'speed',feed.at(TB-.01)[1].length,'net',over(feed),over(second),over(block.outgoing),over(last),'pace',block.pace,flush=True)
def flat(name,pts,z,rgb,root):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata([(x,y,z) for x,y in pts],[],[tuple(range(len(pts)))]);return paint(name,mesh,rgb,root)
def paint(name,data,rgb,root):
    mat=bpy.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*rgb,1)
    mat.node_tree.links.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0]);data.materials.append(mat);o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.parent=root;return o
def sign(y):
    """A stop sign lying on the court. It reads from behind you until it is turned."""
    root=bpy.data.objects.new('Stop sign',None);s.collection.objects.link(root);root.location=(X0-.9 if y!=STOP.y-.8 else X0,y,-9)
    ring=lambda r:[(r*cos(pi/8+k*pi/4),r*sin(pi/8+k*pi/4)) for k in range(8)]
    flat('Sign edge',ring(.54),.004,(1,1,1),root);flat('Sign',ring(.49),.006,(.75,.02,.02),root)
    a=bpy.data.curves.new('STOP','FONT');a.body='STOP';a.size=.36;a.align_x=a.align_y='CENTER';a.offset=.008;paint('Sign text',a,(1,1,1),root).location.z=.008;return root
SIGNS=[sign(y) for y in (5.7,4.2,2.7)];here=sign(STOP.y-.8)
kitchen=zone(.06,6.04,.06,2.08,(.13,.09,.55))
def dash(p,at,c,t,f,reach=0,eyes=None):
    """run() with a longer stride: hips are at `at` when t is 0, c seconds into the stride. reach stoops for a ball at the shoes."""
    p.origin=V((at.x,at.y+S*(c/P+.32),0));phase=(t+c)/P
    def foot(i):
        a=phase+.5*i;k=floor(a);w=(a-k)/.62;u=ease(w) if w<1 else 1
        return V(((.13,-.13)[i],-S*(k+u-.5*i),.19*sin(pi*min(1,w))))
    a=2*pi*phase;hips=V((.02*sin(a),-S*(phase+.32),.765+.022*cos(2*a)-.07*reach));pump=.26*sin(a)*(1-reach)
    grip=(hips+V((.30,-.24+pump,.20))).lerp(hips+V((.34,-.50,-.06)),reach);free=(hips+V((-.30,-.24-pump,.20))).lerp(hips+V((-.42,.02,.38)),reach)
    return p._bake(f,[foot(0),foot(1)],hips,-.18*sin(a)*(1-reach)-.25*reach,.38+.36*reach,grip,Q(Y,1.1+1.15*reach)@Q(X,-.3*(1-reach)),free,.2*sin(a)*(1-reach),'run',t,eyes if eyes is not None else ball.location)
def plant(p,f,t,w,eyes=None):
    """The stop: the back shoe swings up level, hips drop, paddle comes out in front. w runs 0 to 1, then it only breathes."""
    p.origin=STOP.copy();q=f/fps*2.7;b=sin(q);c=cos(1.6*q);v=ease(w*1.6);e=ease(w)
    feet=[WIDE[0].copy(),V((-.16,.72,.16)).lerp(WIDE[1],v)];feet[1].z=.16*(1-v)+.05*sin(pi*v)
    hips=V((.05,.30,.80)).lerp(V((.02*b,.05+.01*c,.71+.012*c)),e);grip=(hips+V((.30,-.05,.22))).lerp(V((.13+.02*b,-.52,.98+.02*c)),e);free=(hips+V((-.30,-.40,.25))).lerp(V((-.20,-.44+.012*b,.96+.02*c)),e)
    return p._bake(f,feet,hips,.05*b,.36-.10*e,grip,Q(Y,1.1-.75*e+.05*b),free,.04*b,'ready',t,eyes if eyes is not None else ball.location)
def wide_stroke(t,f):
    keep=pickleball._FEET;pickleball._FEET=tuple(WIDE);r=you.stroke('drop',t,f,watch=ball.location,pace=block.pace);pickleball._FEET=keep;return r
def pray(f,t,w):
    q=f/fps*2.7;b=sin(q);c=cos(1.6*q);hips=V((.015*b,.0,.80+.012*c-.03*w));at=V((.02*b,-.36,1.10+.03*sin(2.6*q)))
    return you._bake(f,STAND,hips,.03*b,.16,READY_GRIP.lerp(at+V((.045,0,0)),w),Q(X,1.0*w)@Q(Y,.55*(1-w)),OFF_HAND.lerp(at+V((-.055,-.01,.03)),w),0,'ready',t,ball.location)
ONE={'sprint','kitchen','went','shoes','course','cant','running','runin'};TWO={'watch','swing','stop','feet','paddle','hit','again'};HELD={'fine','ask'}
def motion(j,t,f,u,q):
    m={};you.facing=Q();mate.origin=V((8 if j=='ask' else 5.1,6.9,0))
    for k,o in enumerate(SIGNS):put(o,j in('there','fine') or j=='stops' and u>=(0,.49,.67)[k],f);o.rotation_euler.z={'stops':pi,'there':pi/2}.get(j,0);o.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
    put(here,j=='stop',f);show(kitchen,j in('kitchen','runin','there'),f)
    # The clock is time since coral's drive.
    if j in HELD:path=None;flight=(None,0)
    elif j=='pray':path=last.bake(ball,t,f);flight=(last,t)
    elif j in ONE:path=feed.bake(ball,t,f);flight=(feed,t)
    elif t<0:path=before.bake(ball,SENT+t,f);flight=(before,SENT+t)
    elif t<TV:path=second.bake(ball,t,f);flight=(second,t)
    else:path=block.outgoing.bake(ball,t-TV,f);flight=(block.outgoing,t-TV)
    if j in ONE:
        m.update([dash(you,V((X0,H1,0)),C,t-TB,f,ease((t-TB+.17)/.13)*(1-ease((t-TB-.16)/.2)) if j in('cant','running') else 0)])
    elif j in('watch','swing'):m.update([dash(you,STOP+V((0,.36,0)),.05,t+.17,f)])
    elif j=='stop':m.update([plant(you,f,t,u*1.5)])
    elif j in('feet','paddle'):m.update([plant(you,f,t,1)])
    elif j=='hit':you.origin=STOP.copy();m.update([wide_stroke(t-TV,f)])
    elif j=='again':m.update([dash(you,STOP,.1,.70*u,f)])
    elif j=='stops':m.update([dash(you,V((X0,7.0,0)),0,1.32*u,f)])
    elif j=='there':m.update([dash(you,V((X0,3.0,0)),.55*P,.45*(u-1),f)])
    elif j=='pray':
        you.origin=LINE.copy();eye=V(camera(j,t,u)[0]);m.update([pray(f,t,ease(u*4+.25))]);look(you,f,eye+Z*3,eye,ease((u-.42)*5))
    else:
        you.origin=LINE.copy();eye=V(camera(j,t,u)[0]);w=ease((u-.1)*3);m.update([stand(you,f,t,'slack' if j=='fine' else 'shrug',.6 if j=='fine' else w)])
        look(you,f,LINE+V((0,-3,1.2)),eye,ease(u*5) if j=='fine' else 1,nod=.18*max(0,sin(2*pi*u)) if j=='fine' else 0)
        key(ball,f,world(you,you.objects['Grip.R'].location)+Z*.093,Q());path=[ball.name,None,you.objects['Grip.R'].name]
    if j=='course':m.update([stand(foe,f,t,'shrug',ease(u*3))]);look(foe,f,V((X0,2.6,1.2)),camera(j,t,u)[0],ease((u-.3)*4))
    elif j in ONE|TWO and t<.6:m.update([foe.stroke('drive',t,f,watch=ball.location)])
    if flight[1]<=0:flight=(None,0)
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    props.mouth(foe,f,'open',.4+.5*abs(sin(9*q)) if j=='course' else 0);props.mouth(you,f,'open',.9 if j in('shoes','cant','runin') else 0)
    return m,path,*flight
def camera(j,t,u):
    H=V((X0,H1,0))
    if j=='sprint':return H+V((1.75,-2.75,.66)),H+V((.06,-.36,.57)),32
    if j=='kitchen':return (X0-.9,10.2,2.3),(X0+.15,2.4,.62),36
    if j=='went':return (3.35,-2.6,1.75),(2.85,4.6,.6),46
    if j=='shoes':return LAND+V((1.35,-1.25,.42)),LAND+V((-.12,.18,.28)),38
    if j=='course':return foe.origin+V((-.5,3.5,1.35)),foe.origin+V((-.03,0,1.0)),40
    if j=='cant':return H+V((2.7,-2.1,.95)),H+V((.12,-.26,.50)),33
    if j=='running':  # The only moving camera: it runs alongside.
        y=H1-PACE*(t-TB);return (X0+3.7,y-.7,.9),(X0,y+.05,.72),36
    if j=='watch':return foe.origin+V((-1.3,2.5,1.25)),foe.origin+V((-.16,0,1.02)),42
    if j=='swing':return (3.3,11.6,2.0),(3.06,0,.9),58
    if j=='stop':return STOP+V((1.0,-3.7,1.35)),STOP+V((.04,0,.48)),33
    if j=='feet':return STOP+V((.25,-2.5,.75)),STOP+V((0,0,.33)),38
    if j=='paddle':return STOP+V((2.6,-2.0,1.2)),STOP+V((.0,-.15,.82)),34
    if j=='hit':return STOP+V((1.9,-3.0,1.0)),STOP+V((.22,-.3,.78)),36
    if j=='again':return (4.0,-1.5,1.6),(2.75,3.0,.82),33
    if j=='stops':return (X0-.1,10.4,5.4),(X0-.35,4.3,.1),35
    if j=='there':return (X0+3.7,1.6,1.5),(X0-.2,3.2,.52),30
    if j=='fine':return LINE+V((.6,-3.4,1.5)),LINE+V((-.24,0,.86)),30
    if j=='ask':return LINE+V((.35,-2.6,1.4)),LINE+V((.19,0,1.02)),29
    if j=='runin':return (X0+1.1,9.6,1.25),(X0+.42,3.4,.70),38
    return LINE+V((.75,-3.3,1.2)),LINE+V((.10,-.1,.60)),32
def blade(p):bpy.context.view_layer.update();return p.paddle.matrix_world@V((0,0,.24))
def marks(j,t,u):
    if j in('shoes','sprint'):return dict(land=[LAND])
    if j in('watch','swing'):return dict(paddle=[blade(foe)])
    if j=='feet':return dict(feet=[STOP+V((.36,-.30,.0)),STOP+V((-.36,-.30,.0))])
    if j=='paddle':return dict(front=[STOP+V((0,-.16,1.0)),blade(you)])
    if j=='stops':return dict(sign=[o.location+V((-.8,0,9 if o.location.z<-1 else 0)) for o in SIGNS])
    return {}
shots=[(0,'sprint',TB-.085,TB-.012),(3,'kitchen',.03,.42),(6,'went',.29,.62),(10,'shoes',TB-.12,TB+.075,[TB]),(14,'course',TB+.1,TB+.5),(18,'cant',TB-.10,TB+.11,[TB]),(22,'running',TB+.05,TB+.62),
 (26,'watch',-.62,-.40),(30,'swing',-.50,-.17),(35,'stop',-.16,-.02),(36,'feet',.02,.16),(38,'paddle',.18,.50),(42,'hit',TV-.13,TV+.13,[TV]),(45,'again',TV+.13,TV+.75),
 (48,'stops',TV+.2,TV+.85),(56,'there',TV+.8,TV+1.1),(60,'fine',0,.6),(62,'ask',.6,1.5),(66,'runin',TB-.50,TB-.06),(72,'pray',TE-.42,TE-.03)]
shoot(shots,motion,camera,marks)
