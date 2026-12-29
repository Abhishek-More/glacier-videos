import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from climbing import X,Y
from mathutils import Quaternion as Q
def foothold(pt,wide=1,off=(0,0,0),tall=1):
    """The small foothold from hold(), scaled. Narrow, the shoe clearly hangs over both sides. off is how far a glove sits out from its top."""
    before=set(p);hold(V(pt)-V(off),0);o=next(o for o in p if o not in before);o.scale=(wide,1,tall);return V(pt)
A0=hold((.27,.093,1.84),1);G=foothold((-.36,.128,2.68),1.15,(0,.075,.014),.85);B0=hold((-.46,.093,1.60),1);L0=foothold((.12,.052,.50),.72);R0=foothold((-.38,.05,.70))
bpy.context.view_layer.update();c=Body(p);LEG=c.bones['thigh_L'].length+c.bones['calf_L'].length;ARM=sum(c.bones[n+'_R'].length for n in('upperarm','lowerarm'))+p['Wrist.R'].location.length
toe=lambda yaw:V((sin(yaw),-cos(yaw),0))
def front():
    """The front of the left sole, measured from the pivot in the shoe's own frame."""
    c.stand(1.2,0);m=p[L].matrix_world;q=(m.to_quaternion()@c.flat[0].inverted()).inverted();o=p['Climbing shoe'].evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [(v.y,v.z) for v in (q@(o.matrix_world@v.co-m.translation) for v in o.to_mesh().vertices) if v.y<.08 and v.z<.03]
SOLE=front();rest=lambda heel:-.0055-min(y*sin(heel)+z*cos(heel) for y,z in SOLE)  # Pivot height that keeps the rubber on the hold.
L0=L0+Z*rest(.08)
FLAT=1.50;MID=L0+V((0,.024,-.008-rest(.08)))  # The arch sits here, with the shoe along the wall.
arch=lambda yaw=FLAT,tilt=0:MID+Q(toe(yaw).cross(Z),tilt)@(.155*toe(yaw))
def body(t,foot,yaw,pitch=.06,right=(R0,.95,.10),x=.02,y=.36,leg=.975,twist=0,lean=.08,roll=0,gaze=.3,turn=0,hand=B0,reach=1,pinned=True,sway=1,hz=None):
    """Stand on the left foot. leg is how straight that leg is; the hips follow from it. hand is where the right glove wants to go, cut short at arm's length."""
    h=V((x+.010*sin(2.3*t)*sway,y+.007*sin(3.1*t)*sway,foot.z+.95));leg+=.004*sin(2.8*t)*sway;free={}
    contacts={A:A0,L:foot,R:right[0]};goal=V(hand)
    if not pinned:free[L]=contacts.pop(L)
    shoes=((yaw,pitch),right[1:]);guide=dict(lean=lean,twist=twist,gaze=gaze)
    def put():
        now={**free};fixed=dict(contacts);(fixed if at_hold else now)[B]=goal
        Climber.pose(c,h,fixed,now,**guide)
        p['Hips'].rotation_quaternion=Q(Z,twist+.02*sin(2.1*t)*sway)@Q(Y,roll)@Q(X,lean+.01*sin(3*t)*sway)
        c.bones['neck'].rotation_quaternion=Q(Y,turn)@Q(X,-gaze-.03*sin(2.4*t)*sway)
        for i,(a,b) in enumerate(shoes):
            p[FEET[i]].rotation_quaternion=Q(Z,(1-2*i)*a)@Q(X,b)@c.flat[i]
            out=toe(a);p['Knee guide.'+'LR'[i]].location=h+V(((1-2*i)*out.x*.8,out.y*.7-.1,-.36))
        bpy.context.view_layer.update()
    at_hold=False
    if hz:h.z=hz+.007*sin(2.8*t)*sway
    for _ in range(0 if hz else 4):
        put();hip=rig.matrix_world@c.bones['thigh_L'].head;ank=p['Toe edge.L'].matrix_world.translation;flat=math.hypot(hip.x-ank.x,hip.y-ank.y)
        h.z+=ank.z+math.sqrt((leg*LEG)**2-flat**2)-hip.z
    put();sh=rig.matrix_world@c.bones['upperarm_R'].head;d=goal-sh;short=d.length>.985*ARM
    if short or reach<1:goal=sh+d.normalized()*min(d.length,.985*ARM)*reach
    at_hold=not short and reach==1 and hand in(G,B0);put();face=c.root.matrix_world.to_quaternion().inverted()
    for _ in range(16):
        for k in 'LR':
            g=p['Grip.'+k];elbow=rig.matrix_world@c.bones['lowerarm_'+k].head
            g.rotation_quaternion=g.rotation_quaternion.slerp((-p['Wrist.'+k].location).rotation_difference(face@(g.matrix_world.translation-elbow)),.75)
        bpy.context.view_layer.update()

