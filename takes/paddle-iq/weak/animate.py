import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from paths import dots,cross,put
# Amber is the weaker one and every ball lands at his feet. Coral, the good one, stands there with nothing to do.
YOU=V((2.5,3.2,0));MATE=V((5.2,3.6,0));COR=V((1.45,-3.0,0));AMB=V((4.2,-2.9,0));NETYOU=V((2.2,2.62,0));NETCOR=V((2.0,-2.62,0))
you=add(YOU,you=True);mate=add(MATE,rgb=GREEN);foe=add(COR,pi,True);foe2=add(AMB,pi,True,AMBER)
for o in next(o for o in foe2.head[0].children if o.name.startswith('Face')).children:  # Worried brows.
    if o.name.startswith('Brow'):o.rotation_euler.y=.5 if o.location.x>0 else -.5;o.location.z+=.016
TF=.85;feed=aimed(foe2.contact('drive'),you.contact('drive'),TF)
LAND=V((4.86,-2.3,RADIUS));main=hit(you,'drive',LAND,.70,incoming=feed,arrival=TF);TL=bounce(main.outgoing)  # Passes him on his empty-hand side.
OTHER=V((1.95,-2.3,RADIUS));fair=hit(you,'drive',OTHER,.70,incoming=feed,arrival=TF);TO=bounce(fair.outgoing)
# The hands battle at the net: you, coral, you, coral.
G=.42;you.origin,foe.origin=NETYOU.copy(),NETCOR.copy();yv,cv=you.contact('volley'),foe.contact('volley');rally=[aimed(cv,yv,G)]
for k in range(4):rally.append(hit((you,foe)[k%2],'volley',(cv,yv)[k%2],G,incoming=rally[-1],arrival=G).outgoing)
you.origin,foe.origin=YOU.copy(),COR.copy()
print('info land',TL,TO,'pace',main.pace,fair.pace,flush=True)
SUN=(1,.55,.05);GO=(.10,1,.22)
SPOTS=[AMB+V((.62*cos(a),.62*sin(a),RADIUS)) for a in [.35+.349*k for k in range(8)]]
STARTS=[V((x,2.8+.25*(k%2),.85+.1*(k%3))) for k,x in enumerate((5.2,4.6,4.0,3.45,1.95,1.6,1.2,.8))]
fan=[dots(aimed(a,b,.70+.035*(k%4)),.03,.68+.035*(k%4),SUN,.036,.25) for k,(a,b) in enumerate(zip(STARTS,SPOTS))]+[dots(main.outgoing,.04,TL-.02,SUN,.036,.25)]
marksat=[cross(p,SUN,.11,.03) for p in SPOTS+[LAND]]
toamber=dots(main.outgoing,.04,TL-.02,GO,.032,.25);tocoral=dots(fair.outgoing,.04,TO-.02,GO,.032,.25)
target=zone(4.5,5.3,-2.7,-1.9,(.08,.42,.12))
FAN={'nine','row','same','again','pick'};HELD={'tuesday','nothing'};RALLY={'some','good','better'}
def droop(p,f,t,w):
    """Shoulders over, both arms hanging. The library's sulk is too small to see."""
    q=f/fps*2.7;b=sin(q);c=cos(1.6*q);hips=V((.034*b,.07*w,.80+.05*w+.014*c));grip=READY_GRIP.lerp(hips+V((.27+.02*b,-.34,-.06+.012*c)),w);free=OFF_HAND.lerp(hips+V((-.25+.02*b,-.36,-.08-.012*c)),w)
    r=p._bake(f,STAND,hips,.06*b,.16+.34*w,grip,Q(Y,.55+2.0*w),free,.05*b,'ready',t,ball.location);look(p,f,p.origin+p.facing@V((.05,-.9,0)));return r
