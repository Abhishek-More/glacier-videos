import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from mathutils import Quaternion as Q
X,Y=V((1,0,0)),V((0,1,0))
# His left is +x and his right is -x. No hold moves at any point in the video.
A0=hold((.36,.093,2.16),1);B0=hold((-.36,.093,2.16),1);G=hold((-.64,.093,2.95),1)
low={L:hold((.20,.05,.50),0),R:hold((-.22,.05,.52),0)};high={L:hold((.13,.05,.93),0),R:hold((-.29,.05,.96),0)}
bpy.context.view_layer.update();c=Body(p);S=starts;W=lambda b:rig.matrix_world@c.bones[b].head
ARM=c.bones['upperarm_L'].length+c.bones['lowerarm_L'].length+p['Wrist.L'].location.length;LEG=c.bones['thigh_L'].length+c.bones['calf_L'].length
c.pose(V((0,.4,1.4)),{},{A:A0,B:B0,**low});SH=W('upperarm_L')-V((0,.4,1.4));HJ=W('thigh_L')-V((0,.4,1.4))
ANK=(Q(Z,.6)@Q(X,0)).inverted()@(p['Toe edge.L'].matrix_world.translation-low[L]);ANK.x=0  # Toe to ankle, foot flat.
side=lambda v,i:V(((1-2*i)*v.x,v.y,v.z))
def ankle(foot,i,yaw,pitch):return foot+Q(Z,(1-2*i)*yaw)@Q(X,pitch)@ANK
def body(t,h,at,free=None,lean=.06,twist=0,roll=0,gaze=.2,turn=0,pitch=(.1,.1),yaw=.6,knee=(.85,-.18,.60),elbow=(.45,.25,-.5),sway=1,shake=0,tip=0):
    """at/free map limbs to points. A hand further away than his arm is long pulls the hips in, so planted arms end up straight.
    tip 0..1 lifts the heels until both legs are straight."""
    free=dict(free or {});every={**at,**free};lean+=.012*sin(3*t)*sway;twist+=.02*sin(2.1*t)*sway
    h=V(h)+V((.008*sin(2.3*t),.007*sin(3.1*t),.006*sin(2.8*t)))*sway+V((.007*sin(47*t),.004*sin(39*t),.007*sin(53*t)))*shake
    turned=Q(Z,twist)@Q(Y,roll)@Q(X,lean+.015*sin(41*t)*shake);pitch=list(pitch)
    flat=list(pitch)
    for n in range(40):
        for i,k in enumerate(HANDS):
            if k in at:
                d=at[k]-(h+turned@side(SH,i));h+=d.normalized()*max(0,d.length-.997*ARM)
        for i,k in enumerate(FEET):
            if tip and (n==9 or tip==1 and n%10==9):
                a,b=-.45,1.15;hip=h+turned@side(HJ,i)
                for _ in range(20):
                    m=(a+b)/2;a,b=(m,b) if (hip-ankle(every[k],i,yaw,m)).length>.996*LEG else (a,m)
                pitch[i]=span(flat[i],b,tip)
            if k in at and tip<1:
                d=ankle(at[k],i,yaw,pitch[i])-(h+turned@side(HJ,i));h+=d.normalized()*max(0,d.length-.985*LEG)
    for i,k in enumerate(HANDS):
        if k in free:sh=h+turned@side(SH,i);d=free[k]-sh;free[k]=sh+d.normalized()*min(d.length,.985*ARM)
    Climber.pose(c,h,at,free,lean=lean,twist=twist,gaze=gaze)
    p['Hips'].rotation_quaternion=turned;c.bones['neck'].rotation_quaternion=Q(Y,turn)@Q(X,-gaze-.03*sin(2.4*t)*sway-.03*sin(43*t)*shake)
    for i,k in enumerate(FEET):
        p[k].rotation_quaternion=Q(Z,(1-2*i)*yaw)@Q(X,pitch[i])@c.flat[i];g='LR'[i]
        p['Knee guide.'+g].location=(h+turned@side(HJ,i)+ankle(every[k],i,yaw,pitch[i]))/2+side(V(knee),i)
        p['Elbow guide.'+g].location=(h+turned@side(SH,i)+every[HANDS[i]])/2+side(V(elbow),i)
    bpy.context.view_layer.update()
    for _ in range(16):
        for k in 'LR':
            g=p['Grip.'+k];g.rotation_quaternion=g.rotation_quaternion.slerp((-p['Wrist.'+k].location).rotation_difference(g.matrix_world.translation-W('lowerarm_'+k)),.75)
        bpy.context.view_layer.update()
    assert min(W("calf_"+k).y for k in "LR")>.10,(t,"knee in the wall",[round(W("calf_"+k).y,3) for k in "LR"])
    for i,k in enumerate('LR'):
        for n,b in dict(s='upperarm_',e='lowerarm_',h='thigh_',k='calf_',a='foot_').items():PT[n+k][:]=W(b+k)
        PT['t'+k][:]=p[FEET[i]].matrix_world.translation