SHORT=V((-.27,.16,3.0))  # He reaches this way until the hold is close enough.
def flat(t,yaw=FLAT,tilt=0,pinned=True,**k):
    """Arch on the hold: straight up on a flat foot."""
    return body(t,arch(yaw,tilt),yaw,tilt,pinned=pinned,**{**dict(leg=.935,lean=.12,y=.40,hand=SHORT,turn=-.35),**k})
def tip(t,yaw,heel=.08,turned=0,**k):
    """Tip on the hold. heel is the pitch of the shoe, turned swings the right hip to the wall."""
    low=heel<=.08
    return body(t,L0 if low else L0+Z*(rest(heel)-rest(.08)),yaw,heel,pinned=low,**{**dict(right=(R0,span(.95,-.80,turned),.10+.35*turned),leg=.945+.04*turned,lean=.10,twist=.85*turned,y=.38-.07*turned+.11*sin(pi*turned),roll=.20*turned,x=.02-.07*turned,turn=-.35-.2*turned,hand=SHORT),**k})
ramp=lambda t,a,b:ease((t-a)/(b-a))
def place(t,a,b,yaw=.5,**k):
    """The shoe comes off its arch and the tip goes on the same hold."""
    w=ramp(t,a,b)
    if w<=0:return flat(t,**k)
    if w>=1:return tip(t,yaw,**k)
    r=span(FLAT,yaw,ease(w*1.3));return body(t,arch(FLAT).lerp(L0,ease(w*1.25))+V((0,.10,.085))*sin(pi*w)**.8,r,.08*w+.10*sin(pi*w),pinned=False,leg=.935,lean=.12,y=.39,hand=SHORT,turn=-.35)
def step(t,a,b):
    """Eyes on the toe from a low, hanging stance until it is on the hold."""
    w=ramp(t,a,b);foot=V((.22,.36,.30)).lerp(L0,w)+V((0,.05,.07))*sin(pi*w);return foot,w
S=starts;PT=dict(l=L0.copy(),g=G+V((.05,.05,-.10)),**{k:V() for k in('glove','eye','hip','heel','a0','a1','t0','t1')},**{'h%d'%k:L0+Q(Z,.40+.2*k)@V((0,.33,.03)) for k in range(5)})
def marks(side):
    """Where the arch, the tip and the heel of the left shoe are, for the overlays."""
    m=p[L].matrix_world.translation;q=p[L].matrix_world.to_quaternion()@c.flat[0].inverted()
    for k,(e,y,z) in dict(a0=(.052,.095,.022),a1=(.052,.215,.024),t0=(.022,-.012,.018),t1=(.055,.07,.018),heel=(.02,.30,.05)).items():PT[k][:]=m+q@V((side*e,y,z))
    PT['glove'][:]=p['Glove.R'].matrix_world@(sum(map(V,p['Glove.R'].bound_box),V())/8);PT['eye'][:]=p['Look up'].matrix_world@(sum(map(V,p['Look up'].bound_box),V())/8);PT['hip'][:]=rig.matrix_world@c.bones['thigh_R'].head
