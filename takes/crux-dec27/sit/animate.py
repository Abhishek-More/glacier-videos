import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
SA=hold((.23,.093,.92),1);SB=hold((-.23,.093,.96),1);A1=hold((.27,.093,1.50),1);B1=hold((-.27,.093,1.64),1);A2=hold((.28,.093,2.06),1);B2=hold((-.25,.093,2.20),1)
L0=hold((.24,.05,.30),0);R0=hold((-.24,.05,.34),0);L1=hold((.27,.05,.78),0);R1=hold((-.27,.05,.88),0)
bpy.context.view_layer.update();c=Body(p);c.settle()
SEAT=V((0,.74,.21));MATL,MATR=V((.23,.10,c.sole)),V((-.23,.11,c.sole))
low={A:SA,B:SB,L:L0,R:R0};high={A:A1,B:B1,L:L0,R:R0}
def seat(t,on=1,feet=0,up=0,lap=0):
    """Sitting under the wall. on: hands on the start holds, feet: shoes on, up: hips leave the mat."""
    b=sin(2.1*t);rise=V((0,.42,.76));h=SEAT.lerp(rise,up)+V((.008*b,0,.004*sin(2.7*t)))*(1-.5*up);at={};free={}
    for i,(k,s_) in enumerate(((A,SA),(B,SB))):
        rest=SEAT+V(((1-2*i)*.24,-.42,.30+.01*b));w=ease(on*1.5-.4*i)
        if w>=1:at[k]=s_
        else:free[k]=rest.lerp(s_,w)+V((0,.06*sin(pi*w),.05*sin(pi*w)))
    for i,(k,a,b_) in enumerate(((L,MATL,L0),(R,MATR,R0))):
        w=ease(feet*2-i)
        if w<=0:at[k]=a
        elif w>=1:at[k]=b_
        else:free[k]=a.lerp(b_,w)+V((0,.10*sin(pi*w),.05*sin(pi*w)))
    c.pose(h,at,free,lean=.42-.32*up,twist=.03*b,gaze=.30-.05*up,pitch=(.0,.0),yaw=.55,spread=.55)
def upright(t,pull=0):
    """On the mat, hands already on the third and fourth holds."""
    b=sin(2.2*t);h=V((.02*b,.56-.08*pull,.94+.03*pull))
    c.pose(h,{A:A1,B:B1,L:V((.17,.52,c.sole)),R:V((-.17,.55,c.sole))},{},lean=.06,twist=.05*b,gaze=.35+.04*sin(2.4*t),pitch=(0,0),yaw=.45,spread=.4)
def pose(j,t,u,f):
    c.out(j=='most')
    if j=='skip':c.move(high,A,A2,span(.34,.86,u),t=t,look=.4)
    elif j=='tag':upright(t)
    elif j=='stood':upright(t,ease(u))
    elif j=='mat':seat(t,on=0)
    elif j=='hands':seat(t,on=span(.1,1.3,u*1.5))
    elif j=='feet':seat(t,feet=span(0,1,(u-.05)*1.25))
    elif j=='straight':seat(t,feet=1,up=.06*sin(pi*u))
    elif j=='push':seat(t,feet=1,up=ease((u-.12)/.62))
    elif j=='one':c.move(low,A,A1,span(.05,1,u*1.1),t=t,look=.35)
    elif j=='two':c.move({**low,A:A1},B,B1,span(.05,1,u*1.1),t=t,look=.4)
    elif j=='started':upright(t,ease(u))
    elif j=='climb':c.move({**high,A:A2},B,B2,span(0,1,u*1.2),t=t,look=.4)
    else:c.stand(-1.35,t,lift=.55*ease(u*3)-.12*ease((u-.6)*4),look=.15)
    return c.bake(f)
shots=[(0,'skip',(0,.28,1.36),4.7,1.12,.03),(9,'tag',(0,.20,1.02),3.3,1.10,.05),(14,'stood',(0,.45,1.12),4.6,.85,.03),
 (20,'mat',(0,.55,.62),3.7,1.05,.05),(30,'hands',(0,.42,.84),2.9,1.12,.12),(38,'feet',(0,.35,.50),2.7,.95,.08),(43,'straight',(0,.45,.78),3.1,1.35,.04),(47,'push',(0,.45,.86),3.7,1.12,.03),
 (57,'one',(0,.3,1.08),3.6,.70,.02),(61,'two',(0,.3,1.25),3.6,-.55,.02),(64,'started',(0,.45,1.12),4.6,-.9,.03),(69,'climb',(0,.3,1.72),4.2,.5,.0),(73,'most',(0,1.35,1.12),4.6,.2,.03)]
shoot(shots,'push',pose,{'sa':SA,'sb':SB,'a1':A1,'b1':B1},lambda at,d,a,v:(at+V((0,0,.10*v)),d-.25*v,a-.10*v),
 also=[starts[30]+.4,starts[38]+.35,starts[38]+.9,starts[57]+.45,starts[61]+.3])
