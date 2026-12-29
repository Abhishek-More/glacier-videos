import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
# The partner's paddle side points at you, so he takes your ball with his forehand volley.
YOU=V((4.25,3.15,0));HIT=V((3.45,2.62,0));CROSS=V((1.85,-.5,0));MATE=HIT-CROSS
you=add(YOU,you=True);mate=add(HIT,rgb=GREEN);foe=add((3.5,-6.7,0),pi,True);foe2=add((1.5,-6.5,0),pi,True,AMBER)
TV=.92;feed=aimed(foe.contact('drive'),mate.contact('volley'),TV);poach=hit(mate,'volley',(1.1,-4.6,RADIUS),.62,incoming=feed,arrival=TV);TW=bounce(poach.outgoing)
SENT=.95;before=aimed((3.9,2.3,1.0),foe.contact('drive'),SENT);GO=-.62;SPAN=TV-.50-GO  # He leaves before their paddle even touches the ball.
HOLE=V((1.45,4.75,RADIUS));TH=1.05;gap=aimed(foe.contact('drive'),HOLE,TH)
SLIDE=V((-2.75,.35,0))
print('poach',poach.pace,'lands',tuple(poach.outgoing.at(TW)[0]),'gap',tuple(gap.at(TH)[0]),flush=True)
left=zone(.06,3.02,2.16,6.65,LIME);hole=zone(.06,3.02,2.16,6.65,RED);TOP=Z*1.35
def crossing(t,f,eyes=None):
    """Partner: shuffle over, then the volley."""
    if t<TV-.50:mate.origin=MATE.copy();return shuffle(mate,t-GO,f,CROSS,3,SPAN,eyes)
    mate.origin=HIT.copy();return mate.stroke('volley',t-TV,f,watch=eyes if eyes is not None else ball.location,pace=poach.pace)
def motion(j,t,f,u,q):
    m={};mate.origin=HIT.copy();show(left,j in('space','slide'),f);show(hole,j in('next','gap'),f)
    if j in('next','gap'):path=gap.bake(ball,t,f);flight=(gap,t)
    elif t<0:path=before.bake(ball,SENT+t,f);flight=(before,SENT+t)
    elif t<TV:path=feed.bake(ball,t,f);flight=(feed,t)
    else:
        w=min(t-TV,1.35);path=poach.outgoing.bake(ball,w,f);flight=(poach.outgoing,w)
    if flight[1]<=0:flight=(None,0)
    # Whoever hit the last drive.
    m.update([foe.stroke('drive',t,f,watch=ball.location) if t<.6 else stand(foe,f,t)])
    if j in('steal','moving','better','hog','letthem'):m.update([crossing(t,f)])
    if j=='stare':
        m.update([stand(mate,f,t)]);m.update([stand(you,f,t,'slack',.75)]);look(you,f,ball.location,head(mate),ease((u-.10)*3.2))
    elif j in('steal','hog'):
        m.update([stand(you,f,t,'shrug',.25*ease((t-TV)/.3))]);look(you,f,ball.location,head(mate),ease((t-TV+.02)/.10))
    elif j=='space':
        m.update([stand(you,f,t)]);look(you,f,HIT+TOP,(1.5,3.6,.1),ease((u-.15)*3))
    elif j=='slide':
        m.update([shuffle(you,t-TV-.05,f,SLIDE,4,1.50)])
    elif j=='sulk':
        m.update([stand(you,f,t,'sulk',ease((u+.25)*2.2))]);look(you,f,HIT+TOP,YOU+V((-.2,-1.5,.2)),ease((u+.1)*2),turn=0)
    elif j in('next','gap'):
        m.update([stand(you,f,t,'sulk',1-ease((t-.70)/.25))]);look(you,f,YOU+V((-.2,-1.5,.2)),ball.location,ease((t-.62)/.22));m.update([stand(mate,f,t)])
        look(mate,f,(3.4,-6,1),ball.location,ease((t-.25)/.2))
    elif j=='end':
        w=ease((u-.08)*3);eye=V((3.75,-1.6,1.45));m.update([stand(you,f,t,'shrug',w)]);look(you,f,head(mate),eye,w)
        m.update([stand(mate,f,t,'slack',.6)]);look(mate,f,(1.1,-4.6,.6),eye+V((-.6,0,0)),ease((u-.4)*3))
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    props.mouth(mate,f,'open',.5*ease((u-.45)*4) if j=='end' else 0)
    return m,path,*flight
def camera(j,t,u):
    if j=='steal':return (4.35,-.75,1.45),(3.85,2.8,.98),32
    if j=='stare':return (4.75,.55,1.4),(4.12,3.15,1.12),40
    if j=='letthem':return (3.9,8.9,2.5),(2.9,0,.55),40
    if j=='moving':return (3.05,2.95,8.2),(3.05,3.0,0),40
    if j=='better':return (2.75,-1.05,1.35),(3.68,2.8,.93),33
    if j=='space':return (2.95,-1.9,5.5),(2.95,3.5,.1),33
    if j=='slide':  # The only moving camera: it goes with you.
        e=ease((t-TV-.05)/1.5);return V((3.9,-1.2,1.75)).lerp(V((2.2,-1.2,1.75)),e),V((3.75,3.1,.72)).lerp(V((2.35,3.1,.72)),e),33
    if j=='sulk':return (5.2,.1,1.25),(4.36,3.15,.92),38
    if j=='next':return (4.3,-9.7,1.9),(2.6,0,.72),38
    if j=='gap':return (2.6,-2.3,2.7),(2.85,3.9,.42),30
    if j=='hog':return (5.3,-.1,1.3),(3.74,2.85,.95),35
    return (3.75,-1.35,1.4),(3.82,2.9,.96),36
def marks(j,t,u):
    if j=='moving':return dict(go=[MATE+V((.45,-.35,0)),HIT+V((-.15,-.35,0))])
    if j=='space':return dict(go=[YOU+V((-.5,.35,0)),YOU+V((-2.55,.45,0))])
    return {}
shots=[(0,'steal',TV-.09,TV+.09,[TV]),(4,'stare',TV+.12,TV+.40),(6,'letthem',TV-.10,TV+TW+.06,[TV,TV+TW]),
 (8,'moving',-.60,TV-.14,[0]),(13,'better',TV-.42,TV+.30,[TV]),(19,'space',TV+.2,TV+.5),(27,'slide',TV+.0001,TV+1.68),
 (33,'sulk',TV+.3,TV+.6),(36,'next',.02,.60),(40,'gap',.62,TH+.42,[TH]),(46,'hog',TV-.42,TV+.16,[TV]),(51,'end',TV+.5,TV+.9)]
shoot(shots,motion,camera,marks)