def motion(j,t,f,u,q):
    m={};you.origin=(NETYOU if j in RALLY else YOU).copy();foe.origin=(NETCOR if j in RALLY else V((2.95,-2.8,0)) if j=='partner' else COR).copy();foe.facing=Q(Z,2.35 if j=='partner' else pi)
    foe2.origin=AMB.copy();mate.origin=(V((4.0,3.7,0)) if j in HELD else V((5.8,1.6,0)) if j=='every' else MATE).copy()
    for o in fan:put(o,j in FAN and j!='same',f)
    for o in marksat:put(o,j in FAN,f)
    put(toamber,j in('spread','around','let'),f);put(tocoral,j in('around','let'),f);show(target,j=='smart',f)
    eye=V(camera(j,t,u)[0])
    # The clock is time since your drive. In the hands battle it is time since your first volley.
    if j in HELD:
        k=f/fps;b=sin(2.7*k);hips=V((.03*b,0,.88+.01*sin(3.1*k)));w=ease((u-.12)*3) if j=='nothing' else 0
        m.update([you._bake(f,STAND,hips,.05*b,.04,hips+V((.33+.12*w,-.10-.10*w,-.02+.30*w+.01*sin(2.3*k))),Q(Y,2.35-1.3*w+.07*sin(2.3*k)),hips+V((-.24-.20*w,-.36,.20+.12*w+.012*sin(2.9*k))),-.05*b,'ready',t,None)])
        at=world(you,you.objects['Grip.R'].location)+Z*.093;key(ball,f,at,Q());path=[ball.name,None,you.objects['Grip.R'].name];flight=(None,0)
        look(you,f,at if j=='nothing' else head(foe2),eye if j=='nothing' else head(mate),ease((u-.15)*4))
    elif j in RALLY:
        k=floor(t/G+1e-9)+1;path=rally[k].bake(ball,t-(k-1)*G,f);flight=(rally[k],t-(k-1)*G)
        yours,theirs=dict(some=(0,G),good=(0,G),better=(2*G,3*G))[j]
        m.update([you.stroke('volley',t-yours,f,watch=ball.location),foe.stroke('volley',t-theirs,f,watch=ball.location)])
    else:
        out_=(fair if j=='around' else main).outgoing;path=feed.bake(ball,TF+t,f) if t<0 else out_.bake(ball,t,f);flight=(feed,TF+t) if t<0 else (out_,t)
        if j not in('know','he','partner','end'):m.update([you.stroke('drive',t,f,watch=ball.location,pace=main.pace)])
    if flight[1]<=0:flight=(None,0)
    if j=='know':
        m.update([stand(you,f,t,'slack',.75)]);look(you,f,head(foe2),eye,ease((u-.2)*5),nod=.22*sin(pi*max(0,min(1,(u-.45)/.45)))**2)
    if j=='weaker':  # He swings after it has gone by. Nothing touches the ball, so it is not a stroke.
        n,(_,at,plants)=foe2.stroke('drive',t-TL-.26,f,watch=ball.location);m[n]=['whiff',at,plants]
    if j in('nine','row','every','again','smart','spread','around'):
        w=.35 if j in('spread','around') else .8;m.update([droop(foe2,f,t,w)])
    if j in('same','he','partner','pick'):
        m.update([droop(foe2,f,t,.45+.55*ease(u*3) if j=='he' else 1)])
        floor_=AMB+V((-.1,.8,0))
        if j=='same':look(foe2,f,ball.location if u<.5 else floor_,nod=.1)
        if j=='he':look(foe2,f,eye,floor_,ease((u-.25)*4),nod=.16*sin(pi*max(0,min(1,(u-.5)/.4)))**2)
        if j=='partner':look(foe2,f,floor_,head(foe),ease((u-.5)*5)*(1-ease((u-.8)*6)))
        if j=='pick':look(foe2,f,floor_,eye,ease((u-.5)*4))
    if j=='partner':
        m.update([stand(foe,f,t,'slack',.9)]);look(foe,f,V((2.6,1,1.2)),head(foe2),ease((u-.05)*5));sw=foe.head[0]
        key(sw,f,rotation=Q(Z,.16*sin(9*q)*ease((u-.4)*5))@sw.rotation_quaternion)
    if j in('nine','row','again','tuesday','keep','let','pick','smart'):
        m.update([stand(foe,f,t,'slack',.9)]);look(foe,f,head(foe2) if j in('nine','smart','again') else ball.location)
    if j in('tuesday','nothing'):
        for p in(mate,foe2):m.update([stand(p,f,t,'slack',.8)])
        look(mate,f,head(you));look(foe2,f,head(you))
    if j=='let':m.update([droop(foe2,f,t,1-.6*ease((u-.3)*2))])
    if j=='end':
        w=ease((u-.12)*2.2);m.update([droop(foe2,f,t,1-w)]);look(foe2,f,AMB+V((-.1,.8,0)),eye,w)
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    props.mouth(foe2,f,'open',dict(weaker=.8*ease((u-.4)*4),same=.45,end=.7*ease((u-.5)*3)).get(j,0));props.mouth(foe,f,'open',0)
    return m,path,*flight
