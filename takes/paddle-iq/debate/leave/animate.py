import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from paths import dots,cross,put
# One speed-up from their kitchen line. It is still climbing at your shoulder and lands more than two metres long.
YOU=V((3.45,2.62,0));MATE=V((1.5,2.7,0));you=add(YOU,you=True);mate=add(MATE,rgb=GREEN);foe=add((3.9,-2.95,0),pi,True);foe2=add((1.75,-3.0,0),pi,True,AMBER)
TV=.26;feed=aimed(foe.contact('drive'),you.contact('volley'),TV);TL=bounce(feed);LONG=feed.at(TL)[0]
TO=.80;pop=hit(you,'volley',foe2.contact('overhead'),TO,incoming=feed,arrival=TV);smash=hit(foe2,'overhead',(2.5,4.3,RADIUS),.36,incoming=pop.outgoing,arrival=TO)
IN=V((4.5,6.42,RADIUS));TI=.86;drops=aimed(foe.contact('drive'),IN,TI);SENT=.55;before=aimed((3.6,2.0,.62),foe.contact('drive'),SENT)
print('rising',feed.at(TV)[1].z,'speed',feed.at(TV)[1].length,'lands',TL,tuple(LONG),'pace',pop.pace,smash.pace,flush=True)
assert feed.at(TV)[1].z>0 and LONG.y>8 and 6.2<IN.y<6.6
CORAL=(1,.13,.09);LINE=(.72,1,.04)
rest=dots(feed,TV+.022,TL-.02,CORAL,.036,.24);mark=cross(LONG,CORAL);strip=zone(.06,6.04,2.14,2.62,LIME)
def turned(p,f,t,w,far=0):
    """Chest to the ball, paddle down behind the hip. The ball goes through the space it leaves."""
    q=f/fps*2.7;b=sin(q);c=cos(1.6*q);hips=V((-.07*w+.02*b,.03*w,.82+.05*w+.012*c));grip=READY_GRIP.lerp(V((.27,.24+.012*b,.90)),w)
    r=p._bake(f,STAND,hips,.62*w+.04*b,.16-.08*w,grip,Q(Y,.55+2.25*w),OFF_HAND.lerp(V((-.06,-.42,1.02+.02*c)),w),.34*w,'ready',t,ball.location)
    look(p,f,ball.location,turn=1.5*w);return r
def motion(j,t,f,u,q):
    m={};you.facing=Q();mate.facing=Q();mate.origin={'rising':V((1.5,4.4,0)),'shoulder':V((1.5,4.4,0)),'stare':V((2.32,2.75,0))}.get(j,MATE).copy();show(strip,j=='kitchen',f);put(rest,j in('swat','long','shoulder'),f);put(mark,j in('swat','long','shoulder','watch'),f)
    # The clock is time since you hit it, or since it passed the paddle.
    if j=='kitchen':path=before.bake(ball,t,f);flight=(before,t)
    elif j in('in','live'):path=drops.bake(ball,t,f);flight=(drops,t)
    elif j in('hard','rising','shoulder','go','turn','tuck','watch') or t<0:path=feed.bake(ball,TV+t,f);flight=(feed,TV+t)
    elif t<TO:path=pop.outgoing.bake(ball,t,f);flight=(pop.outgoing,t)
    else:path=smash.outgoing.bake(ball,t-TO,f);flight=(smash.outgoing,t-TO)
    if flight[1]<=0:flight=(None,0)
    if j in('swat','long','anyway','again'):m.update([you.stroke('volley',t,f,watch=ball.location,pace=pop.pace)])
    if j in('swat','long','anyway','hard','again'):m.update([foe.stroke('drive',TV+t,f,watch=ball.location)])
    if j=='saved':
        m.update([foe2.stroke('overhead',t-TO,f,watch=ball.location,pace=smash.pace),stand(foe,f,t,'protest',ease((u-.45)*3))])
    if j in('go','turn','tuck'):
        w={'go':ease((t+.17)/.15),'turn':ease((u-.05)*1.7),'tuck':ease(u*2.2)}[j];m.update([turned(you,f,t,w)])
    if j=='watch':
        you.facing=Q(Z,1.9);m.update([turned(you,f,t,.9)]);mate.facing=Q(Z,2.2);m.update([stand(mate,f,t,'slack',.6)]);look(mate,f,ball.location)
    if j=='shoulder':m.update([stand(you,f,t,'slack',.7)]);look(you,f,ball.location)
    if j=='in':
        for p,a in ((you,2.7),(mate,-2.9)):p.facing=Q(Z,a);m.update([stand(p,f,t,'shrug' if p is you else 'slack',ease((t-TI)/.10) if p is you else .7)])
    if j=='live':
        w=ease((u-.05)*3);eye=V((3.75,-.9,1.45));m.update([stand(you,f,t,'shrug',w)]);look(you,f,eye,nod=.12*sin(3.4*q))
    if j=='again':m.update([stand(mate,f,t,'slack',.75)]);look(mate,f,ball.location,head(you),ease((t+.10)/.10))
    if j=='stare':
        eye=V((2.7,-1.4,1.45));m.update([stand(mate,f,t,'slack',.85)]);look(mate,f,head(you))
        w=ease((u-.5)*4);m.update([stand(you,f,t,'shrug',w)]);look(you,f,head(mate),eye,ease((u-.3)*5))
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    props.mouth(foe,f,'open',ease((u-.45)*3) if j=='saved' else 0)
    return m,path,*flight
