import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from paths import dots,put
import pickleball
# One serve and two returns of it. low is hard and flat, high is slow and deep. Both clocks start at your return, and you run in after both. The big swing holds you back longer.
# Here 'drop' is your lifted return and 'dink' is coral's low drive off a ball that skids. Nobody plays a real drop or dink in this take.
pickleball._STROKES['drop']=((.37,-.45,.84),1.95,.46,.17,.55,.32,.36)
pickleball._STROKES['dink']=((.33,-.62,.47),2.20,.30,.15,.70,.24,.32)
BASE=V((4.5,-7.15,0));NET=2.6;SLOW=(.52,.47,7);QUICK=(.22,.40,6)  # When the run starts, seconds a stride, half strides.
you=add((1.6,7,0),you=True);mate=add((4.6,NET,0),rgb=GREEN);foe=add(BASE,pi,True);foe2=add((1.5,-7.15,0),pi,True,AMBER)
def fall(path,z):
    """After the first bounce, when the ball comes back down to height z."""
    k=round(bounce(path)*2400)+1
    while path.at(k/2400)[1].z>0:k+=1
    while path.at(k/2400)[0].z>z:k+=1
    return k/2400
def meet(p,path,kind,when):
    """Where p stands so the ball reaches the paddle after its bounce."""
    t=when(path,p.contact(kind).z);gap=path.at(t)[0]-p.contact(kind);p.origin=p.origin+V((gap.x,gap.y,0));return t,p.origin.copy()
serve=aimed(foe.contact('serve'),(2.05,5.55,RADIUS),1.58)
RL,FLAT=meet(you,serve,'drive',climb);low=hit(you,'drive',(4.2,-4.3,RADIUS),.80,incoming=serve,arrival=RL)
RH,LIFT=meet(you,serve,'drop',climb);TH=1.92;DEEP=V((4.1,-6.2,RADIUS));high=hit(you,'drop',DEEP,TH,incoming=serve,arrival=RH)
def track(t,D,run):
    """Hips travelled t seconds after the return, and how much of the body is running."""
    START,P,N=run;h=D/N;a=[(t+.13*(j-6)/6-START)/(P/2)-.36 for j in range(13)]
    return sum(max(0,min(D,h*x)) for x in a)/13,sum(0<x<N for x in a)/13
def charge(p,t,f,at,run,stoop=0,eyes=None):
    """From your return at `at` to the kitchen line: long strides and a level stop. Every shoe stays planted between strides."""
    START,P,N=run;p.origin=at.copy();D=at.y-NET;h=D/N;feet=[]
    for i in(0,1):
        q=STAND[i].copy()
        for k in range(i,N+1,2):
            w=(t-START-k*P/2)/(.62*P)
            if w<=0:break
            goal=V((((.13,-.13) if k<N-1 else (.27,-.27))[i],-h*min(k+1,N),0));q=q.lerp(goal,ease(w))+Z*(.17*sin(pi*w) if w<1 else 0)
        feet.append(q)
    y,go=track(t,D,run);a=pi*(t-START)/(P/2);k=f/fps*2.7;b=sin(k);c=cos(1.6*k);pump=.24*sin(a)*(1-stoop)
    rest=V((.034*b,.01*cos(.7*k),.78+.014*c));hips=rest.lerp(V((.02*sin(a),0,.77+.022*cos(2*a)-.08*stoop)),go)
    grip=(READY_GRIP+V((.034*b,.016*c,-.02+.03*sin(1.6*k+.5)))).lerp(hips+V((.30,-.24+pump,.20)),go).lerp(hips+V((.30,-.46,.0)),stoop)
    free=(OFF_HAND+V((.03*b,-.014*sin(k+.8),-.02+.026*sin(1.6*k-.4)))).lerp(hips+V((-.30,-.24-pump,.20)),go).lerp(hips+V((-.42,.02,.38)),stoop)
    go*=1-stoop;d=V((0,-y,0));r=p._bake(f,feet,hips+d,-.18*sin(a)*go+.06*b*(1-go)-.2*stoop,.18+.18*go+.36*stoop,grip+d,Q(Y,.55+.55*go+1.5*stoop)@Q(X,-.3*go),free+d,.2*sin(a)*go,'run',t,None)
    look(p,f,eyes if eyes is not None else ball.location);return r
