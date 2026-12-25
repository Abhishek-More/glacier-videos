import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
YOU=V((3.45,2.62,0));MATE=V((1.55,2.68,0));FOE=V((3.95,-2.5,0));FOE2=V((1.75,-2.5,0))
you=add(YOU,you=True);mate=add(MATE,rgb=GREEN);foe=add(FOE,pi,True);foe2=add(FOE2,pi,True,AMBER)
# His paddle hand points at -X, so his backhand shoulder is on the +X side.
TD=.86;dink=aimed(foe.contact('dink'),you.contact('dink'),TD);LAND=V((4.75,-6.05,RADIUS));TL=1.52;lob=aimed(you.contact('dink'),LAND,TL)
k=0
while lob.at(k/240)[0].y>FOE.y:k+=1
OVER=k/240;ABOVE=lob.at(OVER)[0];APEX=max(range(1,int(TL*240)),key=lambda n:lob.at(n/240)[0].z)/240
print('over',OVER,tuple(ABOVE),'apex',APEX,lob.at(APEX)[0].z,'net',flush=True);assert ABOVE.x-FOE.x>.2
strip=zone(.06,6.04,2.14,2.62,LIME);SHOULDER=FOE+V((.20,0,1.22))
def motion(j,t,f,u,q):
    m={};show(strip,j=='line',f);foe.origin=FOE.copy();foe2.origin=FOE2.copy();foe.facing=Q(Z,pi);foe2.facing=Q(Z,pi)
    if t<0:path=dink.bake(ball,TD+t,f);flight=(dink,TD+t)
    else:path=lob.bake(ball,t,f);flight=(lob,t)
    if t==0:flight=(None,0)
    if t<.68 and j not in('lean','weight'):m.update([you.stroke('dink',t,f,watch=ball.location,pace=1.25)])
    if j in('over',):
        for p,w in ((foe,.75),(foe2,.75)):m.update([stand(p,f,t,'lean',w*(1-.45*u))]);look(p,f,ball.location,nod=-.34)
    elif j=='more':
        w=ease(u*2.4);m.update([stand(you,f,t,'slack',.55*w)]);look(you,f,ball.location,YOU+V((.35,-3.2,1.45)),w)
    elif j in('lean','weight'):
        for p in (foe,foe2):
            w=ease(u*1.4+.5) if j=='lean' else 1;m.update([stand(p,f,t,'lean',w+(.10*sin(2.2*q) if j=='weight' else 0))]);look(p,f,ball.location)
    elif j in('setup','lift','shoulder'):
        for p in (foe,foe2):
            w=1-.55*ease((t-.25)/.35);m.update([stand(p,f,t,'lean',w)])
            look(p,f,ball.location,nod=-.30*ease((t-.25)/.3))
    elif j=='chase':
        # Already turned: heads down, back to the net.
        for p,o,lag in ((foe,FOE+V((.05,-.35,0)),0),(foe2,FOE2+V((.55,-.05,0)),.17)):
            p.origin=o;p.facing=Q(Z,0);m.update([run(p,t-.62+lag,f)]);look(p,f,ball.location,nod=-.2)
    elif j=='line':
        for p in (foe,foe2):p.origin+=V((0,-3.4,0));p.facing=Q(Z,0)
        m.update([stand(you,f,t),stand(mate,f,t)])
    elif j in('cheap','end'):
        foe.origin=V((4.1,-5.9,0));foe2.origin=V((2.2,-5.6,0));w=ease(u*3+.3)
        m.update([stand(foe,f,t,'protest',w if j=='cheap' else 1),stand(foe2,f,t,'slack',.8)]);look(foe,f,YOU+Z*1.3);look(foe2,f,foe.origin+Z*1.3,YOU+Z*1.3,ease(u*2))
        if j=='end':
            w=ease((u-.22)*3.2);eye=V((3.75,-1.5,1.45));m.update([stand(you,f,t,'shrug',w)]);look(you,f,foe.origin+Z*1.4,eye,ease((u-.12)*3.2))
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    props.mouth(foe,f,'open',(.4+.6*abs(sin(9*q))) if j=='cheap' else 0)
    return m,path,*flight
def camera(j,t,u):
    if j=='over':return (2.9,1.5,1.5),(2.9,-2.5,1.5),22
    if j=='more':return YOU+V((.35,-3.3,1.2)),YOU+V((.02,0,.98)),42
    if j=='lean':return (6.9,-1.55,1.15),(3.95,-2.05,.86),42
    if j=='weight':return (6.35,-1.0,1.35),(3.95,-2.0,.90),40
    if j=='setup':return YOU+V((-2.5,-2.45,1.05)),YOU+V((.08,-.2,.84)),42
    if j=='lift':return YOU+V((1.7,-2.15,1.05)),YOU+V((.10,-.2,1.12)),33
    if j=='shoulder':  # The only moving camera: it rises with the ball.
        e=ease(u*1.15);return V((2.55,5.6,1.75)).lerp(V((2.45,5.0,2.9)),e),V((3.75,-1.2,1.35)).lerp(V((3.95,-2.5,1.45)),e),40
    if j=='chase':return (3.45,-10.6,1.7),(3.5,-4.2,1.05),31
    if j=='line':return (2.55,-1.6,1.6),(2.5,2.6,.80),26
    if j=='cheap':return (4.35,-2.35,1.3),(4.1,-5.9,1.10),40
    return (3.75,-1.0,1.35),(3.5,2.62,.99),41
def marks(j,t,u):
    if j=='shoulder':return dict(shoulder=[SHOULDER])
    return {}
shots=[(0,'over',APEX-.04,OVER+.20),(5,'more',.66,1.1),(11,'lean',-.80,-.30),(17,'weight',-.60,-.25),(24,'setup',-.80,-.06),(30,'lift',-.12,.24,[0]),
 (33,'shoulder',.10,TL-.45),(37,'chase',.62,TL+.05,[TL]),(41,'line',TL+.05,TL+.5),(49,'cheap',TL+.4,TL+.7),(51,'end',TL+.7,TL+1.1)]
shoot(shots,motion,camera,marks)
