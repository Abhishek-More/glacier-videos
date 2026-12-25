import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
HA=[hold((.27,.093,z),1) for z in (2.16,2.60,3.02)];HB=[hold((-.28,.093,z),1) for z in (2.24,2.68,3.06)]
FL=[hold((.27,.05,z),0) for z in (.66,1.09,1.52)];FR=[hold((-.28,.05,z),0) for z in (.74,1.17,1.60)]
bpy.context.view_layer.update();c=Body(p);c.settle()
hands=[(HA[0],HB[0]),(HA[1],HB[0]),(HA[1],HB[1]),(HA[2],HB[1]),(HA[2],HB[2])]
under=lambda a,b:V((.35*(a.x+b.x),.37,max(a.z,b.z)-.99))
def campus(k,t):
    """k counts moves made with the arms alone."""
    k=max(0,min(4,k));n=min(int(k),3);u=k-n;(a0,b0),(a1,b1)=hands[n],hands[n+1];h=under(a0,b0).lerp(under(a1,b1),ease(u/.72));v=ease((u-.22)/.6)
    limb,old,new=(A,a0,a1) if n%2==0 else (B,b0,b1);at={A:a0,B:b0};free={}
    h+=V(((.05 if limb==A else -.05)*-sin(pi*ease(u)),.03*sin(pi*u),0))
    if v>=1:at[limb]=new
    elif v>0:at.pop(limb);free={limb:old.lerp(new,v)+V((0,.12*sin(pi*v),0))}
    c.hang(at,h,t,1,free,look=.35)
order=[(L,1),(A,1),(R,1),(B,1),(L,2),(A,2),(R,2),(B,2)];rung={A:HA,B:HB,L:FL,R:FR}
def climb(k,t,look=.25):
    k=max(0,min(8,k));n=min(int(k),7);at={x:rung[x][0] for x in rung}
    for limb,lv in order[:n]:at[limb]=rung[limb][lv]
    limb,lv=order[n];c.move(at,limb,rung[limb][lv],k-n,t=t,look=look)
MID={A:HA[1],B:HB[1],L:FL[1],R:FR[1]}
def pose(j,t,u,f):
    c.out(False)
    if j=='dangle':campus(span(.3,2.3,u),t)
    elif j=='wow':campus(span(2.3,3.3,u),t)
    elif j=='you':campus(span(3.3,4,u*1.2),t)
    elif j in('holds','left'):campus(2,t)
    elif j=='legs':campus(2,t)
    elif j=='toes':
        # From dangling to both shoes on.
        h0=under(HA[1],HB[1]);h1=V((0,.40,1.99));wl,wr=ease((u-.05)/.38),ease((u-.42)/.40);h=h0.lerp(h1,ease(u));at={A:HA[1],B:HB[1]};free={}
        for i,(k_,w) in enumerate(((L,wl),(R,wr))):
            loose=h+V(((1-2*i)*.13,.05+.06*sin(3.1*t+i)*(1-w),-.93))
            if w>=1:at[k_]=MID[k_]
            else:free[k_]=loose.lerp(MID[k_],w)+V((0,.10*sin(pi*w),.05*sin(pi*w)))
        c.pose(h,at,free,lean=.06,twist=.02*sin(2.1*t),gaze=-.25,pitch=(.10*wl+.46*(1-wl),.10*wr+.46*(1-wr)),yaw=.45,spread=.5)
    elif j=='push':
        at=dict(MID);c.stance(at,t=t,low=.26*(1-ease((u-.25)/.55)))
    elif j=='steer':climb(span(4,5.6,u),t,.35)
    elif j=='smooth':climb(span(3,8,u),t)
    else:
        w=ease((u-.05)*4);h=HA[1]+V((-.10,.30,-1.0));at={A:HA[1]};wave=h+V((-.50,.08,.95+.06*sin(8*t)))
        c.hang(at,under(HA[1],HB[1]).lerp(h,w),t,1,{B:HB[1].lerp(wave,w)+V((0,.08*sin(pi*w),0))},look=.05)
    return c.bake(f)
shots=[(0,'dangle',(0,.3,1.74),5.6,.75,.02),(9,'wow',(0,.35,1.98),4.4,-.5,-.10),(11,'you',(0,.3,2.75),2.9,.35,.02),
 (13,'holds',(.0,.3,1.10),2.7,.55,.06),(20,'legs',(0,.3,1.80),5.0,1.15,.03),(29,'left',(0,.3,.95),2.2,1.05,.05),
 (34,'toes',(0,.25,1.22),2.6,.70,.10),(39,'push',(0,.35,1.78),4.6,1.0,.03),(43,'steer',(0,.3,2.55),3.1,.55,.03),(48,'smooth',(0,.3,2.10),5.6,.45,.02),(53,'end',(-.1,.3,1.80),5.1,.4,.0)]
shoot(shots,'push',pose,{'f0':FL[1],'f1':FR[1],'g0':FL[0],'g1':FR[0]},lambda at,d,a,v:(at+V((0,0,.10*v)),d-.3*v,a-.15*v),
 also=[starts[0]+(starts[9]-starts[0])*(k-.3)/2 for k in (.7,1.5,2.05)]+[starts[9]+(starts[11]-starts[9])*k for k in (.25,.72)]+[starts[11]+(starts[13]-starts[11])*k for k in (.2,)]+[starts[43]+(starts[48]-starts[43])*k for k in (.3,.62)]+[starts[48]+(starts[53]-starts[48])*(k+.5)/5 for k in range(5)]+[starts[53]+.3])
