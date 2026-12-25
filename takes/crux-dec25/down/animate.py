import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from climbing import GRAVITY,ballistic,center
panels(5,4);slate()
for o in p:
    if o.type=='LIGHT' and o.name in ('Skylight','Rim','Top strip'):o.location.z+=.7
    if o.name.startswith('Hold '):o.hide_render=True
    if o.name.startswith(('Hold 10','Hold 13','Hold 14','Hold 16')):o.hide_render=False
A,B='Grip.L','Grip.R';L,R=FEET;FLOOR=.04
def hold(pt,hand):
    o=next(o for o in p if o.name.startswith('Hold 02' if hand else 'Hold 03')).copy();s.collection.objects.link(o)
    o.location=pt-V((.024,.086,.081) if hand else (.005,.05,.047));o.hide_render=o.hide_viewport=False;return pt
# Rungs for each limb, top first.
hands={A:[hold(V((.29,.093,z)),1) for z in (3.02,2.60,2.16)],B:[hold(V((-.30,.093,z)),1) for z in (3.06,2.68,2.24)]}
feet={L:[hold(V((.25,.05,z)),0) for z in (1.52,1.09,.66)],R:[hold(V((-.26,.05,z)),0) for z in (1.60,1.17,.74)]}
rung={**hands,**feet}
bpy.context.view_layer.update();c=Pip(p)

def stance(con,free=None,look=.2,sway=1,t=0):
    every={**con,**(free or {})};foot=(every[L]+every[R])/2;hand=(every[A]+every[B])/2
    h=V((.35*foot.x+.35*hand.x,.40,.5*(foot.z+.86)+.5*(hand.z-.66)))+V((.010*sin(2.3*t),.008*sin(3.1*t),.007*sin(2.8*t)))*sway
    h.z=max(min(h.z,min(every[L].z,every[R].z)+.95),max(every[A].z,every[B].z)-1.05)
    c.pose(h,con,free or {},lean=.10+.01*sin(3*t),twist=.02*sin(2.1*t),gaze=look+.04*sin(2.4*t),pitch=(.10,.10),yaw=.62,spread=.62);return h

order=[(L,1),(A,1),(R,1),(B,1),(L,2),(A,2),(R,2),(B,2)]
def climb(k,look=-.35,t=0):
    """k counts finished moves from the top; the fraction is the limb in motion."""
    k=max(0,min(len(order),k));n=min(int(k),len(order)-1);u=k-n;at={x:rung[x][0] for x in rung}
    for limb,lv in order[:n]:at[limb]=rung[limb][lv]
    limb,lv=order[n];v=ease((u-.12)/.76)
    if v<=0:return stance(at,look=look,t=t)
    if v>=1:at[limb]=rung[limb][lv];return stance(at,look=look,t=t)
    a=at.pop(limb);return stance(at,{limb:a.lerp(rung[limb][lv],v)+V((0,.13*sin(pi*v),0))},look=look,t=t)

class Fall:
    """Let go of every hold at once: ballistic centre of mass, arms and legs drifting to a landing shape."""
    def __init__(self,level):
        self.at={x:rung[x][level] for x in rung};self.v=V((0,.95,.25));self.hips=stance(self.at,look=-.1,sway=0);bpy.context.view_layer.update();self.com=center(p).copy()
    def pose(self,t,flail=1):
        if t<=0:stance(self.at,look=-.1,t=4*t);return
        w=ease(t/.30);a=ease(t/.16);free={}
        for i,sign in enumerate((1,-1)):
            hand=V((sign*(.56+.04*sin(9*t+i)),.10+.10*sin(7*t+2*i),.74-.20*i*flail+.07*sin(8*t+i)));foot=V((sign*(.19+.05*i),-.10+.16*i*flail,-.80+.13*i*flail))
            for name,rel in (((A,B)[i],hand),((L,R)[i],foot)):
                rest=self.at[name]-self.hips;free[name]=self.hips+rest.lerp(rel,a if name in (A,B) else w)+V((0,.06*sin(pi*min(1,t/.16)),0))
        c.pose(self.hips,{},free,lean=.10-.16*w,twist=.10*w*flail,gaze=.1-.45*w,pitch=(.10-.25*w,.10-.1*w),yaw=.55,spread=.45)
        c.fly(self.com,self.v,t)
    def sole(self,t):
        self.pose(t);return min(p[k].matrix_world.translation.z for k in FEET)
    def touchdown(self):
        t=.05
        while self.sole(t)>FLOOR+.05:t+=.004
        return t
