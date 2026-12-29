import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from paths import dots,put
# You play the +X side, your partner the -X side. The camera sees +X on the right from the net and on the left from the baseline.
YOU=V((4.55,2.72,0));MATE=V((1.55,2.72,0));FOE=V((4.75,-2.55,0));FOE2=V((1.8,-2.55,0))
you=add(YOU,you=True);mate=add(MATE,rgb=GREEN);foe=add(FOE,pi,True);foe2=add(FOE2,pi,True,AMBER)
def when(path,test,k=1):
    while not test(*path.at(k/2400)[:2]):k+=1
    return k/2400
# Rally one: the deep lob. The clock is time since coral lifts it.
LAND=V((4.72,5.55,RADIUS));lob=aimed(foe.contact('dink'),LAND,1.36);TL=bounce(lob);OVER=when(lob,lambda p,v:p.y>YOU.y);APEX=when(lob,lambda p,v:v.z<0)
TC=when(lob,lambda p,v:v.z<0 and p.z<mate.contact('drop').z,round(TL*2400)+60);gap=lob.at(TC)[0]-mate.contact('drop');SPOT=MATE+V((gap.x,gap.y,0));mate.origin=SPOT.copy()
reply=hit(mate,'drop',(2.2,-1.3,RADIUS),1.45,incoming=lob,arrival=TC)
IN=V((-.36,-.62,0));LEAVE=.20;A=MATE+V((.25,.3,0));B=SPOT+IN;PACE=(B-A).length/(TC-.56-LEAVE);SLIDE=V((-2.95,.12,0));OFF_AT=TC-1.38
# Rally two: you both went, and coral volleys into the half nobody is in. The clock is time since that volley.
DEEP=V((5.05,5.95,0));CROWD=V((3.75,6.2,0));TB=.95;soft=aimed((4.9,5.5,.85),foe.contact('volley'),TB);HOLE=V((1.5,4.7,RADIUS));kill=aimed(foe.contact('volley'),HOLE,.92);TK=bounce(kill)
# Rally three: the short lob, met in the air one step back. The clock is time since your overhead.
BACK=V((0,-.62,0));NEAR=YOU-BACK;you.origin=NEAR.copy();TS=1.18;short=aimed(foe.contact('dink'),you.contact('overhead'),TS);smash=hit(you,'overhead',(2.6,-5.2,RADIUS),.50,incoming=short,arrival=TS)
print('info over',OVER,tuple(lob.at(OVER)[0]),'apex',APEX,lob.at(APEX)[0].z,'land',TL,'contact',TC,tuple(SPOT),'run',PACE,'pace',reply.pace,smash.pace,'overhead',tuple(you.contact('overhead')),'kill',TK,flush=True)
GO=(.04,.36,.10);HALF=(.06,3.02,2.16,6.65);REST=(3.08,6.04,2.16,6.65)
left=zone(*HALF,GO);mine=zone(*REST,GO);empty=zone(*HALF,RED)
far_dots=dots(lob,.20,TL-.02,(1,.22,.13),.035,.26);near_dots=dots(short,.20,TS-.03,(.15,.95,.62),.035,.26)
mark=zone(-.17,.17,-.17,.17,(1,.62,.05));mark.location=(HOLE.x,HOLE.y,-.4);mark.rotation_euler.z=pi/4

def go(p,a,b,t,f,pace,lag=0,eyes=None):
    """Run from a towards b, passing a when t is 0."""
    d=(b-a).normalized();p.facing=Q(Z,atan2(d.x,-d.y));stride=1.5;P=stride/pace
    p.origin=a+p.facing@V((0,stride*(lag+.32),0));return run(p,t+lag*P,f,stride,P,eyes)
