import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
A0=hold((.28,.093,2.04),1);B0=hold((-.28,.093,2.12),1);G=hold((-.36,.093,2.72),1)
L0=hold((.25,.05,.62),0);R0=hold((-.26,.05,.72),0);LH=hold((.27,.05,1.06),0);RH=hold((-.28,.05,1.16),0)
bpy.context.view_layer.update();c=Body(p);c.settle()
base={A:A0,B:B0,L:L0,R:R0};SHORT=G+V((-.01,.07,-.285));TALL=V((-.05,.36,1.555))
def strain(t):
    """Stretched as long as he goes, fingers bobbing just under the hold."""
    b=abs(sin(5.2*t));c.pose(TALL+V((0,0,-.012+.012*b)),{A:A0,L:L0,R:R0},{B:SHORT+V((.012*sin(7*t),0,-.030*(1-b)))},lean=.03,twist=-.06,gaze=.42,pitch=(.30,.30),yaw=.55,spread=.45)
def rock(t,step=1,over=1,up=1,reach=0):
    """High foot on, hips across it, then stand."""
    b=sin(2.3*t);w=ease(step);h=V((0,.43,1.47)).lerp(V((.12,.42,1.55)),ease(over)).lerp(V((.13,.36,1.86)),ease(up));h+=V((.008*b,0,.005*sin(3*t)))
    at={A:A0};free={}
    if w>=1:at[L]=LH
    elif w<=0:at[L]=L0
    else:free[L]=L0.lerp(LH,w)+V((0,.15*sin(pi*w),0))
    if up<=0:at[R]=R0
    else:free[R]=R0.lerp(h+V((-.30,.03,-.80)),ease(up*1.6))+V((0,.04*sin(pi*min(1,up)),0))
    r=ease(reach)
    if r<=0:at[B]=B0
    elif r>=1:at[B]=G
    else:free[B]=B0.lerp(G,r)+V((0,.13*sin(pi*r),0))
    c.pose(h,at,free,lean=.10,twist=.05*ease(over)+.02*b,gaze=.10+.32*max(ease(up),r),pitch=(.10,.18),yaw=.62,spread=.60)
def tall(t,u):
    """On the mat, one flat hand showing how short."""
    b=sin(2.2*t);w=ease(u*3);h=V((.02*b,-1.35,.93+.005*sin(2.9*t)));down=lambda g:h+V((g*.29,-.08,-.03+.01*b))
    c.pose(h,{L:V((.17,-1.35,c.sole)),R:V((-.17,-1.32,c.sole))},{A:down(1),B:down(-1).lerp(h+V((-.40,-.10,.52+.05*sin(6*t))),w)+V((-.10,-.06,0))*sin(pi*w)},lean=.03,twist=.05*b,gaze=.08+.04*sin(2.4*t),pitch=(0,0),yaw=.35,spread=.35)
def pose(j,t,u,f):
    c.out(j in('told','lazy'))
    if j in('miss','inches','maybe'):strain(t)
    elif j in('told','lazy'):tall(t,u if j=='told' else 1) if j=='told' else c.stand(-1.35,t,lift=0,slump=.15+.55*ease(u*2.5),look=-.10)
    elif j in('feet','down'):strain(t)
    elif j=='step':rock(t,step=(u-.12)/.62,over=0,up=0)
    elif j=='hips':rock(t,over=(u-.10)/.70,up=0)
    elif j=='stand':rock(t,up=(u-.06)/.72)
    elif j=='same':rock(t,reach=(u-.12)/.66)
    elif j=='got':rock(t,reach=1)
    else:rock(t,reach=1)
    return c.bake(f)
shots=[(0,'miss',(-.05,.3,1.95),4.4,-.60,.0),(4,'inches',(-.26,.2,2.54),1.9,-.35,.0),(7,'told',(0,1.35,1.18),4.5,.2,.03),
 (14,'maybe',(0,.3,1.75),5.4,.5,.0),(15,'feet',(0,.25,1.02),3.3,.5,.06),(20,'down',(0,.2,.93),2.6,.95,.08),
 (27,'step',(0,.25,1.14),3.0,.75,.05),(32,'hips',(.03,.3,1.46),3.5,.35,.03),(37,'stand',(.03,.3,1.58),4.2,.80,.02),
 (43,'same',(-.02,.3,2.12),3.6,.45,.0),(45,'got',(-.14,.3,2.40),2.8,-.40,-.02),(52,'height',(0,.3,1.90),5.0,.6,.0),(57,'lazy',(0,1.35,1.10),4.7,-.2,.04)]
shoot(shots,'stand',pose,{'goal':G,'short':SHORT,'lh':LH,'rh':RH,'l0':L0,'r0':R0},lambda at,d,a,v:(at+V((0,0,.22*v)),d-.15*v,a-.12*v),
 also=[starts[27]+.55,starts[32]+.5,starts[43]+.45])
