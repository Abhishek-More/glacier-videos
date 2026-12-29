import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from paths import dots,put
import pickleball
# Your ankle swing is a drive met far lower and with an open face. Nobody else drives in this take.
pickleball._STROKES['drive']=((.36,-.46,.35),2.45,.62,.17,1.10,.06,.36)
from pickleball import _swing
DIG=V((3.0,3.02,0));LINE_UP=V((3.0,2.64,0));FOE=V((3.55,-2.72,0));FOE2=V((1.35,-2.85,0));H=.87;AWAY=V((.3,2.95,0))
you=add(DIG,you=True);mate=add(AWAY,rgb=GREEN);foe=add(FOE,pi,True);foe2=add(FOE2,pi,True,AMBER)
# Rally one: a low dink, your swing, their smash. The clock is time since your swing.
TF=.74;feed=aimed(foe.contact('dink'),you.contact('drive'),TF);TU=.86;swat=hit(you,'drive',foe.contact('overhead'),TU,incoming=feed,arrival=TF);up=swat.outgoing
TB=.34;ouch=hit(foe,'overhead',DIG+V((0,-.12,1.46)),TB,incoming=up,arrival=TU);back=ouch.outgoing
# Rally two: a soft dink from below the line. The clock is time since the dink.
you.origin=LINE_UP.copy();TN=.80;low=aimed(foe.contact('dink'),you.contact('dink'),TN);TD=.92;soft=hit(you,'dink',(2.5,-1.25,RADIUS),TD,incoming=low,arrival=TN)
# Rally three: amber pops one up. The clock is time since your smash.
TP=1.0;pop=aimed(foe2.contact('dink'),you.contact('overhead'),TP);TS=.32;FEET=V((2.02,-2.48,RADIUS));slam=hit(you,'overhead',FEET,TS,incoming=pop,arrival=TP);down=slam.outgoing
def over(p):
    k=next(k for k in range(1,900) if p.at((k-1)/480)[0].y*p.at(k/480)[0].y<=0);return k/480
OU=over(up);print('info pace',swat.pace,ouch.pace,soft.pace,slam.pace,'contact',tuple(up.at(0)[0]),'net',up.at(OU)[0].z,back.at(over(back))[0].z,soft.outgoing.at(over(soft.outgoing))[0].z,down.at(over(down))[0].z,'pop peak',max(pop.at(k/50)[0].z for k in range(50)),flush=True)
SUN=(1,.72,.12);GO=(.55,1,.04);BAD=(1,.13,.09)
climbing_=dots(up,.05,TU-.05,SUN,.035,.24);slope=dots(down,.04,TS-.01,GO,.032,.24)
def dig(f,t):
    """The ankle swing: folded right down, then the paddle flies up past the shoulder."""
    on=ease((t+.60)/.43)*(1-ease((t-.30)/.5));go=ease((t+.2)/.4);q=f/fps*2.7;b=sin(q);grip,rot=_swing('drive',t,swat.pace);grip.z+=.75*ease(t/.22)*on+.22*ease(-t/.2)*on
    hips=V((.03*b*(1-on),.16*on,.80-.36*on+.16*go*on));free=OFF_HAND.lerp(V((-.62,.10,.95+.25*go)),on)
    return you._bake(f,[V((.34,-.10,0)),V((-.34,.18,0))],hips,on*(.75-1.10*go),.16+on*(.88-.36*go),grip,rot,free,on*(.25-.55*go),'drive',t,ball.location)
def flinch(f,t,w):
    q=f/fps*2.7;b=sin(q);hips=V((-.10*w+.02*b,.20*w,.80-.10*w));grip=READY_GRIP.lerp(V((.46,-.22,.98+.02*b)),w);free=OFF_HAND.lerp(V((-.20,-.44,1.28)),w)
    return you._bake(f,[V((.34,-.10,0)),V((-.34,.18,0))],hips,-.25*w,.16-.34*w,grip,Q(Y,.55+1.1*w),free,-.1*w,'ready',t,ball.location)
