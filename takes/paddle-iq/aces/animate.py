import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
HOME=V((1.5,7.15,0))
you=add(HOME,you=True);mate=add((4.6,7.0,0),rgb=GREEN);foe=add((4.6,-7.1,0),pi,True);foe2=add((1.7,-2.55,0),pi,True,AMBER)
# The big serve lands about a foot and a half long. The good one has more arc and lands well inside.
SPIN=(40,0,0);big=hit(you,'serve',(4.35,-7.2,RADIUS),.90,SPIN);TB=bounce(big.outgoing);LB=big.outgoing.at(TB)[0]
IN=V((4.55,-5.62,RADIUS));good=hit(you,'serve',IN,1.55);sent=good.outgoing;TG=bounce(sent)
print('big',TB,tuple(LB),'good',TG,tuple(sent.at(TG)[0]),good.pace,big.pace,flush=True)
assert LB.y<-6.95 and 3.048<IN.x<6.096
R=climb(sent,foe.contact('drive').z);gap=sent.at(R)[0]-foe.contact('drive');foe.origin+=V((gap.x,gap.y,0));BACK=foe.origin.copy();RETREAT=V((0,.8,0));READY=BACK-foe.facing@RETREAT
SHORT=V((2.3,3.0,RADIUS));back=hit(foe,'drive',SHORT,1.5,incoming=sent,arrival=R);TS=bounce(back.outgoing)
RT=climb(back.outgoing,you.contact('drop').z);gap=back.outgoing.at(RT)[0]-you.contact('drop');STEP=HOME+V((gap.x,gap.y,0));you.origin=STEP
third=hit(you,'drop',(3.3,-1.3,RADIUS),.95,incoming=back.outgoing,arrival=RT)
print('receiver',tuple(READY),tuple(BACK),R,'short',TS,'third',tuple(STEP),RT,third.pace,back.pace,flush=True)
deep=zone(3.08,6.05,-6.65,-4.75,LIME);ASIDE=V((LB.x+1.15,-7.2,0))
BIG={'long','cost','miss','lose','else'}
def motion(j,t,f,u,q):
    m={};you.origin=HOME.copy();foe.origin=(ASIDE if j in BIG or j=='aces' or j=='really' else READY).copy();show(deep,j in('deep','spare'),f)
    if j in BIG:
        path=big.outgoing.bake(ball,t,f) if t>.9 else None
        if j in('long','miss','else'):path=big.outgoing.bake(ball,t,f)
        else:r=big.sample(ball,min(t,.9),f);path=r['ball']
        if j=='lose':m.update([you.stroke('serve',.17+.10*u,f,watch=LB,pace=big.pace)])
        elif t<.75:m.update([you.stroke('serve',t,f,watch=ball.location,pace=big.pace)])
        else:m.update([stand(you,f,t,'slack',.8)])
        flight,clock=big.outgoing,t
        for p in (mate,foe,foe2):
            m.update([stand(p,f,t,'slack',.9 if j=='else' else 1 if p is foe else .5)])
        if j=='else':
            cue=ease((q-.45)/.4)
            look(foe,f,ball.location,HOME+Z*1.3,cue);look(foe2,f,ball.location,HOME+Z*1.3,cue)
        return m,path,flight if t>0 else None,clock
    if j in('pace','deep','spare'):
        if t<=.62:r=good.sample(ball,t,f);path=r['ball'];m.update(r['players'])
        else:path=sent.bake(ball,t,f);m.update([stand(you,f,t)])
        flight=(sent,t) if t>0 else (None,0)
        if j!='pace':m.update([shuffle(foe,t-.25,f,RETREAT,3,.85)])
    elif j=='back':
        path=(sent.bake(ball,t,f) if t<R else back.outgoing.bake(ball,t-R,f));flight=(sent,t) if t<R else (back.outgoing,t-R)
        if t<R-.57:m.update([shuffle(foe,t-.12,f,RETREAT,3,.70)])
        else:foe.origin=BACK.copy();m.update([foe.stroke('drive',t-R,f,watch=ball.location,pace=back.pace)])
    elif j in('set','third'):
        # The clock is the return's own flight.
        path=back.outgoing.bake(ball,t,f) if t<RT else third.outgoing.bake(ball,t-RT,f);flight=(back.outgoing,t) if t<RT else (third.outgoing,t-RT)
        walk=V((0,-.62,0));foe.origin=BACK.copy()
        if t<RT-.62:you.origin=STEP-walk;m.update([shuffle(you,t-.12,f,walk,2,RT-.62-.2)])
        else:you.origin=STEP.copy();m.update([you.stroke('drop',t-RT,f,watch=ball.location,pace=third.pace)])
    else:
        # Ball in hand, then the honest look.
        w=.55+.45*ease(q/.5) if j=='aces' else 1;k=f/fps;hips=V((.03*sin(1.9*k),0,.88+.01*sin(3.1*k)))
        m.update([you._bake(f,STAND,hips,.05*sin(1.9*k),.04,hips+V((.33,-.10,-.02+.01*sin(2.3*k))),Q(Y,2.35+.07*sin(2.3*k)),hips+V((-.20,-.42,.16+.10*w+.012*sin(2.9*k))),-.05*sin(1.9*k),'ready',t,None)])
        at=world(you,you.objects['Grip.R'].location)+Z*.093;key(ball,f,at,Q());path=[ball.name,None,you.objects['Grip.R'].name];flight=(None,0)
        eye=HOME+V((-.5,-3.2,1.35));look(you,f,at,eye,ease((q-.35)/.35) if j=='aces' else 1,nod=0 if j=='aces' else .16*ease((q-.35)/.3)*(1-ease((q-.95)/.3)))
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    return m,path,*flight
def camera(j,t,u):
    if j=='long':return (LB.x-1.2,-11.0,1.6),(LB.x+.62,-7.0,.74),36
    if j=='cost':return HOME+V((1.75,-3.5,1.1)),HOME+V((.05,-.1,.92)),42
    if j=='miss':return (HOME.x-.5,11.8,3.2),(2.9,-2.2,-.35),42
    if j=='lose':return HOME+V((-.95,-3.3,.95)),HOME+V((.03,-.1,.95)),42
    if j=='else':  # The only moving camera: closing in on two people who did nothing.
        e=ease(u);return V((3.6,6.4,2.3)).lerp(V((3.45,5.1,2.0)),e),V((3.42,-4.6,.45)),35
    if j=='pace':return HOME+V((2.6,-2.6,1.15)),HOME+V((0,-.1,.90)),42
    if j=='deep':return (3.5,4.2,4.9),(4.15,-5.0,.1),42
    if j=='spare':return (2.1,-10.6,3.1),(4.75,-6.0,.35),36
    if j=='back':return BACK+V((-1.2,5.0,1.45)),BACK+V((-.05,.55,.86)),44
    if j=='set':return (STEP.x+.9,10.6,2.7),(1.95,0,.5),48
    if j=='third':return STEP+V((1.5,-3.5,1.15)),STEP+V((.1,-.15,.86)),42
    if j=='aces':return HOME+V((-.5,-3.7,1.05)),HOME+V((0,0,.93)),42
    return HOME+V((.35,-2.3,1.35)),HOME+V((0,0,1.2)),42
def marks(j,t,u):
    if j=='spare':return dict(gap=[IN+V((0,-.06,0)),V((IN.x,-6.66,0))])
    if j in('long',):return dict(gap=[V((LB.x,-6.70,0)),V((LB.x,LB.y,0))])
    return {}
shots=[(0,'long',TB-.10,TB+.13,[TB]),(7,'cost',-.30,.34,[0]),(14,'miss',.10,TB+.10,[TB]),(17,'lose',.35,.6),(21,'else',TB+.10,TB+.42),
 (28,'pace',-.62,.30,[0]),(32,'deep',.05,TG+.03,[TG]),(34,'spare',TG-.16,TG+.22,[TG]),(40,'back',.12,R+.22,[R]),(45,'set',.05,TS+.06,[TS]),(50,'third',RT-.42,RT+.30,[RT]),
 (52,'aces',0,1),(57,'really',1,2)]
shoot(shots,motion,camera,marks)