hip=lambda at,t,run:at+V((0,-track(t,at.y-NET,run)[0],0))
DONE=QUICK[0]+(QUICK[2]/2+.62)*QUICK[1]
# Coral drives the low one back at your shoes. The high one pushes coral behind the baseline.
foe.origin=BASE.copy();RC,CL=meet(foe,low.outgoing,'dink',climb);TL=.80
SHOE=hip(FLAT,RC+TL,SLOW)+V((.50,-.42,RADIUS));fast=hit(foe,'dink',SHOE,TL,incoming=low.outgoing,arrival=RC)
foe.origin=BASE.copy();RD,CH=meet(foe,high.outgoing,'drive',fall)
you.origin=V((LIFT.x,NET,0));TV=1.05;reply=hit(foe,'drive',you.contact('volley'),TV,incoming=high.outgoing,arrival=RD)
HOLD=V((1.9,6.95,0));you.origin=HOLD.copy();e1=aimed(you.contact('drive'),(4.2,-4.3,RADIUS),.80);e2=aimed(you.contact('drop'),DEEP,TH);you.origin=FLAT.copy()
def net(p):return next((k/480,p.at(k/480)[0]) for k in range(1,900) if p.at(k/480)[0].y*p.launch[0][1]<0)
OVER,TAPE=net(low.outgoing);TOP=max((high.outgoing.at(k/100)[0] for k in range(190)),key=lambda q:q.z)
print('info returns',RL,RH,tuple(FLAT),tuple(LIFT),'pace',low.pace,high.pace,fast.pace,reply.pace,'coral',RC,tuple(CL),RD,tuple(CH),'net',[round(net(p.outgoing)[1].z,2) for p in(low,high,fast,reply)],round(net(serve)[1].z,2),'top',tuple(TOP),'shoe',tuple(SHOE),'stop',DONE,flush=True)
assert 2.9<SHOE.y<4.6 and TH>DONE and round(-CH.y/.3048)==28
NO=(.95,.045,.03);GO=(.04,.90,.26)
dl=dots(low.outgoing,.05,.79,NO,.042,.22);dh=dots(high.outgoing,.05,TH-.01,GO,.042,.30);far=dots(high.outgoing,1.0,TH-.01,GO,.042,.34);el=dots(e1,.05,.79,NO,.035,.27);eh=dots(e2,.05,TH-.01,GO,.045,.34);start=dots(e2,.05,.145,GO,.045,.34)
target=zone(.06,6.04,-6.64,-5.55,(.03,.40,.12));line=zone(.06,6.04,2.15,2.78,(.03,.40,.12));caught=zone(.06,6.04,2.15,6.64,RED)
zone(-40,40,-40,40,(.03,.05,.09)).location.z=12  # A dark ceiling, for the shots that look up.
LOW={'blast','skim','hard','back','fast','feet'};END={'choice','ask'}
def scoop(t,f):
    """Coral's low drive: knees bent and chest down to reach a ball that stays under the knee."""
    real=foe._bake;w=ease((t+.58)/.40)*(1-ease((t-.15)/.45))
    foe._bake=lambda fr,feet,hips,tw,lean,*a:real(fr,feet,hips-Z*.20*w+Y*.05*w,tw,lean+.46*w,*a)
    try:return foe.stroke('dink',t,f,watch=ball.location,pace=fast.pace)
    finally:del foe._bake
