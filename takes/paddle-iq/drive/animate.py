import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from paths import dots,put
# You served from the right side, so the return comes from the far diagonal and coral is running in behind it.
you=add((2.2,5,0),you=True);mate=add((4.7,7.0,0),rgb=GREEN);foe=add((4.5,-7.2,0),pi,True);foe2=add((1.5,-2.6,0),pi,True,AMBER)
def meet(p,path,kind):
    """Where p stands so the ball climbs onto the paddle after its bounce."""
    t=climb(path,p.contact(kind).z);gap=path.at(t)[0]-p.contact(kind);p.origin=p.origin+V((gap.x,gap.y,0));return t,p.origin.copy()
serve=aimed((1.95,6.7,.72),(4.15,-5.3,RADIUS),1.5);RS,BASE=meet(foe,serve,'drive')
SHORT=V((2.5,2.95,RADIUS));back=aimed(foe.contact('drive'),SHORT,1.62);TS=bounce(back);RT,SPOT=meet(you,back,'drive')
V0=1.15/.44;TD=.46;HIPS=V((4.35,-3.75,0));K=1.0;RUN=HIPS-Y*(V0*(TD+K)+1.15*.32);third=hit(you,'drive',HIPS+V((-.05,.30,.80)),TD,incoming=back,arrival=RT)
DEEP=V((2.35,5.9,RADIUS));low=aimed(foe.contact('drive'),DEEP,1.34);TB=bounce(low);RD,FAR=meet(you,low,'drop')
SOFT=V((3.3,-1.25,RADIUS));TK=1.12;drop=hit(you,'drop',SOFT,TK,incoming=low,arrival=RD)
OVER=next(k/480 for k in range(1,400) if third.outgoing.at(k/480)[0].y<0);TAPE=third.outgoing.at(OVER)[0]
HOLD=V((2.6,6.55,0));you.origin=HOLD;fast=aimed(you.contact('drive'),(4.3,-3.6,.80),.60);soft=aimed(you.contact('drop'),(2.1,-1.3,RADIUS),1.05);you.origin=SPOT.copy();lift=aimed(you.contact('drop'),(2.2,-1.3,RADIUS),1.12)
print('info base',tuple(BASE),'short',TS,RT,tuple(SPOT),'pace',third.pace,third.outgoing.launch[1],'tape',OVER,TAPE.z,'deep',TB,RD,tuple(FAR),drop.pace,flush=True)
assert SHORT.y<3.5 and .90<TAPE.z<1.25 and FAR.y>6
GO=(.55,1,.04);SUN=(1,.72,.12);KNEE=.50
rise=dots(back,TS+.02,RT-.02,GO,.028,.13);arc=dots(lift,.06,1.10,SUN,.032,.2);f1=dots(fast,.05,.58,GO,.034,.24);f2=dots(soft,.05,1.03,SUN,.03,.32)
near=zone(.06,6.04,2.16,4.3,(.55,.24,.03));kitchen=zone(.06,6.04,-2.1,-.06,(.13,.09,.55))  # Not lime: the ball has to show on them.
END={'smart','told'};SECOND={'deep','fine','drop'}
def coral(t,f):
    """Hits the return at -RT, finishes the swing, then runs in."""
    if t<.75-RT:foe.origin=BASE.copy();return foe.stroke('drive',t+RT,f,watch=ball.location)
    foe.origin=RUN.copy();return run(foe,t+K,f)
