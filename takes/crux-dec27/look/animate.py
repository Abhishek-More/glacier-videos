import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
SA=hold((.24,.093,1.74),1);SB=hold((-.24,.093,1.80),1);H=[hold((.25,.093,2.04),1),hold((-.25,.093,2.24),1),hold((.24,.093,2.46),1),hold((-.10,.093,2.74),1)]
L0=hold((.25,.05,.96),0);R0=hold((-.26,.05,1.06),0)
bpy.context.view_layer.update();c=Body(p);c.settle();HOME=c.base.copy()
start={A:SA,B:SB,L:L0,R:R0};crossed={A:H[1],B:H[2],L:L0,R:R0}
WORDS=[starts[k] for k in (46,47,48,49)]
def climb(t):
    """Each hand lands as its side is called."""
    at=dict(start);prev=starts[44]
    for k,hit in enumerate(WORDS):
        limb=A if k%2==0 else B
        if t<hit:
            go=max(prev+.04,hit-.55);c.move(at,limb,H[k],max(0,(t-go)/(hit-go)),t=t,look=.38);return
        at[limb]=H[k];prev=hit
    c.stance(at,t=t,look=.38)
def tangle(t,panic=0):
    """The wrong hand on each hold."""
    b=sin(6*t)*panic;c.pose(V((.02+.02*sin(2.3*t)+.015*b,.43,1.74+.008*sin(3*t))),{A:H[1],B:H[2],L:L0},{R:V((-.36+.05*sin(5.3*t),.42+.10*sin(6.1*t),1.02+.07*sin(5.3*t+1)))},lean=.06,twist=.10*sin(2.1*t)+.05*b,gaze=.25+.22*sin(3.4*t)*panic,pitch=(.12,.10),yaw=.60,spread=.60)
def watch(t,point=0,y=1.25):
    """On the mat facing the wall, one arm up at the last hold."""
    b=sin(2.2*t);h=V((.02*b,y,.94+.005*sin(2.9*t)));w=ease(point);down=lambda g:h+V((g*.28,-.08,-.04+.012*b))
    c.pose(h,{L:V((.17,y,c.sole)),R:V((-.17,y+.03,c.sole))},{A:down(1),B:down(-1).lerp(h+V((-.24,-.36,.86+.02*sin(3*t))),w)+V((-.12,-.05,0))*sin(pi*w)},lean=.02,twist=.05*b,gaze=.42+.05*sin(1.9*t),pitch=(0,0),yaw=.35,spread=.35)
def pose(j,t,u,f):
    side={'last':-.0,'back':.95,'plan':.95}.get(j,0);c.base=HOME+V((side,0,0));c.out(False)
    if j in('cross','arms'):tangle(t,.4)
    elif j=='what':tangle(t,1)
    elif j=='looked':watch(t,y=1.10)
    elif j=='second':c.move(start,A,H[0],span(0,1,u*1.3),t=t,look=.35)
    elif j=='before':watch(t,point=(u-.35)*3,y=1.25)
    elif j=='last':watch(t,point=1,y=1.25)
    elif j=='back':watch(t,point=1,y=.95)
    elif j=='climb' or j=='climb2':climb(t)
    elif j in('nocross','calm'):c.stance({A:H[2],B:H[3],L:L0,R:R0},t=t,look=.3 if j=='nocross' else .1)
    elif j=='plan':watch(t,point=1,y=.95)
    else:tangle(t,1)
    return c.bake(f)
shots=[(0,'cross',(0,.28,1.98),3.7,-1.28,.36),(3,'arms',(0,.24,2.22),2.2,-1.32,.52),(8,'what',(0,.3,2.0),3.9,1.2,.25),
 (14,'looked',(0,.9,1.30),5.4,.80,.03),(22,'second',(0,.3,1.72),4.3,.5,.02),(26,'before',(0,1.0,1.42),5.2,.95,-.02),(30,'last',(-.05,.15,2.55),2.6,.25,-.10),
 (34,'back',(.33,.3,1.72),6.4,.10,.0),(44,'climb',(0,.3,2.0),4.4,.25,.0),(48,'climb2',(0,.3,2.12),3.8,.60,.03),(50,'nocross',(0,.3,2.30),3.2,.35,.0),(53,'calm',(0,.3,2.10),4.6,.75,.0),
 (55,'plan',(.33,.3,1.72),6.0,-.10,.0),(62,'hope',(0,.28,1.98),4.0,-1.2,.30)]
shoot(shots,'back',pose,{'sa':SA,'sb':SB,**{'h%d'%k:v for k,v in enumerate(H)}},lambda at,d,a,v:(at,d-.35*v,a),
 also=[starts[34]+.5,starts[34]+1.2]+[w-d for w in WORDS for d in (0,.25)])
