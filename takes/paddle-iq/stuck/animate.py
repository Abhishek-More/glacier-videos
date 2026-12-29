import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from paths import dots,put
import pickleball
# Your left is +X, and it is screen left whenever the camera is behind you. The net players punch down on a high volley.
pickleball._STROKES['volley']=((.24,-.50,1.33),.80,-.06,.12,.40,-.12,.20)
# Amber's only answer to a ball at the shoes: a scoop beside the front foot. Nobody else plays a drop in this take.
pickleball._STROKES['drop']=((.52,0,.36),2.45,.40,.19,.45,.24,.22)
from pickleball import _swing
HOME=V((1.75,2.82,0));MATE=V((4.45,2.72,0));NET=V((1.75,-2.70,0));BACK=V((4.45,-6.1,0))
you=add(HOME,you=True);mate=add(MATE,rgb=GREEN);foe=add(NET,pi,True);foe2=add(BACK,pi,True,AMBER)
# One ball from amber, and your two answers to it. The clock is time since your shot.
TF=1.0;feed=aimed(foe2.contact('drive'),you.contact('drive'),TF)
TB=.50;wrong=hit(you,'drive',foe.contact('volley'),TB,incoming=feed,arrival=TF);bad=wrong.outgoing
SHOE=HOME+V((-.50,-.30,RADIUS));TS=.40;punch=hit(foe,'volley',SHOE,TS,incoming=bad,arrival=TB);down=punch.outgoing
def meet(path):
    """Where amber stands so the ball climbs onto the low paddle just after its bounce."""
    t=climb(path,foe2.contact('drop').z);gap=path.at(t)[0]-foe2.contact('drop');foe2.origin=foe2.origin+V((gap.x,gap.y,0));return t,foe2.origin.copy()
LAND=V((3.88,-5.40,RADIUS));TG=.70;right=hit(you,'drive',LAND,TG,incoming=feed,arrival=TF);good=right.outgoing;TL,DEEP=meet(good)
TU=1.10;lift=hit(foe2,'drop',mate.contact('volley'),TU,incoming=good,arrival=TL);up=lift.outgoing
LAND2=LAND+V((.1,.50,0));TA=.58;press=hit(mate,'volley',LAND2,TA,incoming=up,arrival=TU);again=press.outgoing;TM,DEEP2=meet(again)
foe2.origin=BACK.copy();T2=TL+TU  # Your partner's volley, on the same clock.
def over(p):return next(k/480 for k in range(1,900) if p.at((k-1)/480)[0].y*p.at(k/480)[0].y<=0)
OG=over(good);TAPE=good.at(OG)[0]
print('info deep',tuple(DEEP),tuple(DEEP2),'lift at',TL,TM,'pace',wrong.pace,punch.pace,right.pace,lift.pace,press.pace,'net',[round(p.at(over(p))[0].z,2) for p in (feed,bad,down,good,up,again)],'peak',max(up.at(k/50)[0].z for k in range(55)),'contacts',tuple(foe.contact('volley')),tuple(you.contact('drive')),flush=True)
assert -6.6<DEEP.y<-5.7 and .95<TAPE.z<1.25
BAD=(1,.10,.07);GO=(.10,1,.22);SUN=(1,.72,.12)
reds=dots(bad,.04,TB-.03,BAD,.038,.27);greens=dots(good,.04,TG,GO,.038,.27);steep=dots(down,.03,TS-.01,BAD,.05,.26);rise=dots(up,.05,TU-.03,SUN,.026,.17)
hot=zone(.06,3.02,-6.65,-2.16,RED);safe=zone(3.08,6.04,-6.65,-2.16,(.03,.36,.13))