high,low=Fall(0),Fall(2);TH,TL=high.touchdown(),low.touchdown();print('Touchdown',round(TH,3),round(TL,3))
FY=1.05  # Where the feet land, in front of the wall.
plant={L:V((.21,FY,FLOOR+.048)),R:V((-.21,FY+.03,FLOOR+.048))}
def land(q,roll=0,deep=1):
    """q seconds after touchdown: knees fold over planted shoes. roll 0..1 sits down and tips onto the back."""
    b=1-math.exp(-q/.085)*(1+q/.085);r=ease(roll);wob=.02*sin(9*q)*math.exp(-2.4*q)*(q>.2)
    h=V((0,FY+.02+.17*b,.93-(.34+.14*deep)*b+wob));lean=.12+.62*b*deep
    h=h.lerp(V((0,FY+.60,.23)),r);h.z+=.05*sin(pi*r);lean=lean*(1-r)-1.02*r
    free={};br=.006*sin(3*q)
    for i,sign in enumerate((1,-1)):
        up=h+V((sign*.42,-.18+.05*i,.52-.20*b));cross=h+V((sign*.17,-.74+.70*r,.24+.20*r))
        free[(A,B)[i]]=up.lerp(cross,ease(q/.5) if not roll else 1)+V((0,0,br))
    con=dict(plant)
    c.pose(h,con,free,lean=lean+br,twist=.02*sin(2.7*q),gaze=.15+.35*r,pitch=(0,0),yaw=.45,spread=.40)
    for i,k in enumerate('LR'):  # Knees point up while sitting back, not into the mat.
        foot=plant[FEET[i]];up=(h+foot)/2+V(((1-2*i)*.22,-.25,.9));p['Knee guide.'+k].location=p['Knee guide.'+k].location.lerp(up,r)
    bpy.context.view_layer.update()
# Settle the soles onto the mat.
land(.3);shoe=p['Climbing shoe'].evaluated_get(bpy.context.evaluated_depsgraph_get());gap=min((shoe.matrix_world@v.co).z for v in shoe.to_mesh().vertices)
top_=max((p['Cube'].matrix_world@V(v)).z for v in p['Cube'].bound_box);print('Sole gap',round(gap-top_,4))
for v in plant.values():v.z-=gap-top_+.006

span=lambda a,b,u:a+(b-a)*u
def pose(j,t,u,f):
    if j=='fall':high.pose(span(.10,.40,u))
    elif j=='high':high.pose(span(-.10,TH-.02,u) if u>0 else -.1)
    elif j=='top':stance({x:rung[x][0] for x in rung},look=.25,t=t)
    elif j=='knees':land(span(.0,.20,u))
    elif j=='thud':land(.02+.8*(t-7.20))
    elif j=='climb':climb(span(0,4.0,u),t=t)
    elif j=='lower':climb(span(4.0,7.0,u),t=t)
    elif j=='near':climb(span(7.0,8.6,u),t=t)
    elif j=='drop':low.pose(span(-.12,TL-.02,u),.3)
    elif j=='feet':land(span(0,.16,u),deep=.6)
    elif j=='bend':land(span(.05,.42,u),deep=.8)
    elif j=='roll':land(.45+.5*u,ease(u/.9))
    elif j=='extra':climb(span(0,8,u),t=t)
    elif j=='look':stance({x:rung[x][0] for x in rung},look=-.55,t=t)
    else:high.pose(span(-.05,.44,u))
    return c.bake(f)
shots=[(0,'fall',(0,.75,1.83),5.0,1.0,-.02),
 (2.11,'high',(0,.85,1.45),6.6,1.05,.03),
 (3.78,'top',(0,.3,2.39),4.6,.4,-.05),
 (6.04,'knees',(0,FY+.05,.42),2.3,.95,.05),
 (7.20,'thud',(0,FY,.72),3.5,.6,.05),
 (8.73,'climb',(0,.35,2.45),4.9,.7,.03),
 (10.69,'lower',(0,.35,1.62),5.0,.45,.03),
 (12.00,'near',(0,.4,1.04),5.2,.95,.03),
 (13.38,'drop',(0,.6,1.0),5.0,1.1,.03),
 (14.40,'feet',(0,FY+.02,.24),1.8,.9,.08),
 (15.64,'bend',(0,FY+.1,.6),3.1,1.15,.05),
 (16.46,'roll',(0,FY+.62,.55),4.9,1.15,.08),
 (17.53,'extra',(0,.35,1.75),5.6,.35,.03),
 (19.53,'look',(0,.3,2.35),4.4,.8,.10),
 (20.85,'send',(0,.8,1.85),5.6,.85,.0)]
shots=[(min(starts,key=lambda w:abs(w-a[0])),*a[1:]) for a in shots]
shoot(shots,'climb',pose,{'toe':rung[R][2],'mat':V((rung[R][2].x,rung[R][2].y+.1,FLOOR)),'htoe':rung[R][0],'hmat':V((rung[R][0].x,.15,FLOOR))},lambda at,d,a,v:(at-V((0,0,.43*v)),d,a),also=[a+(b-a)*(n+.5)/k for a,b,k,m in ((8.73,10.69,4,4),(10.69,12.0,3,3),(12.0,13.38,1.6,1),(17.53,19.53,8,8)) for n in range(m)])