PT={**{n+k:V() for n in 'sehkat' for k in 'LR'},'A':A0,'B':B0,'G':G,'lL':low[L],'lR':low[R],'uL':high[L],'uR':high[R]}
ramp=lambda t,a,b:ease((t-a)/(b-a))
hands={A:A0,B:B0}
def pull(t,r,**k):
    """Arms bent, up on his toes with both legs straight. r 0..1 is how high the arms have hauled him."""
    body(t,(0,.36,1.445+.13*r),{**hands,**low},tip=1,**{**dict(lean=.08,gaze=.32,shake=1,knee=(.2,-.8,.1)),**k})
HANG=V((-.06,.80,1.24));DEEP=V((-.05,.70,1.15));TALL=V((-.40,.36,1.95))
def arc(a,b,w,out):return a.lerp(b,w)+V(out)*sin(pi*w)**.8
def lengthen(t,w):
    """From the top of the pull down onto long arms. The toes stay where they are."""
    h=V((0,.36,1.53)).lerp(HANG,w);body(t,h,{**hands,**low},lean=.08-.10*w,gaze=.30-.1*w,pitch=(.12,.12),tip=1-w,shake=1-w,knee=(.35,-.75,.2))
def step(t,a,b):
    """Left foot up, then the right, while both hands stay."""
    v=[ramp(t,a,a+.62*(b-a)*.8),ramp(t,a+.5*(b-a),b)];at=dict(hands);free={}
    for k,w in zip(FEET,v):
        if 0<w<1:free[k]=arc(low[k],high[k],w,(0,.17,.09))
        else:at[k]=high[k] if w>=1 else low[k]
    w=sum(v)/2;body(t,HANG.lerp(DEEP,w),at,free,lean=-.02+.04*w,gaze=span(-.45,-.2,w),pitch=[.12+.35*sin(pi*x) for x in v],sway=1.5)
def crouch(t,dip=0,**k):body(t,DEEP-Z*.05*dip,{**hands,**high},**{**dict(lean=.02,gaze=.15,sway=1.5),**k})
def stand(t,w,r=0,**k):
    """w is how far the legs have pushed him up, r carries the right hand to the next hold."""
    h=DEEP.lerp(TALL,w)+V((0,.24*sin(pi*w),0))
    at={A:A0,**high};free={}
    if 0<r<1:free[B]=arc(B0,G,r,(-.16,.20,.09))
    else:at[B]=G if r>=1 else B0
    body(t,h,at,free,**{**dict(lean=.02+.05*w,gaze=span(.15,.45,w),pitch=(.1+.65*w,.1),yaw=.6-.15*w,sway=1.2),**k})
