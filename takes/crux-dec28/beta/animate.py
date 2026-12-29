import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
A0=hold((.28,.093,2.04),1);B0=hold((-.28,.093,2.12),1);G=hold((.14,.093,2.66),1)
L0=hold((.34,.05,1.04),0);R0=hold((-.26,.05,.72),0)
bpy.context.view_layer.update();c=Body(p);c.settle()
on={A:A0,B:B0,L:L0,R:R0}
def dangle(t,wild=1,look=.2):
    """Left foot off, feeling around for something to stand on."""
    c.stance({A:A0,B:B0,R:R0},{L:V((.40+.05*sin(3.3*t)*wild,.34+.06*sin(4.1*t),.76+.05*sin(5.1*t+1)*wild))},t=t,look=look,sway=1.6)
def watch(t,y=1.15):
    b=sin(2.2*t);h=V((.02*b,y,.94+.005*sin(2.9*t)))
    c.pose(h,{L:V((.17,y,c.sole)),R:V((-.17,y+.03,c.sole))},{k:h+V(((1-2*i)*.28,-.08,-.04+.012*b)) for i,k in enumerate(HANDS)},lean=.02,twist=.05*b,gaze=.42+.05*sin(1.9*t),pitch=(0,0),yaw=.35,spread=.35)
def pose(j,t,u,f):
    c.out(j in('hate','ask','no','shut','sit','help','show'))
    if j=='yell':dangle(t,look=.2+.25*sin(3*t))
    elif j in('guy','foot'):dangle(t)
    elif j=='annoy':dangle(t,.5,look=.05+.10*sin(4*t))
    elif j=='right':dangle(t,.6)
    elif j=='move':
        w=ease((u-.05)/.7);a=V((.40,.34,.76))
        if w>=1:c.stance(on,t=t,look=.1)
        else:c.stance({A:A0,B:B0,R:R0},{L:a.lerp(L0,w)+V((0,.06*sin(pi*w),.05*sin(pi*w)))},t=t,look=.0)
    elif j=='works':c.move(on,A,G,span(0,1,u*1.25),t=t,look=.4)
    elif j=='hate':c.stand(-1.35,t,lift=.30+.05*sin(9*t),slump=.25,look=.10)
    elif j=='fun':c.stance(on,t=t,look=.35+.15*sin(2.6*t),sway=1.5)
    elif j=='took':c.stance(on,t=t,look=.35-.75*ease(u*3),sway=1.2)
    elif j=='mat':watch(t)
    elif j=='ask':c.stand(-1.35,t,lift=.22*ease(u*4),look=.18)
    elif j=='no':c.stand(-1.35,t,lift=.22*(1-ease(u*3)),slump=.1,look=.15)
    elif j=='shut':c.stand(-1.35,t,slump=.75*ease(u*2.5),look=.05)
    elif j=='sit':c.sit(-1.45,t,look=.12)
    elif j=='help':c.stand(-1.35,t,lift=.75+.12*sin(8*t),look=.25)
    else:c.stand(-1.35,t,lift=.95,look=.22)
    return c.bake(f)
shots=[(0,'yell',(0,.3,1.66),5.0,.45,.0),(6,'guy',(.02,.3,1.72),3.7,-.55,.02),(12,'foot',(.16,.25,.98),2.7,.15,.05),
 (17,'annoy',(0,.3,2.00),3.0,1.0,.03),(21,'right',(.24,.25,1.02),2.2,.45,.02),(23,'move',(.10,.3,1.25),3.3,.75,.04),(28,'works',(.05,.3,2.05),3.8,.40,.0),
 (30,'hate',(0,1.35,1.24),3.1,-.15,.02),(36,'fun',(0,.3,1.86),4.5,-.45,.0),(44,'took',(0,.3,1.80),3.9,.35,.0),
 (49,'mat',(0,.9,1.35),5.2,.75,.03),(57,'ask',(0,1.35,1.15),4.1,.15,.03),(62,'no',(0,1.35,1.18),3.5,-.25,.03),(66,'shut',(0,1.35,1.10),3.9,.3,.03),(69,'sit',(0,1.75,.62),3.8,.45,.10),
 (71,'help',(0,1.35,1.28),4.6,-.2,.02),(76,'show',(0,1.35,1.30),4.0,.2,-.02)]
shoot(shots,'guy',pose,{'l':L0,'g':G,'a':A0,'b':B0},lambda at,d,a,v:(at,d-.4*v,a+.10*v),also=[starts[23]+.45,starts[47]+.15,starts[59]+.2,starts[65]+.15])
