import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
TOP=hold((0,.126,2.90),1,True);FA=TOP+V((.146,0,0));FB=TOP-V((.146,0,0))
A0=hold((.32,.093,2.36),1);B0=hold((-.32,.093,2.44),1);L0=hold((.25,.05,.95),0);R0=hold((-.26,.05,1.07),0);L1=hold((.23,.05,1.36),0);R1=hold((-.25,.05,1.46),0)
bpy.context.view_layer.update();c=Body(p);c.settle()
low={A:A0,B:B0,L:L0,R:R0};slap=Fall(c,{**low,A:FA});set_={A:FA,B:B0,L:L1,R:R1};top={**set_,B:FB};print('down',slap.down)
def reach(t):
    """t=0 is the slap."""
    if t>=0:slap.pose(t);return
    v=ease((t+.40)/.40);c.stance({B:B0,L:L0,R:R0},{A:A0.lerp(FA,v)+V((0,.14*sin(pi*v),0))},look=.35,t=4*t)
def pose(j,t,u,f):
    c.out(j=='told')
    if j=='slap':slap.pose(span(.07,.34,u))
    elif j=='fell':slap.pose(span(.08,slap.down-.02,u))
    elif j=='told':c.stand(-1.35,t,lift=ease((u-.05)*4),look=.25)
    elif j=='both':reach(span(-.42,-.02,u))
    elif j=='one':reach(span(.005,.20,u))
    elif j=='hope':slap.pose(span(.16,.44,u))
    elif j=='feet':
        at={**low,A:A0}
        if u<.5:c.move(at,L,L1,u*2,t=t)
        else:c.move({**at,L:L1},R,R1,u*2-1,t=t)
    elif j=='second':
        at={**low,L:L1,R:R1}
        if u<.45:c.move(at,A,FA,u/.45,t=t,look=.4)
        else:c.move(set_,B,FB,(u-.45)/.55,t=t,look=.4)
    elif j=='still':c.stance(top,t=t,look=.35)
    elif j=='party':
        w=ease(u*3);h=FB+V((-.42,.18,.06+.06*sin(9*t)));c.stance({k:v for k,v in top.items() if k!=B},{B:FB.lerp(h,w)+V((0,.05*sin(pi*w),0))},t=t,look=.1)
    elif j=='touch':reach(span(-.10,-.004,u))
    else:slap.pose(span(.01,.22,u))
    return c.bake(f)
shots=[(0,'slap',(0,.55,1.95),4.6,.95,.0),(8,'fell',(0,.75,1.25),6.2,1.0,.03),(12,'told',(0,1.35,1.12),5.0,.25,.04),
 (18,'both',(.02,.25,2.62),2.3,.55,-.02),(27,'one',(.08,.25,2.78),1.7,.95,-.05),(31,'hope',(0,.7,1.75),4.4,.45,.02),
 (38,'feet',(0,.25,1.28),2.6,.75,.10),(44,'second',(0,.35,2.2),4.2,.5,-.02),(49,'still',(0,.3,2.52),3.3,.35,.02),(52,'party',(-.05,.3,2.28),4.2,-.35,.0),
 (56,'touch',(.08,.2,2.82),1.5,.35,.0),(61,'end',(0,.55,1.95),5.0,.8,.0)]
shoot(shots,'second',pose,{'top':TOP,'fa':FA,'fb':FB},lambda at,d,a,v:(at+V((0,0,.06*v)),d-.35*v,a),also=[starts[44]+(starts[49]-starts[44])*k for k in (.22,.45,.72)]+[starts[38]+(starts[44]-starts[38])*k for k in (.25,.75)])