def to_ball(t,f):return go(mate,A,B,t-LEAVE,f,PACE,.1)
def step_in(p,t,f,kind,D,pace,first,second,ends):
    """A stroke with two steps into it from D away: the paddle-side shoe, then the other one."""
    k=f/fps*2.7;b=sin(k);c=cos(1.6*k);idle=1-ease((t+.64)/.43)*(1-ease((t-.21)/.46));real=p._bake
    at=D*(1-ease((t+first[0]-.02)/(first[0]-second[0]+second[1]-.02)));raw=[max(0,min(1,(t+a)/w)) for a,w in (first,second)]
    def shifted(frame,shoes,hips,twist,lean,grip,rot,free,shoulder,kind_,when_,watch):
        shoes=[s_+D*(1-ease(r))+V(e)*ease(r)+Z*(.08*sin(pi*r)) for s_,r,e in zip(STAND,raw,ends)]
        return real(frame,shoes,hips+at+V((.034*b,.01*cos(.7*k),.014*c-.02))*idle,twist+.06*b*idle,lean,grip+at+V((.034*b,.016*cos(k),-.02+.03*sin(1.6*k+.5)))*idle,Q(Y,.09*b*idle)@rot,free+at+V((.03*b,-.014*sin(k+.8),-.02+.026*sin(1.6*k-.4)))*idle,shoulder+.05*b*idle,kind_,when_,watch)
    p._bake=shifted
    try:return p.stroke(kind,t,f,watch=ball.location,pace=pace)
    finally:del p._bake
def reply_step(t,f):mate.origin=SPOT.copy();return step_in(mate,t-TC,f,'drop',IN,reply.pace,(.62,.26),(.36,.28),((.02,.13,0),(.02,-.24,0)))
def smash_step(t,f):you.origin=NEAR.copy();return step_in(you,t,f,'overhead',BACK,smash.pace,(.88,.32),(.56,.30),((0,.14,0),(0,-.10,0)))
def stretch(f,t,w):
    """Paddle as high as it goes, tipping back off the front shoe. w runs 0 to 1."""
    q=f/fps*2.7;b=sin(q);c=cos(1.6*q);e=ease(w);feet=[STAND[0].copy(),STAND[1]+V((-.03,.46,0))*e+Z*(.10*sin(pi*e))]
    hips=V((.02*b,.03+.24*e,.84-.05*e+.012*c));grip=hips+V((.20,-.10+.24*e,1.10-.05*e+.012*c));free=hips+V((-.52,-.22,.34+.12*e+.02*c))
    return you._bake(f,feet,hips,-.10*e+.03*b,-.10-.34*e,grip,Q(X,-.12-.55*e)@Q(Y,.06*b),free,.10*e,'ready',t,ball.location)
def spin_round(f,t,w):
    """Drop step: everything swings round over the +X shoe until your back is to the net."""
    e=ease(w);q=f/fps*2.7;b=sin(q);you.facing=Q(Z,-pi*.94*e);you.origin=YOU+STAND[0]-you.facing@STAND[0]
    hips=V((.03*b,-.07*e,.79));pump=.16*sin(5*w)
    return you._bake(f,[STAND[0].copy(),STAND[1]+Z*(.13*sin(pi*e))],hips,-.20*sin(pi*e),.16+.16*e,hips+V((.30,-.26+pump,.24)),Q(Y,.55+.5*e),hips+V((-.30,-.26-pump,.24)),-.2*sin(pi*e),'ready',t,ball.location)