def pose(j,t,u,f):
    strain=.012*sin(9*t);tick=sin(8.5*t)
    if j in('short','next','gap'):flat(t,leg=.93+strain,reach=.985+.012*sin(9*t+.5))
    elif j in('middle','arch'):flat(t,sway=1.6)
    elif j=='noturn':flat(t,FLAT+.035*tick,pinned=False,twist=.05*tick)
    elif j=='norise':flat(t,tilt=.045*max(0,tick),pinned=False)
    elif j=='place':place(t,S[35],S[43])
    elif j=='bigtoe':tip(t,.35,sway=1.6)
    elif j=='pivot':tip(t,.40+.80*ramp(t,S[54]-.15,S[54]+.45),sway=1.4)
    elif j=='hips':w=ramp(t,S[57],S[62]);tip(t,.40+.75*w,turned=w,sway=1.6)
    elif j=='heel':tip(t,1.15,.08+.60*ramp(t,S[66]-.05,S[68]+.25)+.02*sin(5*t)*(t>S[68]+.25),turned=1)
    elif j in('grow','take'):
        w=ramp(t,S[69],S[74]+.05);v=ramp(t,S[74]-.05,S[76]+.08);high=G+V((0,.09*(1-v)+.02*sin(pi*v),.02*sin(pi*v)-.05*(1-v)**2))
        tip(t,1.15,.08+.80*w,turned=1,sway=1.5,leg=.93+.058*w,x=-.05-.05*w,y=.32-.05*w,roll=.20+.08*w,hand=SHORT.lerp(high,ramp(t,S[72],S[74]+.02)) if v<1 else G);assert v<1 or B in c.motion,'the glove must land on the hold'
    elif j in('watch','set'):
        foot,w=step(t,S[77]+.1,S[84]);body(t,foot if w<1 else L0,.55,.08 if w>=1 else .08+.12*sin(pi*w),pinned=w>=1,hz=1.17,y=.52,lean=.30,gaze=-.75,turn=.55,sway=1.7)
    elif j=='stand':w=ramp(t,S[86],S[88]+.1);body(t,L0,.55,.08,leg=span(.72,.965,w),y=span(.52,.36,w),lean=span(.30,.08,w),gaze=span(-.75,.25,w),turn=.55*(1-w),sway=1.8)
    else:tip(t,1.15,.36+.30*sin(2*pi*(t-S[94]-.08)/.92+pi/2) if j=='updown' else .30+.22*sin(2*pi*(t-S[97])/1.0-.4),turned=1,hand=B0,leg=.95,sway=1.2)
    marks(-1 if j=='bigtoe' else 1);return c.bake(f)
shots=[(0,'short',(-.06,.3,1.49),5.1,-.30,.0),(5,'middle',(.13,.12,.62),1.55,.40,-.04),(11,'next',(-.16,.25,2.18),2.9,.30,.0),(16,'gap',(-.30,.15,2.58),1.45,-.40,-.05),
 (20,'arch',(.13,.12,.55),1.10,.08,.05),(26,'noturn',(.13,.10,.55),1.25,.95,.52),(30,'norise',(.12,.12,.55),1.20,-.05,.04),
 (35,'place',(.12,.12,.57),1.35,.50,.06),(45,'bigtoe',(.10,.12,.54),.95,-1.22,.05),(50,'pivot',(.10,.13,.56),1.30,.62,.42),(55,'hips',(-.05,.3,1.12),3.6,-.50,.35),
 (63,'heel',(.10,.12,.60),1.25,.42,.04),(69,'grow',(-.05,.3,1.52),5.35,.42,.0),(74,'take',(-.26,.15,2.55),1.8,.25,.10),
 (77,'watch',(.05,.35,1.07),4.35,1.10,.15),(81,'set',(.12,.22,.58),1.30,1.0,.25),(85,'stand',(0,.3,1.33),4.9,.95,.04),
 (89,'updown',(.04,.12,.58),1.10,.18,.04),(97,'right',(-.10,.2,.68),1.75,.55,.10)]
shoot(shots,'hips',pose,PT,lambda at,d,a,v:(at,d-.25*v,a+.12*v),
 also=[S[39],S[41],S[43],S[54],S[57]+.4,S[72],S[75],S[76],S[82],S[84],S[87],S[94]-.38,S[94]+.54,S[14],S[61]])