def camera(j,t,u):
    if j=='swat':return (6.6,-.6,2.2),(3.90,4.1,.95),22.5
    if j=='long':return (LONG.x+1.5,12.6,1.75),(LONG.x-.12,8.2,.36),34
    if j=='anyway':return (3.15,-.6,1.5),(3.62,2.4,1.08),36
    if j=='saved':return (2.75,2.2,1.8),(2.72,-3.0,1.35),29
    if j=='kitchen':return (5.7,-1.2,2.0),(2.9,2.6,.6),32
    if j=='hard':return (5.0,4.7,1.7),(3.97,-1.2,.92),43
    if j=='rising':return (7.7,1.3,.95),(3.6,1.62,1.0),27
    if j=='shoulder':return (6.1,1.0,1.5),(3.7,2.55,1.08),36
    if j=='go':return (4.75,6.0,1.65),(3.72,1.9,1.02),32
    if j=='turn':return (4.6,.2,3.9),(3.6,2.55,.8),40
    if j=='tuck':return (2.25,-.35,1.3),(3.55,2.65,.98),40
    if j=='watch':return (LONG.x+1.2,12.4,1.6),(LONG.x-.45,8.2,.29),36
    if j=='in':return (IN.x+1.1,9.9,1.5),(IN.x-.5,5.8,.33),36
    if j=='live':return YOU+V((.3,-3.4,1.2)),YOU+V((.07,0,.98)),40
    if j=='again':return (2.35,-1.6,1.5),(2.68,2.6,1.05),27.5
    e=ease(u);return V((2.9,-1.15,1.5)).lerp(V((2.9,-.85,1.45)),e),V((3.05,2.65,1.03)),29  # The only moving camera.
def marks(j,t,u):
    r={}
    if j in('swat','long','shoulder','watch'):r['long']=[LONG]
    if j=='in':r['in']=[IN]
    if j=='shoulder':r['shoulder']=[YOU+V((.30,-.04,1.30)),YOU+V((-.6,-.04,1.30))]
    if j=='rising':r['up']=[feed.at(.135)[0]+Z*.22,feed.at(TV-.01)[0]+Z*.22]
    return r
shots=[(0,'swat',-.03,.05,[0]),(3,'long',.05,.22),(6,'anyway',-.13,.10,[0]),(10,'saved',TO-.40,TO+.13,[TO]),(16,'kitchen',.06,SENT-.12),(21,'hard',-TV-.12,-.06,[-TV]),
 (25,'rising',-.14,-.02),(29,'shoulder',-.07,.03),(32,'go',-.14,.10),(36,'turn',-.16,-.03),(39,'tuck',-.06,.05),(46,'watch',TL-TV-.22,TL-TV+.12,[TL-TV]),
 (50,'in',TI-.20,TI+.14,[TI]),(54,'live',TI+.3,TI+.6),(56,'again',-.22,.08,[0]),(61,'stare',.2,.6)]
shoot(shots,motion,camera,marks)