def coral(low_,t,f):
    if low_:
        foe.origin=BASE.copy();d=foe.facing.inverted()@(CL-BASE)
        if t<RC-.58:return shuffle(foe,t-.05,f,d,2,RC-.66)
        foe.origin=CL.copy();return scoop(t-RC,f)
    foe.origin=BASE.copy();d=foe.facing.inverted()@(CH-BASE)
    if t<RD-.60:return shuffle(foe,t-.75,f,d,4,RD-1.45)
    foe.origin=CH.copy();return foe.stroke('drive',t-RD,f,watch=ball.location,pace=reply.pace)
def practice(t,f):
    """A hard swing with no ball on the paddle. The ball stays in the other hand."""
    real=you._bake;k=f/fps*2.7;d=V((.03*sin(k),0,.012*cos(1.6*k)))
    you._bake=lambda fr,feet,hips,tw,lean,grip,rot,free,sh,kind,at,watch:real(fr,feet,hips+d,tw,lean,grip+d,rot,free+d,sh,'practice',at,None)
    try:return you.stroke('drive',t,f)
    finally:del you._bake
def motion(j,t,f,u,q):
    m={}
    put(dl,j in('skim','hard'),f);put(dh,j in('skim','slower','high','deep','better','air'),f);put(far,j=='line',f);put(el,j in END,f);put(eh,j=='choice',f);put(start,j=='ask',f)
    show(target,j in('better','deep','close','choice'),f);show(line,j in('air','time','line','there'),f);show(caught,j=='fast',f)
    if j in END:
        you.origin=HOLD.copy();foe.origin=BASE.copy();k=f/fps;hips=V((.03*sin(1.9*k),0,.88+.01*sin(3.1*k)));w=ease((u-.25)*4) if j=='ask' else 0
        m.update([practice((t-1.21)*.62,f) if j=='choice' else you._bake(f,STAND,hips,.05*sin(1.9*k),.04,hips+V((.33+.12*w,-.10-.10*w,-.02+.26*w+.012*sin(2.3*k))),Q(Y,2.35-1.2*w+.07*sin(2.3*k)),hips+V((-.20-.10*w,-.42,.24+.012*sin(2.9*k))),-.05*sin(1.9*k),'ready',t,None)])
        at=world(you,you.objects['Grip.R'].location)+Z*.093;key(ball,f,at,Q());eye=V(camera(j,t,u)[0])
        if j=='choice':look(you,f,e1.at(.3)[0],e2.at(.8)[0],ease((u-.45)*4))
        else:look(you,f,e2.at(.6)[0],eye,ease(u*5))
        path,flight=[ball.name,None,you.objects['Grip.R'].name],(None,0)
    else:
        lo=j in LOW;mine,at,r,kind=(low,FLAT,RL,'drive') if lo else (high,LIFT,RH,'drop');theirs,tc=(fast,RC) if lo else (reply,RD)
        flight=(serve,r+t) if t<0 else (mine.outgoing,t) if t<tc else (theirs.outgoing,t-tc);path=flight[0].bake(ball,flight[1],f)
        you.origin=at.copy()
        if t<(SLOW if lo else QUICK)[0]:m.update([you.stroke(kind,t,f,watch=ball.location,pace=mine.pace)])
        else:m.update([charge(you,t,f,at,SLOW if lo else QUICK,ease((t-RC-TL+.20)/.16) if lo else 0)])
        m.update([coral(lo,t,f)])
        if t>.3 and not lo:look(foe,f,ball.location)
    if flight[1]<=0:flight=(None,0)
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)]);look(p,f,ball.location)
    props.mouth(you,f,'open',.7 if j in('fast','feet') else 0)
    return m,path,*flight