def scoop(t,f,pace):
    """Folded right down over the front foot, then the paddle lifts the ball from beside the shoe."""
    on=ease((t+.55)/.40)*(1-ease((t-.35)/.5));go=ease((t+.2)/.4);q=f/fps*2.7;b=sin(q);c=cos(1.6*q);grip,rot=_swing('drop',t,pace)
    grip.z+=max(0,.025-grip.z-min((rot@V((x,y,z))).z for x in(-.124,.124) for y in(-.014,.014) for z in(.167,.318,.356)))  # Keep the blade off the floor.
    hips=V((.05*on+.03*b*(1-on),.10*on,.80-.40*on+.10*go*on+.008*c));free=OFF_HAND.lerp(V((-.50,.02,.92+.2*go+.02*c)),on)
    return foe2._bake(f,[V((.31,-.24,0)),V((-.33,.18,0))],hips,on*(.40-.60*go),.16+on*(.90-.34*go),grip,rot,free,on*(.18-.36*go)+.02*b,'drop',t,ball.location)
def caught(f,t,w):
    """Late and folded over a ball by the free-side shoe, with the paddle still on the other side."""
    q=f/fps*2.7;b=sin(q);c=cos(1.6*q);hips=V((.07*w+.02*b,.08+.10*w,.78-.10*w+.012*c))
    grip=READY_GRIP.lerp(V((.24+.02*b,-.52,.62+.02*c)),w);free=OFF_HAND.lerp(V((-.52,.10,1.06+.03*c)),w)
    return you._bake(f,[V((.30,0,0)),V((-.27,0,0))],hips,-.16*w+.03*b,.18+.30*w,grip,Q(Y,.55+1.5*w),free,-.14*w+.03*b,'ready',t,ball.location)
WRONG={'straight','player','set','punch','feet'};ASK={'choice','near','end'}
def motion(j,t,f,u,q):
    m={};you.origin=HOME.copy();foe.origin=NET.copy();foe2.origin=(DEEP2 if j in('again','dont') else BACK if j in WRONG|ASK|{'partner','base'} else DEEP).copy();mate.origin=MATE+V((1.3,0,0))*(j in('straight','fly','choice','set'))+V((.5,3.4,0))*(j=='punch')  # Out of frame there, not half in it.
    show(hot,j in('straight','player','other','base','near'),f);show(safe,j in('other','partner','base','fly','dont','near'),f)
    put(reds,j=='straight' or j in ASK,f);put(greens,j in('other','fly') or j in ASK,f);put(rise,j=='bend',f);put(steep,j=='punch',f)
    if t<0:flight=(feed,TF+t)
    elif j in WRONG:flight=(bad,t) if t<TB else (down,t-TB)
    elif t<TL:flight=(good,t)
    elif t<T2:flight=(up,t-TL)
    else:flight=(again,t-T2)
    path=flight[0].bake(ball,flight[1],f)
    if j=='feet':m.update([caught(f,t,ease((t-TB-TS+.16)/.22))])
    elif j not in ASK and -.57<t<.60:m.update([you.stroke('drive',t,f,watch=ball.location,pace=(wrong if j in WRONG else right).pace)])
    if j in WRONG and t>TB-.55:m.update([foe.stroke('volley',t-TB,f,watch=ball.location,pace=punch.pace)])
    if j in ASK|{'partner','base'}:m.update([foe2.stroke('drive',t+TF,f,watch=ball.location,pace=1.4)])
    elif j in('again','dont'):m.update([scoop(t-T2-TM,f,1.2)])
    elif j=='forward':
        foe2.origin=DEEP.copy();m.update([shuffle(foe2,t-TL-.42,f,V((0,-(DEEP2.y-DEEP.y),0)),1,.50)])
    elif j in('fly','land','bend'):m.update([scoop(t-TL,f,lift.pace)])
    if j in('keep','dont'):m.update([mate.stroke('volley',t-T2,f,watch=ball.location,pace=press.pace)])
    if j=='dont':m.update([stand(foe,f,t)]);look(foe,f,ball.location,head(foe2),ease(u*3))
    if j=='choice':m.update([stand(you,f,t)]);look(you,f,NET+Z,BACK+Z*.4,ease((u-.35)*3))
    if j=='end':eye=V(camera(j,t,u)[0]);m.update([stand(you,f,t,'shrug',.8*ease((u-.25)*3))]);look(you,f,NET+Z,eye,ease((u-.04)*5))
    if flight[1]<=0:flight=(None,0)
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    props.mouth(you,f,'open',.8 if j=='feet' else 0);props.mouth(foe2,f,'open',.7 if j in('bend','again') else 0)
    for n in('Toe edge.L','Toe edge.R'):assert you.objects[n].matrix_world.translation.y>2.14,('in the kitchen',j,t)
    return m,path,*flight