def motion(j,t,f,u,q):
    m={};foe.facing=Q(Z,pi);foe.origin=BASE.copy();foe2.origin=V((1.5,-2.6,0));mate.origin=V((1.3,8.4,0)) if j=='hammer' else V((4.7,7,0));show(near,j=='short',f);show(kitchen,j=='drop',f);put(rise,j=='knees',f);put(arc,j=='skim',f);put(f1,j in END,f);put(f2,j in END,f)
    # The clock is time since your third shot.
    if j in END:
        you.origin=HOLD.copy();k=f/fps;hips=V((.03*sin(1.9*k),0,.88+.01*sin(3.1*k)));shrug=ease((u-.55)*4) if j=='told' else 0
        m.update([you._bake(f,STAND,hips,.05*sin(1.9*k),.04,hips+V((.33+.12*shrug,-.10-.10*shrug,-.02+.26*shrug+.01*sin(2.3*k))),Q(Y,2.35-1.2*shrug+.07*sin(2.3*k)),hips+V((-.20-.10*shrug,-.42,.24+.012*sin(2.9*k))),-.05*sin(1.9*k),'ready',t,None)])
        at=world(you,you.objects['Grip.R'].location)+Z*.093;key(ball,f,at,Q());path=[ball.name,None,you.objects['Grip.R'].name];flight=(None,0)
        eye=V(camera(j,t,u)[0]);look(you,f,(4.3,-3.6,.8) if j=='smart' else at,(2.1,-1.3,.1) if j=='smart' else eye,ease((u-.45)*4) if j=='smart' else ease((u-.08)*5))
        foe.origin=V((4.3,-3.9,0));mate.origin=V((5.5,6.6,0))
    elif j in SECOND:
        you.origin=FAR.copy();path=low.bake(ball,RD+t,f) if t<0 else drop.outgoing.bake(ball,t,f);flight=(low,RD+t) if t<0 else (drop.outgoing,t)
        if t<-.76:
            step=V((0,.45,0));you.origin=FAR-step;m.update([shuffle(you,t+RD-.02,f,step,1,.30)])
        else:m.update([you.stroke('drop',t,f,watch=ball.location,pace=drop.pace)])
        foe.origin=BASE.copy()
        if j!='drop':m.update([foe.stroke('drive',t+RD,f,watch=ball.location)])
    else:
        path=serve.bake(ball,RS+RT+t,f) if t<-RT else back.bake(ball,RT+t,f) if t<0 else third.outgoing.bake(ball,t,f);flight=(serve,RS+RT+t) if t<-RT else (back,RT+t) if t<0 else (third.outgoing,t)
        if t<-.62:
            step=V((0,-.62,0));you.origin=SPOT-step;m.update([shuffle(you,t+.62+.95,f,step,2,.72)])
        else:you.origin=SPOT.copy();m.update([you.stroke('drive',t,f,watch=ball.location,pace=third.pace)])
        m.update([coral(t,f)])
        if t>.2:look(foe,f,ball.location)
    if flight[1]<=0:flight=(None,0)
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    props.mouth(foe,f,'open',ease((u-.2)*3) if j=='runner' else 0)
    return m,path,*flight
def camera(j,t,u):
    if j=='hammer':return SPOT+V((-1.7,-3.1,1.1)),SPOT+V((.46,-.5,.93)),27
    if j=='skim':return (7.6,.5,1.6),(3.0,.45,1.05),25
    if j=='sometimes':return SPOT+V((.5,-3.3,1.2)),SPOT+V((.05,0,.95)),42
    if j=='smash':  # The only moving camera: it punches in on the hit.
        e=ease((t+.10)/.13);return SPOT+V((1.6,-3.6,.95)).lerp(V((1.45,-2.75,.95)),e),SPOT+V((.28,-.25,.92)),38
    if j=='back':return (3.3,2.6,2.0),(4.4,-6.4,.68),54
    if j=='short':return (3.4,8.3,2.6),(2.12,2.0,.2),37
    if j=='knees':return (6.6,3.1,.95),(2.6,3.62,.72),36
    if j=='now':return SPOT+V((4.0,-1.1,1.05)),SPOT+V((.1,-.55,.92)),38
    if j=='low':return (TAPE.x+1.5,-2.0,1.15),(TAPE.x-.35,1.2,.95),34
    if j=='player':return SPOT+V((.5,-.95,1.75)),(3.95,-3.6,.72),42
    if j=='runner':return HIPS+V((2.2,2.7,1.15)),HIPS+V((-.1,.0,.86)),36
    if j=='deep':return (DEEP.x+1.9,9.6,1.35),(DEEP.x-.05,5.2,.45),36
    if j=='fine':return FAR+V((1.7,-2.9,.95)),FAR+V((.15,-.2,.82)),40
    if j=='drop':return (5.6,-4.6,2.4),(3.15,-.2,.35),34
    if j=='smart':return HOLD+V((-.9,3.6,3.2)),(3.0,1.0,.2),30
    return (2.0,.9,1.75),(2.95,6.5,1.12),39
def marks(j,t,u):
    if j=='skim':return dict(drop=[lift.at(.62)[0]])
    if j=='knees':return dict(knee=[V((SHORT.x,2.75,KNEE)),V((SHORT.x,SPOT.y-.12,KNEE))],under=[V((SHORT.x,ball.location.y,KNEE))])
    if j=='low':return dict(gap=[V((TAPE.x,0,.87)),V((TAPE.x,0,TAPE.z))])
    if j=='smart':return dict(fast=[fast.at(.2)[0]],soft=[soft.at(.5)[0]])
    return {}
B=TS-RT  # The bounce, on this clock.
shots=[(0,'hammer',.02,.075),(3,'skim',.09,.30),(9,'sometimes',-.46,-.17),(13,'smash',-.16,.12,[0]),(19,'back',-RT-.18,-RT+.40,[-RT]),(23,'short',B-.30,B+.12,[B]),(27,'knees',B-.03,-.035,[B]),
 (33,'now',-.07,.07,[0]),(35,'low',.10,OVER+.015),(41,'player',.09,.28),(45,'runner',.22,TD-.045),(49,'deep',TB-RD-.42,TB-RD+.14,[TB-RD]),(56,'fine',-.13,.06,[0]),(57,'drop',.45,TK+.06,[TK]),(59,'smart',0,1),(66,'told',1,2)]
shoot(shots,motion,camera,marks)