def cupped(p,f,w):hand(p,f,OFF_HAND.lerp(V((-.27,-.30,1.45)),w))
DEEP_LOB={'miss','over','let','take','turn','straight','see','side','job','left','switch','slide','cover','both'};SECOND={'next','empty'};BESIDE={'who','end'}
def motion(j,t,f,u,q):
    m={};you.origin,mate.origin,foe.origin,foe2.origin=YOU.copy(),MATE.copy(),FOE.copy(),FOE2.copy();you.facing=Q();mate.facing=Q()
    show(left,j in('job','left','switch','slide','cover'),f);show(mine,j=='cover',f);show(empty,j in('both','next','empty'),f);mark.location.z=.004 if j=='empty' and t>=TK else -.4;mark.keyframe_insert(data_path='location',index=2,frame=f)
    put(far_dots,j=='over',f);put(near_dots,j=='reach',f)
    if j in DEEP_LOB:flight=(lob,t) if t<TC else (reply.outgoing,t-TC)
    elif j in SECOND:flight=(soft,TB+t) if t<0 else (kill,t)
    else:flight=(short,TS+t) if t<0 else (smash.outgoing,t)
    path=flight[0].bake(ball,flight[1],f)
    if j in DEEP_LOB:
        if t<.62:m.update([foe.stroke('dink',t,f,watch=ball.location)])
        if j=='both':m.update([go(you,YOU+V((.35,.2,0)),DEEP,t-.42,f,2.75,.35),go(mate,A,CROWD,t-LEAVE-.1,f,2.95)])
        elif t>=LEAVE:m.update([to_ball(t,f) if t<TC-.58 and j!='take' else reply_step(t,f)])
        if j=='miss':m.update([stretch(f,t,u*.9+.05)]);look(you,f,ball.location,nod=.22)
        elif j in('over','let'):m.update([stand(you,f,t,'slack',.35)]);look(you,f,ball.location,nod=-.2)
        elif j=='turn':m.update([spin_round(f,t,u*1.05)]);look(you,f,ball.location,nod=-.2)
        elif j in('straight','see','side'):m.update([stand(you,f,t)]);look(you,f,ball.location)
        elif j in('job','left'):m.update([stand(you,f,t)]);look(you,f,ball.location if j=='job' else head(mate),(1.4,3.4,.1),ease((u-.15)*3))
        elif j=='switch':
            w=ease(u*4);m.update([stand(you,f,t,'slack',.2,turn=-1.1*w)]);cupped(you,f,w);look(you,f,head(mate),YOU+V((-1.6,-1.7,1.5)),.6*w,turn=-1.1*w)
        elif j in('slide','cover'):m.update([shuffle(you,t-OFF_AT,f,SLIDE,4,1.46)])
    elif j in SECOND:
        you.origin,mate.origin=DEEP.copy(),CROWD.copy();m.update([foe.stroke('volley',t,f,watch=ball.location,pace=1.4)] if t<.55 else [])
        if j=='empty':m.update([shuffle(mate,t-.50,f,(-.9,-.1,0),2,.75)])
    elif j in('reach','step','smash'):m.update([smash_step(t,f)])
    else:
        you.origin,mate.origin=V((3.72,2.75,0)),V((2.42,2.75,0));eye=V(camera(j,t,u)[0])
        for p,o,x in ((you,mate,.35),(mate,you,-.35)):
            w=ease(u*3) if j=='end' else 0;m.update([stand(p,f,t,'shrug' if p is you else 'slack',w if p is you else .55)])
            look(p,f,ball.location if j=='who' else head(o),head(o) if j=='who' else eye+V((x,0,0)),ease((u-.08)*3.4))
    if flight[1]<=0:flight=(None,0)
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    now=(f-1)/fps-WORDS[37]['start'];props.mouth(you,f,'open',.9*ease((now+.05)/.1)*(1-ease((now-.42)/.15)) if j=='switch' else .45 if j in('miss','turn') else .5*ease((u-.3)*4) if j=='end' else 0)
    return m,path,*flight