def camera(j,t,u):
    H=hip(LIFT,t,QUICK)
    if j=='blast':return FLAT+V((-1.8,-3.2,.95)),FLAT+V((.85,-.6,.82)),25
    if j=='skim':return (-3.9,.2,1.7),(2.9,.0,2.5),20
    if j=='slower':return LIFT+V((3.7,-.8,1.15)),LIFT+V((.1,-.95,.74)),28
    if j=='better':return (3.6,-13.2,3.2),(4.45,-5.0,1.35),27
    if j=='hard':return FLAT+V((-.6,3.9,2.7)),(3.0,.6,.45),30
    if j=='back':return CL+V((-1.3,3.6,1.25)),CL+V((-.10,.2,.40)),36
    if j=='fast':return (-4.3,2.6,2.9),(1.6,2.7,.45),23
    if j=='feet':return SHOE+V((1.15,-1.80,.50)),SHOE+V((-.28,.20,.24)),41
    if j=='high':return LIFT+V((-.7,3.1,.55)),(2.6,1.6,2.75),25
    if j=='deep':return (9.0,-12.6,6.4),(3.3,-3.4,.55),25
    if j=='close':return DEEP+V((-1.8,2.3,.85)),DEEP+V((.10,-.45,.40)),31
    if j=='air':return (-5.3,2.1,1.9),(1.6,2.05,2.25),21
    if j=='time':return H+V((.5,-2.7,1.2)),H+V((.05,0,.78)),23  # The only moving camera: it backs up in front of you.
    if j=='line':return (LIFT.x+.9,8.4,2.1),(2.95,0,.95),27
    if j=='backup':return (2.5,-4.0,1.45),(4.7,-8.2,.42),32
    if j=='from':return (3.05,-3.8,11.6),(3.05,-3.81,0),20
    if j=='there':return (2.9,7.9,2.1),(3.0,-1.5,.75),24
    if j=='choice':return HOLD+V((-1.6,4.0,3.2)),(3.2,.6,1.3),23
    return HOLD+V((-.3,-3.9,1.3)),HOLD+V((.80,0,1.2)),25
def marks(j,t,u):
    if j=='skim':return dict(low=[V((TAPE.x,-1.0,TAPE.z))],high=[net(high.outgoing)[1]])
    if j=='from':return dict(gap=[V((CH.x-.75,-.1,0)),V((CH.x-.75,CH.y,0))])  # finish.py calls this 28 FT.
    if j=='backup':return dict(go=[V((4.05,y,0)) for y in(-6.95,-8.35)])
    if j=='choice':return dict(low=[e1.at(.28)[0]],high=[max((e2.at(k/50)[0] for k in range(99)),key=lambda q:q.z)])
    if j=='ask':return dict(low=[e1.at(.09)[0]],high=[e2.at(.13)[0]])
    return {}
meta=json.loads((out/'words.json').read_text());W=[w['start'] for w in meta['words']]+[meta['duration']+.65]
# First word, name, film speed (1 is real time), then the word at which the clock reads the next number, and exact hits.
TABLE=[(0,'blast',.055,0,.045),(4,'skim',.20,8,OVER),(9,'slower',.38,10.6,0,0),(12,'better',.62,15.4,TH,TH),(16,'hard',.45,18,0,0),(21,'back',.36,23,RC,RC),(24,'fast',.47,24,RC+.31),(28,'feet',.20,29,RC+TL,RC+TL),
 (30,'high',.62,31,0,0),(34,'deep',.80,37.8,TH,TH),(38,'close',.42,41,TH,TH),(42,'air',.80,42,.60),(47,'time',.62,47,.89),(53,'line',.42,53,1.36),(56,'backup',.78,56,1.52,TH),(62,'from',.50,62,RD-.52),(67,'there',.62,68,RD,RD),(69,'choice',1,69,0),(76,'ask',1,76,1.6)]
when=lambda i:W[int(i)]+(i%1 and (i%1)*(W[int(i)+1]-W[int(i)]))
shots=[(i,j,c-(when(w)-W[i])*k,c+(when(n)-1/24-when(w))*k,list(h)) for (i,j,k,w,c,*h),n in zip(TABLE,[a[0] for a in TABLE[1:]]+[len(W)-1])]
for a in shots:print('info shot',*a[:2],round(a[2],3),round(a[3],3),a[4])
shoot(shots,motion,camera,marks)