ONE={'swing','ankles','up','over','smash','back','face'};TWO={'rule','lower','nice','dink'};LEVEL={'rule','lower','dink','higher','down'}
def motion(j,t,f,u,q):
    m={};you.origin=(DIG if j in ONE else LINE_UP).copy();put(climbing_,j in('up','over'),f);put(slope,j=='down',f);mate.origin=V((1.72,2.9,0)) if j=='last' else V((.3,6.2,0)) if j in LEVEL|{'up'} else AWAY.copy();mate.facing=Q()
    if j in ONE:
        if t<0:path=feed.bake(ball,TF+t,f);flight=(feed,TF+t)
        elif t<TU:path=up.bake(ball,t,f);flight=(up,t)
        else:path=back.bake(ball,t-TU,f);flight=(back,t-TU)
        m.update([flinch(f,t,ease(u*2.2+.2)) if j=='face' else dig(f,t)])
        if t>TU-.60:m.update([foe.stroke('overhead',t-TU,f,watch=ball.location,pace=ouch.pace)])
        elif t>0:m.update([stand(foe,f,t,'protest',1)])
    elif j in TWO:
        path=low.bake(ball,TN+t,f) if t<0 else soft.outgoing.bake(ball,t,f);flight=(low,TN+t) if t<0 else (soft.outgoing,t)
        m.update([you.stroke('dink',t,f,watch=ball.location,pace=soft.pace)])
        if j=='nice':look(you,f,ball.location,nod=.16*sin(pi*u)**2)
        if j in('rule','lower'):m.update([foe.stroke('dink',TN+t,f,watch=ball.location)])
    else:
        path=pop.bake(ball,TP+t,f) if t<0 else down.bake(ball,t,f);flight=(pop,TP+t) if t<0 else (down,t)
        if j in('many','last'):
            eye=V(camera(j,t,u)[0]);w=ease((u-.1)*3);m.update([stand(you,f,t,'slack' if j=='many' else 'shrug',.85*w if j=='many' else w)]);look(you,f,FOE+Z,eye,ease(u*4) if j=='many' else 1)
            if j=='last':m.update([stand(mate,f,t,'slack',.85)]);look(mate,f,head(you),eye,ease((u-.6)*4))
        else:
            m.update([you.stroke('overhead',t,f,watch=ball.location,pace=slam.pace)])
            if t<-.3:m.update([foe2.stroke('dink',TP+t,f,watch=ball.location)])
            if j=='feet':m.update([foe2.move((.36,0),t-TS+.30,f,watch=ball.location)])
    if flight[1]<=0:flight=(None,0)
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    props.mouth(you,f,'open',{'swing':.7,'face':1,'beat':.8}.get(j,0));props.mouth(foe2,f,'open',ease(u*2) if j=='feet' else 0)
    if j!='many' and j!='last':
        for n in('Toe edge.L','Toe edge.R'):assert you.objects[n].matrix_world.translation.y>2.14,(j,n)
    return m,path,*flight
def camera(j,t,u):
    if j=='swing':return DIG+V((2.0,-2.3,.80)),DIG+V((.12,-.2,.44)),33
    if j=='ankles':return DIG+V((1.7,-1.75,.40)),DIG+V((.26,-.34,.20)),50
    if j=='up':return (8.6,1.6,1.1),(3.2,1.32,1.05),26
    if j=='over':return (5.2,2.6,1.25),(3.35,-1.6,1.45),30
    if j=='smash':return FOE+V((-1.5,3.0,1.2)),FOE+V((-.15,.1,1.25)),32
    if j=='back':return DIG+V((.02,-.42,1.60)),(3.4,-2.6,1.25),34
    if j=='face':return DIG+V((.75,-2.6,1.45)),DIG+V((.12,0,1.10)),36
    if j=='rule':return (8.4,1.5,H),(3.0,1.5,H),30
    if j=='lower':return (6.0,1.3,H),(3.2,1.95,H),29
    if j=='nice':return LINE_UP+V((-.45,-2.45,1.2)),LINE_UP+V((.22,0,.97)),34
    if j=='dink':return (7.6,1.5,H),(3.0,1.5,H),27
    if j=='wait':return (1.75,5.5,1.75),(2.72,-1.0,1.15),28
    if j=='higher':return (7.4,1.2,H),(2.9,1.2,H),22
    if j=='then':return LINE_UP+V((.1,-2.5,1.0)),LINE_UP+V((.10,-.1,1.27)),25
    if j=='down':return (5.2,4.9,H),(2.33,.8,H),30
    if j=='that':return LINE_UP+V((1.5,1.0,1.55)),LINE_UP+V((-.06,-.5,1.62)),29
    if j=='beat':  # The only moving camera: it punches in on the hit.
        e=ease((t+.05)/.10);return (LINE_UP+V((1.2,-3.0,1.0))).lerp(LINE_UP+V((1.05,-2.3,1.0)),e),LINE_UP+V((.12,-.1,1.18)),32
    if j=='feet':return (3.1,-.15,1.35),(1.72,-2.65,.52),27
    if j=='many':return LINE_UP+V((.3,-3.0,1.25)),LINE_UP+V((.04,0,.92)),36
    return LINE_UP+V((-.4,-3.6,1.3)),LINE_UP+V((-.35,0,.95)),26
def marks(j,t,u):
    r={}
    if j in LEVEL:at=V(camera(j,t,u)[1]);r['level']=[V((at.x,at.y,H))]
    return r
shots=[(0,'swing',-.045,.085,[0]),(6,'ankles',-.056,-.008),(12,'up',.03,.36),(18,'over',.38,TU-.14),(23,'smash',TU-.10,TU+.06,[TU]),(26,'back',TU+.05,TU+.262),(28,'face',TU+.21,TU+.287),
 (31,'rule',-.62,-.36),(34,'lower',-.062,-.008),(41,'nice',-.27,-.14),(43,'dink',-.05,.50,[0]),(46,'wait',-TP+.02,-.72),(49,'higher',-.70,-.30),(54,'then',-.18,-.03),(57,'down',-.05,.20,[0]),
 (61,'that',-.12,-.012),(65,'beat',-.07,.08,[0]),(67,'feet',TS-.10,TS+.14,[TS]),(70,'many',TS+.2,TS+.5),(75,'last',TS+.5,TS+.8)]
shoot(shots,motion,camera,marks)
