import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from paths import dots,put
# One serve and four returns of it: long is the one that drops behind you, feet lands at your shoes, back is the one you wait for, tiny is the short one.
P,S=.42,1.25;HOME=V((1.5,7.3,0));MATE=V((4.6,7.3,0));UP=V((1.7,-2.55,0))
you=add(HOME,you=True);mate=add(MATE,rgb=GREEN);foe=add((4.6,-7.1,0),pi,True);foe2=add(UP,pi,True,AMBER)
# The library toss drops through the hand. This one leaves it going slightly up.
you.toss=you.flight('serve',(1.9,-.6,-1.45));you.release=you.toss.at(-.21)[0]-you.origin-Z*.093
IN=V((4.5,-5.3,RADIUS));good=hit(you,'serve',IN,1.55);sent=good.outgoing;TG=bounce(sent)
R=climb(sent,foe.contact('drive').z);gap=sent.at(R)[0]-foe.contact('drive');foe.origin+=V((gap.x,gap.y,0));BASE=foe.origin.copy()
def fall(path,z):
    """After the first bounce, when the ball comes back down to height z."""
    k=round(bounce(path)*2400)+1
    while path.at(k/2400)[1].z>0:k+=1
    while path.at(k/2400)[0].z>z:k+=1
    return k/2400
def answer(land,T,home):
    """A return, and where you stand to meet it as it drops after its bounce."""
    path=aimed(foe.contact('drive'),land,T);you.origin=home.copy();t=fall(path,you.contact('drop').z);gap=path.at(t)[0]-you.contact('drop')
    return path,bounce(path),t,home+V((gap.x,gap.y,0))
LAND=V((2.4,4.15,RADIUS));back,TB,RT,SPOT=answer(LAND,1.52,HOME)
you.origin=SPOT.copy();TD=1.16;third=hit(you,'drop',(3.1,-1.2,RADIUS),TD,incoming=back,arrival=RT);soft=third.outgoing
SHORT=V((2.3,2.62,RADIUS));tiny,TS,RS,NEAR=answer(SHORT,1.60,HOME);you.origin=NEAR.copy();late=hit(you,'drop',(3.1,-1.2,RADIUS),1.05,incoming=tiny,arrival=RS)
LONG=V((2.05,6.2,RADIUS));long=aimed(foe.contact('drive'),LONG,1.72);TL=bounce(long);AHEAD=V((1.45,4.35,0))
STUCK=V((1.75,5.45,0));SHOE=STUCK+V((-.42,-.20,RADIUS));feet=aimed(foe.contact('drive'),SHOE,1.72);TF=bounce(feet)
you.origin=HOME.copy()
def net(p):return next(p.at(k/480)[0].z for k in range(1,900) if p.at(k/480)[0].y*p.launch[0][1]<0)
OVER=next(soft.at(k/480)[0] for k in range(900) if soft.at(k/480)[0].y<0)
print('info serve',TG,R,tuple(BASE),good.pace,'back',TB,RT,tuple(SPOT),third.pace,'short',TS,RS,tuple(NEAR),late.pace,'net',[round(net(p),2) for p in (sent,back,soft,tiny,long,feet)],'apex',max(soft.at(k/50)[0].z for k in range(58)),max(back.at(k/50)[0].z for k in range(80)),flush=True)
assert 5.9<LONG.y<6.6 and sent.at(TG)[0].x>3.1 and SPOT.y<HOME.y-.3
SUN=(1,.72,.12);GO=(.03,.36,.13);WARN=(.62,.24,.03)
inside=zone(.06,6.04,2.16,6.64,WARN);behind=zone(.06,6.04,6.72,8.3,GO)
def mark(at,r=.17):
    o=zone(-r,r,-r,r,(1,.62,.05));o.location=(at.x,at.y,-.4);o.rotation_euler.z=pi/4;return o