def camera(j,t,u):
    if j=='nine':return (3.3,6.4,3.4),(2.75,-1.2,-.1),34
    if j=='row':return (3.7,2.0,3.5),(4.2,-2.4,.55),30
    if j in('every','tour'):return (YOU+V((-1.5,-3.3,1.1)),YOU+V((.28,-.45,.93)),30) if j=='every' else (YOU+V((1.8,-3.2,.8)),YOU+V((.25,-.2,.92)),35)
    if j=='same':return AMB+V((.9,3.4,1.9)),AMB+V((.18,.1,.5)),32
    if j=='weaker':return AMB+V((-1.7,3.6,1.4)),AMB+V((.05,0,.85)),33
    if j=='know':return YOU+V((.4,-2.6,1.45)),YOU+V((.08,0,1.12)),38
    if j=='he':return AMB+V((-.5,2.7,1.25)),AMB+V((0,0,1.02)),40
    if j=='partner':return (3.3,.9,1.5),(3.5,-2.85,.92),30
    if j=='smart':return (3.6,1.9,2.2),(4.55,-2.5,.5),36
    if j=='again':return (5.3,-6.4,2.6),(3.5,.6,.35),28
    if j=='tuesday':return (3.2,8.1,2.4),(3.1,-1.2,.75),28
    if j=='nothing':return YOU+V((.5,-3.2,1.35)),YOU+V((.12,0,1.0)),35
    if j in('spread','around'):return (3.25,6.4,4.2),(2.85,-1.0,0),31
    if j=='some':return (1.2,-1.3,1.5),NETYOU+V((.12,0,1.0)),36
    if j=='good':return NETCOR+V((-.9,2.35,1.35)),NETCOR+V((-.05,0,1.02)),34
    if j=='better':return (4.6,5.6,1.9),(2.12,.9,.98),30
    if j=='keep':return YOU+V((-1.2,-3.0,1.25)),YOU+V((.08,0,.98)),35
    if j=='pick':return AMB+V((-.2,5.2,2.9)),AMB+V((-.1,.3,.55)),34
    if j=='let':return (3.3,6.3,2.4),(2.75,-1.2,.68),36
    e=ease(u);return (AMB+V((.3,3.6,1.45))).lerp(AMB+V((.2,2.6,1.4)),e),(AMB+V((0,0,.92))).lerp(AMB+V((0,0,1.08)),e),38  # The only moving camera.
def marks(j,t,u):
    if j in('spread','around'):return dict(amber=[head(foe2)],coral=[head(foe)])
    return {}
shots=[(0,'nine',-.02,.13,[0]),(3,'row',.34,.68),(7,'every',-.15,.10,[0]),(11,'same',TL-.14,TL+.12,[TL]),(16,'weaker',TL-.05,TL+.40,[TL]),(20,'know',TL+.5,TL+.8),(23,'he',TL+.5,TL+.8),(26,'partner',TL+.5,TL+.9),
 (31,'tour',-.42,.07,[0]),(34,'smart',TL-.26,TL+.14,[TL]),(37,'again',-.12,.34,[0]),(41,'tuesday',0,1),(47,'nothing',1,2),(52,'spread',.12,TL+.04,[TL]),(54,'around',.12,TO+.04,[TO]),
 (55,'some',-.12,.17,[0]),(58,'good',G-.14,G+.12,[G]),(61,'better',2*G-.16,3*G+.2,[2*G,3*G]),(65,'keep',-.52,-.30),(68,'pick',.30,.62),(72,'let',-.46,-.18),(76,'end',-.2,-.08)]
shoot(shots,motion,camera,marks)
