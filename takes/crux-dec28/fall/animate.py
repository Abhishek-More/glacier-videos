import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from mathutils import Quaternion as Q
A0=hold((.30,.093,2.22),1);B0=hold((-.30,.093,2.30),1);L0=hold((.25,.05,.86),0);R0=hold((-.26,.05,.98),0)
bpy.context.view_layer.update();c=Body(p);c.settle()
base={A:A0,B:B0,L:L0,R:R0}
class Drop(Fall):
    """arms: 'reach' puts straight arms down behind him, 'tuck' hugs the chest."""
    def __init__(self,arms,push):
        self.arms=arms;super().__init__(c,base,push)
    def pose(self,t,flail=1):
        w=ease(t/.26);free={};lean=.10-(.42 if self.arms=='reach' else .22)*w
        for i,g in enumerate((1,-1)):
            wave=.012*sin(23*t+i)
            rel=V((g*.34+wave,.30,.07+wave)) if self.arms=='reach' else Q(V((1,0,0)),lean)@V((g*.085,-.27+wave,.34))
            foot=V((g*.17,-.16-.03*i,-.84+.02*sin(9*t+i)))
            for name,r in ((HANDS[i],rel),(FEET[i],foot)):free[name]=self.hips+(self.at[name]-self.hips).lerp(r,w)+V((g*.10,.12,0))*sin(pi*w)*(name in HANDS)
        self.c.pose(self.hips,{},free,lean=lean,twist=.03*sin(7*t),gaze=.30*(1-w)-.30*w,pitch=(.10-.05*w,.10-.05*w),yaw=.45,spread=.42);self.c.fly(self.com,self.v,max(t,0))
bad=Drop('reach',(0,1.15,.1));good=Drop('tuck',(0,1.0,.1));print('down',bad.down,good.down)
Y0=1.0
def tuck(t,sink,back=0,wave=0):
    """Feet planted. sink: standing to sitting. back: sitting to lying with the feet up."""
    s_,b=sink,ease(back);q=.012*sin(3.1*t)
    if s_<.5:h=V((0,Y0+.10,.90)).lerp(V((0,Y0+.30,.52)),2*s_)
    else:h=V((0,Y0+.30,.52)).lerp(V((0,Y0+.52,.215)),2*s_-1)
    h=h.lerp(V((0,Y0+.66,.225)),b)+V((.5*q,0,.3*q));lean=(.10+.55*sin(pi*min(1,s_)))*(1-b)-1.32*b;turn=Q(V((1,0,0)),lean);free={};at={}
    for i,(k,l) in enumerate(zip(HANDS,FEET)):
        g=1-2*i;hug=turn@V((g*.085,-.27,.35));up=V((g*(.36+.04*sin(9*t+i)),.42,.58+.05*sin(11*t+2*i)));free[k]=h+hug.lerp(up,wave)+V((0,q,q))
        plant=V((g*.19,Y0-.02+.03*i,c.sole))
        if b<=0:at[l]=plant
        else:free[l]=plant.lerp(h+V((g*(.20+.03*sin(3.7*t+i)),-.26+.10*sin(4.3*t+2.6*i),.74+.04*sin(5*t+i))),b)
    c.pose(h,at,free,lean=lean,twist=.02*sin(2.3*t),gaze=.10-.45*b,pitch=(0,0),yaw=.40,spread=.45)
    for i,k in enumerate('LR'):
        g=1-2*i;p['Elbow guide.'+k].location=h+turn@V((g*.75,-.10,.18));p['Knee guide.'+k].location=(h+p[FEET[i]].location)/2+V((g*.15,-.35-.4*b,.8-.5*b))
    bpy.context.view_layer.update()
    if not at:c.motion={'flight':[list(center(p)),[0,0,0],0]}  # Resting on his back: no shoe or hand is planted.
def pose(j,t,u,f):
    c.out(j=='stick')
    if j=='reach':bad.pose(bad.down*span(.42,.80,u))
    elif j=='hands':bad.pose(bad.down*span(.60,.97,u))
    elif j=='dont':bad.pose(bad.down*span(.90,.99,u))
    elif j=='way':bad.pose(bad.down*span(.45,.97,u))
    elif j=='break':bad.pose(bad.down*span(.92,.995,u))
    elif j=='pull':good.pose(good.down*span(.0,.62,u))
    elif j=='hug':good.pose(good.down*span(.55,.80,u))
    elif j=='feet':good.pose(good.down*span(.70,.999,u))
    elif j=='bend':tuck(t,.5*ease(u*1.3))
    elif j=='sit':tuck(t,.5+.5*ease(u*1.4))
    elif j=='roll':tuck(t,1,(u-.08)*1.5)
    elif j in('yeah','turtle'):tuck(t,1,1,.35)
    elif j=='wrists':tuck(t,1,1,1)
    elif j=='do':tuck(t,1,(u-.02)*1.5)
    else:c.stand(-1.35,t,lift=1,look=.25)
    return c.bake(f)
shots=[(0,'reach',(0,.75,1.36),4.6,1.15,.02),(6,'hands',(0,.95,1.14),3.7,1.30,.06),(14,'dont',(0,1.0,1.20),4.5,.85,.06),(16,'way',(0,.85,1.44),4.6,-1.15,.03),(20,'break',(0,1.10,.84),2.5,1.40,.05),
 (24,'pull',(0,.70,1.68),4.6,1.10,.02),(28,'hug',(0,.80,1.56),3.5,.95,.03),(32,'feet',(0,.95,1.06),4.5,1.25,.05),
 (37,'bend',(0,1.15,.92),4.3,1.20,.05),(41,'sit',(0,1.30,.62),3.7,1.35,.07),(45,'roll',(0,1.78,.56),4.4,1.45,.08),
 (50,'yeah',(0,1.95,.52),4.7,1.10,.14),(54,'turtle',(0,2.00,.52),4.1,.70,.42),(57,'wrists',(0,2.00,.58),3.5,1.25,.22),
 (62,'do',(0,1.80,.54),4.6,1.30,.10),(66,'stick',(0,1.35,1.28),4.7,.12,.02)]
shoot(shots,'yeah',pose,{},lambda at,d,a,v:(at,d-.4*v,a-.2*v),also=[starts[45]+.35,starts[62]+.3])
