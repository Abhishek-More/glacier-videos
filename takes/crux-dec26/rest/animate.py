import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
A0=hold((.30,.093,2.22),1);B0=hold((-.30,.093,2.30),1);L0=hold((.25,.05,.82),0);R0=hold((-.26,.05,.94),0);G=hold((-.12,.093,2.74),1)
bpy.context.view_layer.update();c=Body(p);c.settle()
base={A:A0,B:B0,L:L0,R:R0};SHORT=G+V((-.02,.06,-.10));miss=Fall(c,{**base,B:SHORT},(0,1.0,.15));print('down',miss.down)
def reach(t,stick=False):
    """t=0: fingers arrive. A miss lets go of everything there."""
    if t>=0:
        if stick:c.stance({**base,B:G},t=t,look=.4)
        else:miss.pose(t)
        return
    if t<=-.55:c.stance(base,t=t,look=.4,low=.10*ease((t+1.1)/.4)*(1-ease((t+.70)/.15)));return
    v=ease((t+.55)/.55);c.stance({A:A0,L:L0,R:R0},{B:B0.lerp(G if stick else SHORT,v)+V((0,.13*sin(pi*v),0))},look=.4,t=t)
def pose(j,t,u,f):
    c.out(j in('weak','tired','thirty','sit','end'))
    if j=='fall':miss.pose(span(.08,.42,u))
    elif j=='back':reach(span(-1.7,-.60,u))
    elif j=='again':
        q=t-starts[9]-.45
        if q<miss.down:reach(q)
        else:c.land(q-miss.down+.001)
    elif j=='move':reach(span(-.40,.16,u))
    elif j=='spot':reach(span(-.35,.20,u))
    elif j=='damn':reach(span(-.35,.34,u))
    elif j=='weak':c.stand(-1.35,t,slump=.35+.25*ease(u),look=.1)
    elif j=='tired':c.stand(-1.35,t,slump=.8,look=.05)
    elif j=='thirty':c.stand(-1.35,t,slump=.8-.7*ease((u-.55)*3),look=.05+.15*ease((u-.55)*3))
    elif j in('sit','end'):c.sit(-1.45,t,look=.10 if j=='sit' else .22)
    elif j=='try':reach(span(-1.15,.06,u),True)
    else:reach(.06+t-starts[55],True)
    return c.bake(f)
shots=[(0,'fall',(0,.65,1.55),4.9,.95,.0),(3,'back',(0,.35,1.62),4.4,.45,.03),(9,'again',(0,.8,1.15),6.0,1.1,.04),
 (14,'move',(-.05,.3,2.42),2.7,-.35,.14),(16,'spot',(-.05,.35,2.32),3.0,-1.0,.02),(18,'damn',(0,.6,1.7),4.6,1.2,.02),
 (21,'weak',(0,1.35,.98),4.4,.35,.03),(26,'tired',(0,1.35,1.32),2.5,-.25,.03),(31,'thirty',(0,1.35,1.12),4.9,.1,.03),
 (39,'sit',(0,1.75,.62),3.8,.55,.10),(50,'try',(0,.35,1.75),4.6,.6,.02),(55,'stick',(-.05,.3,2.25),3.2,-.4,.0),(58,'end',(0,1.8,.62),2.9,.15,.06)]
def proofs():
    a,b=starts[9],starts[14];return [a+.2,a+.45+.12,a+.45+miss.down+.05]+[starts[50]+(starts[55]-starts[50])*.8]
shoot(shots,'sit',pose,{'goal':G},lambda at,d,a,v:(at,d-.3*v,a-.25*v),also=proofs())