def camera(j,t,u):
    if j in('straight','fly'):return (2.95,6.7,2.6),(2.5,-1.5,.15),30
    if j=='player':return (3.2,1.8,2.1),(1.50,-2.7,.88),38
    if j=='other':return (3.05,8.6,5.0),(3.05,-2.0,-.4),34
    if j=='set':return (2.6,-5.9,2.0),(1.75,2.2,-.05),28
    if j=='punch':return (-5.3,.06,1.35),(1.6,.06,.80),21.5
    if j=='feet':return HOME+V((-.05,-2.5,.68)),HOME+V((-.16,-.05,.26)),38
    if j=='partner':return BACK+V((-1.2,4.2,1.4)),BACK+V((0,0,.72)),34
    if j=='base':return (3.05,-4.05,8.9),(3.05,-4.2,0),26
    if j=='aim':return (TAPE.x+1.5,-2.2,1.15),(TAPE.x-.35,1.2,.90),33
    if j=='land':return DEEP+V((-.55,2.7,.74)),DEEP+V((-.44,.28,.08)),37
    if j=='bend':return (1.0,-4.6,1.1),(4.2,-5.42,.66),28
    if j=='forward':return (4.9,-9.6,2.7),(4.0,-2.2,-.5),28
    if j=='again':return DEEP2+V((1.6,2.9,.95)),DEEP2+V((-.22,0,.60)),32
    if j=='keep':  # The only moving camera: it pushes in behind the two of you.
        return V((3.1,8.6,2.7)).lerp(V((3.1,7.7,2.5)),ease(u)),(3.1,0,.55),29
    if j=='dont':return (4.2,2.2,3.0),(2.85,-4.2,.3),28
    if j=='choice':return (2.95,6.3,2.5),(2.5,-1.5,.15),30
    if j=='near':return (-1.3,3.9,4.6),(2.8,-3.0,.1),28
    return (.5,-1.4,1.5),(2.2,2.6,.88),32
def marks(j,t,u):
    if j=='aim':return dict(gap=[V((TAPE.x,0,.87)),V((TAPE.x,0,TAPE.z-.03))])
    if j=='end':return dict(red=[bad.at(.12)[0]],green=[good.at(.13)[0]])
    if j=='forward':return dict(go=[V((DEEP2.x+.75,DEEP2.y+.1,0)),V((DEEP2.x+.75,-2.25,0))])
    return {}
B=TB+TS;L=T2+TA
shots=[(0,'straight',.15,.42),(5,'player',.31,TB-.02),(11,'other',.15,.52),(17,'set',.18,TB-.03),(23,'punch',TB-.03,B-.06,[TB]),(27,'feet',B-.05,B+.09,[B]),
 (31,'partner',-TF+.02,-TF+.30),(35,'base',-TF+.32,-.25),(39,'aim',-.07,OG+.02,[0]),(41,'fly',OG-.02,TG-.05),(44,'land',TG-.03,TL-.005,[TG]),(45,'bend',TL-.10,TL+.17,[TL]),
 (51,'forward',TL+.42,TL+.88),(56,'again',L-.33,T2+TM-.01,[L]),(59,'keep',T2-.16,T2+.18,[T2]),(64,'dont',T2+.24,T2+TM-.01,[L]),(67,'choice',-.96,-.66),(73,'near',-.95,-.60),(76,'end',-.96,-.62)]
shoot(shots,motion,camera,marks)