TOP=((3.05,8.3,10.2),(3.05,5.08,0),32)
def camera(j,t,u):
    if j=='miss':return (3.15,.35,.95),(4.45,2.86,1.52),28
    if j=='over':return (9.6,4.05,1.75),(4.4,4.05,1.5),24
    if j=='reach':return (9.3,4.9,1.75),(4.4,2.75,1.5),29
    if j=='let':return (3.4,-2.2,2.1),(3.6,3.6,.75),26
    if j=='take':return SPOT+V((1.5,-3.3,1.15)),SPOT+V((.10,-.1,.80)),34
    if j=='turn':return (5.55,6.1,1.35),(4.72,2.72,.93),36
    if j in('straight','cover','both','empty'):return TOP
    if j=='see':return (2.9,9.4,1.45),(3.42,3.6,1.45),29
    if j=='side':return (9.3,5.9,1.35),(3.8,6.2,.82),29
    if j=='job':return (3.05,-2.6,5.6),(3.05,3.8,.0),32
    if j=='left':return (-.7,.2,2.3),(3.2,3.6,.5),25
    if j=='switch':return YOU+V((-.42,-2.6,1.45)),YOU+V((-.16,0,1.10)),31
    if j=='slide':  # The only moving camera: it goes with you.
        e=ease((t-OFF_AT-.05)/1.3);return V((4.0,-1.5,1.75)).lerp(V((2.2,-1.5,1.75)),e),V((4.1,3.1,.72)).lerp(V((2.2,3.1,.72)),e),30
    if j=='next':return (4.0,-6.4,2.5),(3.6,1.5,.75),27
    if j=='step':return (7.3,3.95,1.1),(4.6,3.08,.12),44
    if j=='smash':return (6.5,.35,1.25),(4.55,3.2,1.10),32
    if j=='who':return (3.1,-1.6,1.5),(3.1,2.75,.92),34
    return (3.26,-.7,1.45),(3.26,2.75,1.06),25.5
def marks(j,t,u):
    if j=='straight':return dict(you=[YOU+V((.0,.55,0)),V((YOU.x,6.2,0))],mate=[MATE+V((-.15,.75,0)),SPOT+V((-.55,-.6,0))])
    if j=='see':return dict(sight=[head(mate),ball.location.copy()])
    if j=='job':return dict(go=[YOU+V((-.55,.25,0)),V((1.5,2.97,0))])
    if j=='left':return dict(open=[(1.95,3.3,0)])
    if j=='switch':return dict(mouth=[head(you)+V((-.09,-.17,-.045))])
    if j=='both':return dict(you=[V((5.45,2.9,0)),V((5.75,6.0,0))],mate=[MATE+V((-.15,.75,0)),CROWD+V((-.75,-.35,0))])
    if j=='empty':return dict(empty=[(1.5,3.5,0)])
    if j=='step':return dict(back=[V((5.0,YOU.y-.1,0)),V((5.0,NEAR.y+.28,0))])
    return {}
DATA=json.loads((out/'words.json').read_text());WORDS=DATA['words'];W=[w['start'] for w in WORDS]+[DATA['duration']+.65]
at=lambda i:W[int(i)]+(i%1 and (i%1)*(W[int(i)+1]-W[int(i)]))
# First word, shot, film speed (1 is real time), then the word at which the clock reads c, and any exact hits.
TABLE=[(0,'miss',.20,0,OVER-.02),(4,'over',.62,4,OVER-.06),(7,'let',1,7,.55),(10,'take',.8,11,TC,TC),(12,'turn',.75,12,.22),(17,'straight',.72,17,.34),
 (20,'see',.36,20,.46),(25,'side',.75,27.4,TL,TL),(28,'job',.50,28,.42),(33,'left',.36,33,.80),(36,'switch',.30,36,.36),(38,'slide',1,38,OFF_AT+.02),(41,'cover',.9,42,TC,TC),
 (43,'both',.95,43,.46),(48,'next',.45,50,0,0),(53,'empty',.75,55.5,TK,TK),(57,'reach',.62,57,-1.02),(64,'step',.88,64,-.92),(67,'smash',.55,69.25,0,0),(70,'who',.5,70,.45),(74,'end',.3,74,1.05)]
shots=[(i,j,c-(at(w)-W[i])*k,c+(at(n)-1/24-at(w))*k,list(h)) for (i,j,k,w,c,*h),n in zip(TABLE,[a[0] for a in TABLE[1:]]+[len(W)-1])]
for a in shots:print('info shot',*a[:2],round(a[2],3),round(a[3],3),a[4])
shoot(shots,motion,camera,marks)