READY=V((-.52,.55,1.52))
def ready(t,turn,twist=0,wave=1,up=0,**k):
    """Between moves: long left arm, right hand and right foot both free to go."""
    b=READY+Z*up+V((.02*sin(2.1*t),.02*sin(2.9*t),.035*sin(4.2*t)))*wave
    body(t,(.06,.72,1.34),{A:A0,**low},{B:b},twist=twist,turn=turn,pitch=(.12,.30+.18*sin(4.2*t+1)),sway=1.5,**k)
REACH=S[56]+.25,S[67]+.04
def pose(j,t,u,f):
    if j=='pull':pull(t,span(-.35,.90,ease((u+.15)/1.2)))
    elif j=='elbows':pull(t,.80+.10*sin(5*t),shake=1.4)
    elif j=='tired':w=ramp(t,S[9],S[10]+.25);pull(t,.9-.75*w+.12*sin(7*t)*w,shake=1.7,gaze=.32-.45*w)
    elif j in('feet','unused'):pull(t,.55+.40*sin(5.2*t),shake=.8)
    elif j=='straight':pull(t,.55+.45*sin(4.6*t),shake=.8)
    elif j=='nothing':pull(t,.60+.40*sin(7*t),shake=1.3,gaze=-.1)
    elif j=='strong':stand(t,span(.12,.85,.5-.5*cos(pi*ease(u*1.15))),turn=0)
    elif j=='weak':pull(t,.35+.35*sin(5*t),shake=2)
    elif j=='hang':lengthen(t,ramp(t,S[36]+.05,S[40]+.15))
    elif j=='step':step(t,S[42]+.02,S[46]+.42)
    elif j=='bent':crouch(t,ease(u*1.2))
    elif j=='load':w=ramp(t,S[55]-.05,S[56]);stand(t,.22*w) if w else crouch(t,1-ramp(t,S[53],S[55]-.05))
    elif j=='stand':stand(t,span(.12,.88,ease((u+.05)/1.05)),ramp(t,*REACH))
    elif j=='reach':stand(t,span(.80,1,ease(u*1.3)),ramp(t,*REACH))
    elif j=='take':stand(t,1,ramp(t,*REACH),gaze=.5)
    elif j=='next':w=ramp(t,S[71]-.1,S[72]+.1);ready(t,-.15,gaze=span(-.35,.45,w))
    else:ready(t,-1.12,-.75,gaze=.02,wave=1.4,up=.22*(j=='ask'))
    return c.bake(f)
SIDE=((0,.35,1.72),3.6,1.05,.03);LEGS=((0,.25,.95),2.95,1.22,.03)  # The wrong way and the right way share these two views.
shots=[(0,'pull',(0,.3,1.30),4.5,-.35,.0),(4,'elbows',(0,.25,2.05),2.3,.30,.0),(9,'tired',*SIDE),
 (11,'feet',(0,.12,.78),2.3,-.25,.06),(15,'straight',*LEGS),(20,'nothing',(0,.3,1.39),4.9,.40,.02),(25,'unused',(-.03,.12,.72),2.0,.85,.32),
 (28,'strong',(-.10,.25,1.32),2.9,.20,.03),(33,'weak',(-.08,.25,2.05),2.2,-.95,.02),
 (36,'hang',*SIDE),(42,'step',(0,.3,1.36),4.7,.45,.02),(47,'bent',*LEGS),(53,'load',(-.05,.2,1.10),2.5,-.40,.05),
 (56,'stand',(-.08,.3,1.50),4.8,-.35,.0),(62,'reach',(-.16,.3,2.22),3.3,.02,.0),(67,'take',(-.44,.2,2.72),2.0,-.60,.0),
 (68,'next',(-.05,.3,1.40),4.7,.30,.02),(73,'ask',(-.05,.40,1.95),2.7,-1.20,.03),(76,'choose',(-.08,.35,1.34),4.5,-1.15,.03)]
shoot(shots,'stand',pose,PT,lambda at,d,a,v:(at+Z*.28*v,d,a+.08*v),also=[S[10],S[40],S[43]+.1,S[44]+.1,S[45]+.1,S[60],S[66],S[67]+.1,S[80]])