spots=dict(back=mark(LAND),long=mark(LONG),feet=mark(SHOE,.13),tiny=mark(SHORT),serve=mark(IN,.24))
arc=dots(soft,.06,TD-.01,SUN,.018,.16)
def dash(p,at,c,t,f,eyes=None):
    """run() with a longer stride: hips are at `at` when t is 0, c seconds into the stride."""
    p.origin=V((at.x,at.y+S*(c/P+.32),0));phase=(t+c)/P
    def foot(i):
        a=phase+.5*i;k=floor(a);w=(a-k)/.62;u=ease(w) if w<1 else 1
        return V(((.13,-.13)[i],-S*(k+u-.5*i),.19*sin(pi*min(1,w))))
    a=2*pi*phase;hips=V((.02*sin(a),-S*(phase+.32),.765+.022*cos(2*a)));pump=.26*sin(a)
    return p._bake(f,[foot(0),foot(1)],hips,-.18*sin(a),.36,hips+V((.30,-.24+pump,.20)),Q(Y,1.1)@Q(X,-.3),hips+V((-.30,-.24-pump,.20)),.2*sin(a),'run',t,eyes if eyes is not None else ball.location)
def step_in(t,f,D,pace):
    """The drop stroke with two steps into it from D behind. The paddle-side shoe goes first, then the other one lands in front."""
    k=f/fps*2.7;b=sin(k);c=cos(1.6*k);idle=1-ease((t+.64)/.43)*(1-ease((t-.21)/.46));real=you._bake
    go=D*(1-ease((t+.60)/.54));raw=[max(0,min(1,(t+a)/w)) for a,w in ((.62,.26),(.36,.28))];end=(V((.02,.13,0)),V((.02,-.24,0)))
    def shifted(frame,shoes,hips,twist,lean,grip,rot,free,shoulder,kind,at,watch):
        shoes=[s_+D*(1-ease(r))+e*ease(r)+Z*(.07*sin(pi*r)) for s_,r,e in zip(shoes,raw,end)]
        return real(frame,shoes,hips+go+V((.034*b,.01*cos(.7*k),.014*c-.02))*idle,twist+.06*b*idle,lean,grip+go+V((.034*b,.016*cos(k),-.02+.03*sin(1.6*k+.5)))*idle,Q(Y,.09*b*idle)@rot,free+go+V((.03*b,-.014*sin(k+.8),-.02+.026*sin(1.6*k-.4)))*idle,shoulder+.05*b*idle,kind,at,watch)
    you._bake=shifted
    try:return you.stroke('drop',t,f,watch=ball.location,pace=pace)
    finally:del you._bake
def caught(f,t,w):
    """Braked and folded over a ball by the free-side shoe, with the paddle still on the other side."""
    you.origin=STUCK.copy();k=f/fps*2.7;b=sin(k);c=cos(1.6*k)
    hips=V((.05+.02*b,.10+.10*w,.76-.10*w+.012*c));grip=(hips+V((.32,-.32,.10))).lerp(V((.10+.02*b,-.62,.46+.02*c)),w);free=(hips+V((-.34,-.10,.24))).lerp(V((-.62,.10,1.02+.03*c)),w)
    return you._bake(f,[V((.32,-.12,0)),V((-.20,.16,0))],hips,-.20*w+.04*b,.32+.30*w,grip,Q(Y,1.2+1.3*w)@Q(X,-.2),free,-.16*w+.04*b,'ready',t,ball.location)
def coral(t,f):
    """Returns the serve at 0, finishes the swing, moves in and stops at her kitchen line."""
    foe.origin=BASE.copy()
    if t<-.62:return stand(foe,f,t)
    if t<.7:return foe.stroke('drive',t,f,watch=ball.location)
    return shuffle(foe,t-.7,f,(BASE.x-4.4,BASE.y+2.75,0),6,1.6)
