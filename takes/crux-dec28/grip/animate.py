import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
SA=hold((.26,.093,1.30),1);SB=hold((-.26,.093,1.38),1);A0=hold((.28,.093,2.04),1);B0=hold((-.28,.093,2.12),1);G=hold((-.14,.093,2.62),1);hold((.26,.093,3.12),1);hold((-.20,.093,3.52),1)
FA=hold((.25,.05,.34),0);FB=hold((-.26,.05,.40),0);L0=hold((.26,.05,.82),0);R0=hold((-.27,.05,.92),0)
bpy.context.view_layer.update();c=Body(p);c.settle()
high={A:A0,B:B0,L:L0,R:R0};low={A:SA,B:SB,L:FA,R:FB}
def shake(at,t,amp=1,look=.25,sag=0):
    """Planted hands and feet, everything between them trembling."""
    foot=(at[L]+at[R])/2;hnd=(at[A]+at[B])/2;h=V((.35*foot.x+.35*hnd.x,.40+.03*sag,.5*(foot.z+.86)+.5*(hnd.z-.66)-.10*sag))
    h+=V((.011*sin(47*t),.006*sin(39*t),.007*sin(53*t)))*amp+V((.010*sin(2.3*t),0,.006*sin(2.8*t)))
    c.pose(h,at,{},lean=.10+.02*sin(41*t)*amp,twist=.03*sin(2.1*t)+.03*sin(37*t)*amp,gaze=look+.04*sin(2.4*t)+.03*sin(43*t)*amp,pitch=(.10,.10),yaw=.62,spread=.62)
def loose(t,u):
    """One hand peels off the hold, then slaps back on."""
    off=ease((t-starts[50]+.10)/.14)*(1-ease((t-starts[50]-.36)/.20))
    if off<=0:return c.stance(low,t=t,look=.15)
    c.stance({A:SA,L:FA,R:FB},{B:SB.lerp(SB+V((-.10,.12,-.10)),off)},t=t,look=.15,sway=1+off)
def pose(j,t,u,f):
    c.out(j in('honest','how'))
    if j in('crush','leave'):shake(high,t,1.2)
    elif j=='bolt':shake(high,t,.8,look=.4)
    elif j=='not':shake(high,t,1.0,sag=1.6*abs(sin(4.2*t)))
    elif j=='arms':shake(high,t,1.8,look=.05,sag=1)
    elif j=='three':shake(high,t,1.4,look=.4,sag=.6)
    elif j=='easy':c.stance(low,t=t,look=.25)
    elif j=='low':c.stance(low,t=t,look=.05)
    elif j=='soft1':c.stance(low,t=t,look=.2)
    elif j=='soft2':c.stance(low,t=t,look=.1,sway=1.4)
    elif j=='slip':loose(t,u)
    elif j=='all':c.stance(low,t=t,look=.25)
    elif j=='rest':shake(low,t,1.0*ease(u*2),look=.1)
    elif j=='scared':shake(high,t,1.6,look=-.35)
    elif j=='save':c.stance(high,t=t,look=.45,low=.10*ease(u*1.5))
    elif j=='hard':c.move(high,B,G,span(0,1,u*1.25),t=t,look=.42)
    elif j=='honest':c.stand(-1.35,t,look=.15)
    else:c.stand(-1.35,t,lift=.28,look=.12)
    return c.bake(f)
shots=[(0,'crush',(-.10,.25,2.06),2.7,-.50,.0),(4,'leave',(-.30,.2,2.16),2.0,-.30,.0),(9,'bolt',(-.26,.15,2.10),1.6,-1.15,.04),(14,'not',(0,.35,1.70),4.2,1.05,.02),
 (18,'arms',(0,.3,1.95),2.9,.45,.02),(25,'three',(0,.3,2.20),6.4,-.20,-.02),(29,'easy',(0,.3,.98),4.4,.55,.03),(34,'low',(0,.35,.98),4.6,1.05,.04),
 (37,'soft1',(-.05,.25,1.36),2.7,-.45,.05),(43,'soft2',(-.10,.25,1.36),2.4,.40,.05),(45,'slip',(-.12,.3,1.30),2.9,-.60,.05),
 (51,'all',(0,.3,1.20),3.4,.50,.03),(57,'rest',(0,.3,1.30),2.9,-.45,.03),(61,'scared',(0,.3,1.72),4.6,.95,.02),
 (66,'save',(0,.3,1.75),4.3,.40,.0),(70,'hard',(-.04,.3,2.12),4.0,-.40,.0),(74,'honest',(0,1.35,1.12),4.5,.2,.03),(77,'how',(0,1.35,1.30),2.9,-.18,.03)]
shoot(shots,'three',pose,{'sa':SA,'sb':SB,'a':A0,'b':B0,'g':G,'fa':FA,'fb':FB},lambda at,d,a,v:(at,d-.4*v,a+.08*v),also=[starts[50]+.10,starts[50]+.30,starts[42]+.2])