HOOK={'ahead','served','landing','gone'};JAM={'over','inside','deep','feet','jam'};TINY={'short','in','reach'}
def motion(j,t,f,u,q):
    # The clock is time since coral's return. Your serve is at -R.
    m={};foe2.origin=V((.95,-2.55,0)) if j in('soft','air') else UP.copy();mate.origin=MATE.copy();you.origin=HOME.copy()
    path,land,name=(long,TL,'long') if j in HOOK else (feet,TF,'feet') if j in JAM else (tiny,TS,'tiny') if j in TINY else (back,TB,'back')
    meet,stroke=(RS,late) if j in TINY else (RT,third)
    for k,o in spots.items():show(o,k==name and (t>=land or j=='ahead') and j not in('soft','low','up','air','hit','reach') or k=='serve' and j=='two' and t>=TG-R,f)
    show(inside,j=='inside',f);show(behind,j in('stay','partner','both'),f);put(arc,j in('soft','low'),f)
    if t<-R:r=good.sample(ball,t+R,f);bp=r['ball'];flight=(None,0)
    elif t<0:bp=sent.bake(ball,t+R,f);flight=(sent,t+R)
    elif t<meet or j in HOOK|JAM:bp=path.bake(ball,t,f);flight=(path,t)
    else:bp=stroke.outgoing.bake(ball,t-meet,f);flight=(stroke.outgoing,t-meet)
    m.update([coral(t,f)])
    if j in('ahead','landing'):m.update([dash(you,AHEAD,.10,t-TL,f)]);look(you,f,ball.location)
    elif j=='gone':
        you.origin=AHEAD+V((0,-.55,0));w=ease(u*3+.3);m.update([stand(you,f,t,'shrug',.35*w,turn=.9*w)]);look(you,f,ball.location,turn=.9*w)
    elif j=='served':m.update([dash(you,V((1.5,6.75,0)),.1,t+R-.30,f)])
    elif j=='over':m.update([dash(you,V((STUCK.x,6.62,0)),.12,t-.10,f)])
    elif j=='inside':m.update([dash(you,V((STUCK.x,5.75,0)),.12,t-.7,f)])
    elif j in('deep','feet','jam'):
        mate.origin.x=5.4;m.update([caught(f,t,ease((t-TF+.22)/.30))])
        if j=='jam':look(you,f,ball.location,V(camera(j,t,u)[0])+Z*.4,ease(u*2.5-.3))
    elif j=='in':m.update([dash(you,V((NEAR.x,NEAR.y+1.0,0)),.05,t-TS,f)])
    elif j=='reach':you.origin=NEAR.copy();m.update([step_in(t-RS,f,V((0,.55,0)),late.pace)])
    elif j in('up','air'):
        for p,x,c in((you,SPOT.x,.05),(mate,MATE.x,.05+P/2)):m.update([dash(p,V((x,SPOT.y-.35,0)),c,t-RT-.35,f)])
    elif t<.4-R+.35:m.update([you.stroke('serve',t+R,f,watch=ball.location if t>=-R-.21 else None,pace=good.pace)])
    elif t>0 and j not in TINY and j not in('stay','partner','both'):you.origin=SPOT.copy();m.update([step_in(t-RT,f,HOME-SPOT,third.pace)])
    if flight[1]<=0:flight=(None,0)
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    props.mouth(you,f,'open',.55 if j in('ahead','landing','gone','feet','jam') else 0)
    return m,bp,*flight
def camera(j,t,u):
    if j=='ahead':return (4.0,2.0,1.05),(1.74,5.2,.55),32
    if j=='served':return (1.95,12.0,2.5),(1.85,2.0,.35),40
    if j=='landing':return (LONG.x+1.3,9.2,1.35),(LONG.x-.12,5.2,.32),36
    if j=='gone':return (3.3,.7,1.45),(1.62,5.0,.42),32
    if j=='bounce':return LAND+V((1.3,-1.9,.75)),LAND+V((-.18,.7,.13)),28
    if j=='before':return (5.4,1.9,1.3),(1.95,5.6,.42),34
    if j=='two':return (3.0,13.2,6.4),(3.05,-.4,-1.9),33
    if j=='over':return (STUCK.x+2.5,5.5,.42),(STUCK.x,6.5,.34),36
    if j=='inside':return (STUCK.x+1.8,10.4,4.2),(STUCK.x+.55,4.9,.2),38
    if j=='deep':return BASE+V((-1.3,4.3,1.35)),BASE+V((-.25,0,.72)),37
    if j=='feet':return STUCK+V((-.95,-2.3,.62)),STUCK+V((-.10,-.04,.20)),38
    if j=='jam':return STUCK+V((-1.3,-3.3,1.05)),STUCK+V((-.06,0,.48)),35
    if j=='serve':return HOME+V((2.9,-2.7,1.05)),HOME+V((.05,-.2,.74)),34
    if j=='stay':return HOME+V((-1.0,-3.9,1.25)),HOME+V((.0,0,.50)),31
    if j=='partner':return MATE+V((1.0,-3.6,1.2)),MATE+V((0,0,.50)),31
    if j=='both':return (3.05,.4,2.3),(3.05,7.2,.55),29
    if j=='let':return (2.05,11.2,2.2),(1.95,4.6,.15),42
    if j=='front':return (7.4,3.7,1.2),(1.9,5.65,.38),30
    if j=='step':return SPOT+V((3.4,-1.6,.85)),SPOT+V((.05,.1,.62)),34
    if j=='hit':return SPOT+V((2.7,-2.6,1.0)),SPOT+V((.10,-.25,.62)),37
    if j=='soft':return SPOT+V((1.5,4.3,2.2)),(1.72,1.0,.75),33
    if j=='low':return (6.6,1.9,1.35),(2.6,-.25,.85),32
    if j=='up':  # The only moving camera: it backs up in front of both of you.
        y=SPOT.y-.35-S/P*(t-RT-.35);return (3.2,y-5.0,1.25),(3.2,y,.62),22
    if j=='air':return (3.1,12.8,3.6),(3.1,1.4,.1),36
    if j=='short':return (2.0,11.8,2.6),(1.9,3.2,-.15),41
    if j=='in':return (NEAR.x+5.3,4.2,1.2),(NEAR.x+.2,4.68,.5),28
    return NEAR+V((2.9,-2.7,1.05)),NEAR+V((.05,-.25,.64)),36
def marks(j,t,u):
    if j in('bounce','let') and t>=TB:return dict(land=[LAND])
    if j=='two':return dict(**{'first':[IN]} if t>=TG-R else {},**{'second':[LAND]} if t>=TB else {})
    if j=='front':return dict(gap=[V((LAND.x,HOME.y-.75,0)),V((LAND.x,LAND.y+.3,0))])
    if j=='low':return dict(gap=[V((OVER.x,0,.89)),OVER-Z*.05])
    if j=='up':return {k:[V((x,SPOT.y-.35-S/P*(t-RT-.35)-d,0)) for d in(.5,1.05)] for k,x in(('mine',SPOT.x),('theirs',MATE.x))}
    return {}
W=[w['start'] for w in json.loads((out/'words.json').read_text())['words']];W.append(json.loads((out/'words.json').read_text())['duration']+.65)
TABLE=[(0,'ahead',.17,3,TL-.02),(3,'served',.45,5,-R+.42),(6,'landing',.36,11.4,TL,TL),(12,'gone',.30,12,TL+.06),(14,'bounce',.42,18,TB,TB),(19,'before',.62,22,RT,RT),
 (24,'two',1.04,24,TG-R-.03,TG-R,0,TB),(30,'over',.33,33,.30),(33,'inside',.50,36,1.05),(36,'deep',.55,38,0,0),(39,'feet',.22,40.6,TF,TF),(42,'jam',.20,42,TF+.05),
 (44,'serve',.48,47.3,-R,-R),(48,'stay',.55,52,-.55),(52,'partner',.5,55,-.1),(55,'both',.5,58,.65),(58,'let',.55,61.2,TB,TB),(62,'front',.10,62,TB+.03),(66,'step',.50,70,RT-.10),(70,'hit',.36,71.3,RT,RT),
 (73,'soft',.36,73,RT+.10),(78,'low',.32,81,RT+TD-.05),(81,'up',.35,84,RT+.54),(84,'air',.42,89,RT+.95),(89,'short',.55,93.2,TS,TS),(94,'in',.5,94,TS-.05),(99,'reach',.34,100.3,RS,RS)]
when=lambda i:W[int(i)]+(i%1 and (i%1)*(W[int(i)+1]-W[int(i)]))
# rate is film speed: 1 is real time. word is the moment the clock reads c.
shots=[(i,j,c-(when(w)-W[i])*k,c+(when(n)-1/24-when(w))*k,list(h)) for (i,j,k,w,c,*h),n in zip(TABLE,[a[0] for a in TABLE[1:]]+[len(W)-1])]
for a in shots:print('info shot',*a[:2],round(a[2],3),round(a[3],3),a[4])
shoot(shots,motion,camera,marks)
