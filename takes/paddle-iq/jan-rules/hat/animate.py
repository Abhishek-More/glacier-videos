from pathlib import Path
from math import pi,sin,cos,exp
import sys,json,bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
name,mode=sys.argv[-2:];proof=mode=='proof';assert name==out.name
sys.path[:0]=[str(out.parents[3]/'blender'),str(out.parent)]
from pickleball import V,Q,X,Y,Z,Flight,Shot,ease,check_take,_key,_swing,_OFF,_READY,DT
from paddle_court import court
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,ball,player=court();fps=s.render.fps;assert fps==24
import props
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):obj.scale.z=2.2;obj.location.z*=2.2

# Time zero is your volley. LINE is the back edge of the kitchen line; a shoe reaches .21 ahead of its pivot.
LINE=2.134;AX=2.1;OY=2.55;HOME=V((AX,OY,0))
a=player(HOME);d=player((4.75,3.0,0));B=V((2.7,-4.1,0));b=player(B,pi,rival=True);NEAR=V((2.75,-2.55,0))
props.band(a);props.shirt(d);cap=props.cap()
# Your opponent drives a floating ball at you; solve his launch backwards from your paddle.
T=.62;C=a.contact('volley');P=b.contact('drive');v=(C-P)/T-Z*4.905*T
for _ in range(12):
    feed=a.flight('volley',v);v=v+(feed.at(-T)[0]-P)/T
assert (feed.at(-T)[0]-P).length<.001
hit=Shot(a,'volley',(4.6,-11,-.2),(-25,0,0),incoming=feed)
def bounces(flight,n):
    r=[];k=1
    while len(r)<n:
        if flight.at((k-1)*DT)[1].z<0<flight.at(k*DT)[1].z:r.append((k*DT,flight.at(k*DT)[0]))
        k+=1
    return r
hops=bounces(hit.outgoing,5);IN=hops[0];REST=hops[4][0]
assert 0<IN[1].x<6.096 and -6.706<IN[1].y<-2.134,IN

# The legal one: a short ball lands in the kitchen, comes up, and you drop it back over.
def soft(start):
    fl=Flight(start,(-.35,3.6,5.8));at=bounces(fl,1)[0][0];z=a.contact('drop').z
    k=round(at/DT)+1
    while fl.at(k*DT)[0].z<z:k+=1;assert fl.at(k*DT)[1].z>0,'Ball never reaches the paddle'
    lo,hi=(k-1)*DT,k*DT
    for _ in range(30):
        m=(lo+hi)/2;lo,hi=(m,hi) if fl.at(m)[0].z<z else (lo,m)
    return fl,at,hi
start=V((3.0,-2.6,.7));fl,_,at=soft(start);gap=a.contact('drop')-fl.at(at)[0];lob,LB,LA=soft(start+V((gap.x,gap.y,0)))
drop=Shot(a,'drop',(.5,-4.3,3.5),incoming=lob,arrival=LA)
DOWN=bounces(drop.outgoing,3);land=lob.at(LB)[0]
assert 0<land.y<LINE-.1 and DOWN[0][1].y<0,(land,DOWN[0])
print('Winner',IN,'legal bounce',LB-LA,land,'then',DOWN[0],flush=True)

# A rulebook for his free hand.
def emit(label,rgb):
    m=bpy.data.materials.new(label);m.use_nodes=True;n=m.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*rgb,1)
    m.node_tree.links.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0]);return m
def slab(label,x,y,z,m,at):
    me=bpy.data.meshes.new(label);me.from_pydata([(i*x/2,j*y/2,k*z/2) for i in (-1,1) for j in (-1,1) for k in (-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    me.materials.append(m);o=bpy.data.objects.new(label,me);s.collection.objects.link(o);o.parent=b.objects['Grip.R'];o.location=at;return o
M=bpy.data.materials;MID=V((0,-.03,.235));book=[slab('Book edge',.318,.046,.418,M['Graphite'],MID),slab('Book',.304,.052,.404,M['Lime'],MID),slab('Book spine',.03,.054,.404,M['Cobalt'],MID+V((-.137,0,0)))]
for txt,size,up in (('2027',.105,.105),('RULES',.075,.015),('11.A.1',.062,-.10)):
    c=bpy.data.curves.new(txt,'FONT');c.body=txt;c.size=size;c.align_x=c.align_y='CENTER';c.offset=.0022;c.materials.append(M['Graphite'])
    o=bpy.data.objects.new(txt,c);s.collection.objects.link(o);o.parent=b.objects['Grip.R'];o.rotation_euler.x=pi/2;o.location=MID+V((.014,-.0285,up));book.append(o)

eyes={p:[o for m in p.head[0].children if m.name.startswith('Face') for o in m.children if o.name.startswith('Eye')] for p in (a,b,d)}
assert all(len(e)==2 for e in eyes.values())
def blink(p,f,clock,phase):
    w=max(0,1-abs((clock+phase)%2.9-1.4)/.09)
    for o in eyes[p]:o.scale.z=1-.94*w;o.keyframe_insert(data_path='scale',frame=f)
def local(p,pt):return p.facing.inverted()@(V(pt)-p.origin)
def hand(p,f,world,w):
    """Take the free hand to a world point, limited to the arm, with the wrist on the elbow side of the glove."""
    o=p.objects;grip=o['Grip.R'];bones=o['Climber | rig'].pose.bones;wrist=o['Wrist.R'].location
    bpy.context.view_layer.update();goal=grip.location.lerp(local(p,world),w)-X*(.13*sin(pi*w));turn=Q();at=goal
    for _ in range(40):
        span=goal+turn@wrist-bones['upperarm_R'].head
        at=goal+span*(p.arm/span.length-1) if span.length>p.arm else goal
        _key(grip,f,at,turn);bpy.context.view_layer.update()
        aim=wrist.rotation_difference(bones['lowerarm_R'].head-at)
        if abs(aim.dot(turn))>.9998:break
        turn=turn.slerp(aim,.45)
FEET=[V((.27,0,0)),V((-.27,0,0))]

def volley(t,f,clock,watch,hard):
    """Load on the paddle side, drive through, then settle. hard=1 whips the head; hard=0 stays quiet."""
    load=ease((t+.6)/.42);drive=ease((t+.15)/.24);hold=1-ease((t-.12)/.6);calm=ease((t-1)/.8)
    q=max(0,t-.09);ring=ease(q/.14)*exp(-4.2*q)*sin(9*q);amp=.55+.45*hard
    hips=V((.035*load*(1-2*drive)*hold+.016*sin(2.1*clock),amp*(.06*load*(1-drive)-.12*drive*hold+.035*ring),
            .82-.055*load*(1-drive)*amp+.036*drive*hold-.028*ring+.02*calm+.008*sin(5*clock)))
    lean=.15+amp*(-.07*load*(1-drive)+.27*drive*hold-.10*ring)-.05*calm
    twist=amp*hold*(.24*load-.46*drive)+.02*sin(2.1*clock+.4)
    grip,rot=_swing('volley',t,hit.pace);after=ease((t-.05)/.4);sweep=hard*ease((t-.02)/.2)*(1-ease((t-.45)/.5))
    grip+=after*V((hips.x,hips.y,hips.z-.8))+sweep*V((.13,.03,-.17))+calm*V((.09,.13,-.27+.012*sin(5*clock-.6)))
    rot=rot@Q(Y,.75*calm+.35*sweep)
    free=V((-.27-.13*drive*hold-.06*load,-.32+.02*load+.25*drive*hold*hard,1.09+.09*load*hold))+V((hips.x,hips.y,hips.z-.82))
    free+=calm*V((.05,.2,-.33+.012*sin(5*clock)))+V((-.02,.05,-.06))*ring
    return a._bake(f,FEET,hips,twist,lean,grip,rot,free,amp*hold*(.12*load-.30*drive),'volley',t,watch)
def idle(p,t,f,clock,watch,grip=V(),free=V(),roll=0,spin=0,lean=0,turn=0,crouch=0,kind='ready'):
    k=clock*2.6+1.9*(a,d,b).index(p);w=sin(k)
    hips=V((.028*w,.01*cos(.7*k),.815+.011*cos(1.7*k)-crouch));up=hips-Z*.82
    return p._bake(f,FEET,hips,.05*w+turn,.14+lean,_READY+up+V((0,.012*cos(k),.016*sin(1.7*k+.5)))+grip,Q(Y,.55+.05*w+roll)@Q(Z,spin),
                   _OFF+up+V((0,-.012*sin(k+.8),.016*sin(1.7*k-.4)))+free,.04*w+.5*turn,kind,t,watch)

# The cap leaves when your head brakes. It keeps the head's speed; the loose rim tips it forward.
OFF=.07
def crown():
    bpy.context.view_layer.update();return props.worn(a,.004)
def whip(t):volley(t,1,0,hit.outgoing.at(max(t,0))[0] if t>=0 else feed.at(t)[0],1);return crown()
h=.012;p0,q0=whip(OFF-h);p2,q2=whip(OFF);lift=(p2-p0)/h;roll=(q2@q0.inverted());roll=V(roll.axis)*roll.angle/h
print('Head at release',[round(c,2) for c in p2],'moving',[round(c,2) for c in lift],'turning',[round(c,2) for c in roll],flush=True)
VERTS=np.array([tuple(v.co) for o in cap.children for v in o.data.vertices])
SPEED,TUMBLE=V((-.10,-.55,.90)),V((8,2,-.9))
def fall(speed,tumble,dt=1/2400,until=2.4):
    """Rigid cap: gravity, light drag, and damped floor contact with friction at every vertex. Unit mass."""
    mid=VERTS.mean(0);r=VERTS-mid;I=np.linalg.inv((r**2).sum()/len(r)*np.eye(3)-r.T@r/len(r))
    q=q2.copy();x=np.array(p2+q@V(mid));w=np.array(tumble);v=np.array(speed)+np.cross(w,np.array(q@V(mid)));states=[];touch=None
    for k in range(round(until/dt)+1):
        R=np.array(q.to_matrix());arms=r@R.T;z=arms[:,2]+x[2]
        if k%10==0:states.append((V(x-R@mid)+Z*max(0,.0008-z.min()),q.copy()))
        force=np.array([0,0,-9.81])-.22*np.linalg.norm(v)*v;torque=-.0035*w;low=z<0
        if low.any():
            touch=touch if touch is not None else k*dt;arm=arms[low];u=v+np.cross(w,arm)
            n=np.maximum(0,-2600*z[low]-11*u[:,2]);slide=u[:,:2];push=np.zeros_like(arm);push[:,2]=n
            push[:,:2]=-slide*(.62*n/np.maximum(np.linalg.norm(slide,axis=1),.03))[:,None]
            force+=push.sum(0);torque+=np.cross(arm,push).sum(0)
        v+=force*dt;Iw=R@I@R.T;w+=Iw@(torque-np.cross(w,np.linalg.solve(Iw,w)))*dt;x+=v*dt
        size=np.linalg.norm(w);q=(Q(V(w),size*dt)@q).normalized() if size>1e-9 else q
        if touch and k*dt>touch+.35 and np.linalg.norm(v)<.012 and size<.12:break
    return states,OFF+touch,OFF+len(states)*10*dt
trail,TOUCH,STILL=fall(SPEED,TUMBLE)
def loose(t):
    u=max(0,min((t-OFF)*240,len(trail)-1));k=min(int(u),len(trail)-2);(x,q),(y,r)=trail[k:k+2];return x.lerp(y,u-k),q.slerp(r,u-k)
LAID,TURN=loose(9)
print('Cap touches',round(TOUCH,3),'still',round(STILL,3),'at',[round(c,3) for c in LAID],'up',round((TURN@Z).z,2),'bill',[round(c,2) for c in TURN@-Y],flush=True)
low=[(LAID+TURN@V(p)) for p in VERTS];assert max(p.y for p in low)<LINE-.051-.05 and min(p.y for p in low)>.3 and abs(min(p.z for p in low))<.002
ON=LAID+Z*.06

def stretch(result,q,f):
    """Throw a late backhand across the body at the passing ball."""
    w=ease((q-.02)/.3)*(1-ease((q-.55)/.45))
    if w:
        o=b.objects;_key(o['Hips'],f,rotation=o['Hips'].rotation_quaternion.slerp(Q(Z,-.55)@Q(X,.3),w));bpy.context.view_layer.update()
        grip=o['Grip.L'].location.lerp(o['Hips'].location+V((-.36,-.5,.18)),w)
        span=grip+o['Wrist.L'].location-o['Climber | rig'].pose.bones['upperarm_L'].head
        if span.length>b.arm:grip+=span*(b.arm/span.length-1)
        _key(o['Grip.L'],f,grip);_key(b.paddle,f,rotation=b.paddle.rotation_quaternion.slerp(Q(Y,-1.75),w))
    return result
def rival(j,t,f,clock,watch):
    b.origin=B
    if j in PLAY:
        if t+T<=.62:return b.stroke('drive',t+T,f,watch=ball.location)
        if t<.95:return stretch(b.move((-.6,0),t-.36,f,watch=watch),t-.36,f)
        b.origin=B+b.facing@V((-.6,0,0));return idle(b,t,f,clock,watch)
    b.origin=NEAR
    if j in ('point','right','look'):
        point=ease((clock-12.3)/.4);hips=V((.016*sin(2.3*clock)-.02*point,-.055*point,.815+.009*sin(4.2*clock)-.02*point))
        shoulder=hips+V((.19,-.15,.47));aim=local(b,ON)-shoulder;aim.normalize();jab=.035*sin(8.5*clock)*point
        grip=(_READY+hips-Z*.82).lerp(shoulder+aim*(.49+jab),point);rot=Q(Y,.55).slerp(Z.rotation_difference(aim)@Q(Z,1.3),point)
        return b._bake(f,FEET,hips,-.22*point,.14+.07*point,grip,rot,_OFF+hips-Z*.82+point*V((-.13,.2,-.27)),-.3*point,'point',t,watch)
    if j=='book':
        w=ease((clock-23.3)/.5);tap=.016*sin(7*(clock-23.9))*exp(-1.6*max(0,clock-23.9))*(clock>23.9)
        return idle(b,t,f,clock,watch,V((.08,.14,-.24))*w,V((-.17,-.10+tap,-.03))*w,.7*w,0,0,.2*w)
    return idle(b,t,f,clock,watch)

PLAY={'volley','winner','swing','fly','when','off','drop','again'};LEGAL={'bounce','hitit'}
CAPPED={'hat','paddle','partner','tug','grip','again','bounce','hitit','safe'}
# Each shot: start on a word, then (seconds, clock) knots. The clock is physical time from the volley.
cuts=[(0,'hook',[(0,TOUCH+.70),(1.774,TOUCH+1.55)]),
      (1.774,'stare',[(1.774,2.1),(3.2,3.3)]),
      (3.2,'volley',[(3.2,-.5),(3.93,0),(4.243,.065)]),
      (4.243,'winner',[(4.243,.37),(5.043,.75)]),
      (5.043,'shoes',[(5.043,2.2),(7.13,3.9)]),
      (7.13,'capdown',[(7.13,2.6),(8.487,3.7)]),
      (8.487,'swing',[(8.487,-.52),(9.391,0),(9.809,.08)]),
      (9.809,'fly',[(9.809,.075),(11.05,TOUCH),(12.383,TOUCH+.95)]),
      (12.383,'point',[(12.383,2.5),(14.122,4)]),
      (14.122,'look',[(14.122,2.6),(15.861,4.2)]),
      (15.861,'right',[(15.861,3),(17.878,4.8)]),
      (17.878,'when',[(17.878,-.56),(18.62,0),(19.722,.065)]),
      (19.722,'hat',[(19.722,2.5),(21.252,3.8)]),
      (21.252,'paddle',[(21.252,2.5),(22.087,3.3)]),
      (22.087,'partner',[(22.087,2.5),(23.235,3.5)]),
      (23.235,'book',[(23.235,2.5),(25.67,4.5)]),
      (25.67,'off',[(25.67,.03),(27.026,.27)]),
      (27.026,'drop',[(27.026,TOUCH-.12),(27.55,TOUCH),(28.07,TOUCH+.26)]),
      (28.07,'tug',[(28.07,2.5),(30.087,4.4)]),
      (30.087,'grip',[(30.087,2.5),(30.957,3.3)]),
      (30.957,'again',[(30.957,-.5),(31.42,0),(32.626,.9)]),
      (32.626,'bounce',[(32.626,LB-LA-.27),(33.2,LB-LA),(33.878,-.16)]),
      (33.878,'hitit',[(33.878,LB-LA-.05),(34.3,0),(35.409,.62)]),
      (35.409,'safe',[(35.409,3),(37.1,4.5)])]
end=round((json.loads((out/'body.json').read_text())['duration']+.23)*fps)/fps

def motion(j,t,f,u):
    clock=(f-1)/fps;a.origin=HOME;legal=j in LEGAL
    if legal:shot=drop.sample(ball,t,f);path=shot['ball'];mine=next(iter(shot['players'].items()))
    else:path=(hit.outgoing.bake(ball,min(t,REST),f) if t>=0 else feed.bake(ball,t,f))
    see=ball.location.copy();on=j in CAPPED or t<=OFF;lift,tilt=.004,.34;gasp=0;man=NEAR+Z*1.45;ahead=V((AX-.2,-3,1.35))
    if legal:pass
    elif j in ('volley','swing','fly','when','off','drop','winner','hook','stare','shoes','capdown'):
        gone=ease((t-.3)/.35);mine=volley(t,f,clock,see.lerp(ON,gone),1);gasp=ease((t-.35)/.25)*(1-ease((t-3.2)/.5))
    elif j=='again':mine=volley(t,f,clock,see.lerp(ahead,ease((t-.6)/.4)),0)
    elif j in ('look','right','point','book'):
        up=ease((u-.42)/.2) if j=='look' else 0 if j=='right' else 1
        mine=idle(a,t,f,clock,ON.lerp(man,up),V((.0,.26,-.24)) if j=='right' else V((.09,.13,-.27)),V((.0,.17,-.3)),-.4 if j=='right' else .75,turn=.12*(1-up) if j=='look' else 0)
        gasp=.55*max(0,sin(24*clock))*(j=='look' and .66<u<.92)
    elif j=='hat':mine=idle(a,t,f,clock,HOME+V((-.7+1.0*ease((u-.3)/.3),-3,1.45)),V((.09,.13,-.27)),V((0,.17,-.3)),.75,turn=.10*sin(2.4*(u-.3)))
    elif j=='paddle':mine=idle(a,t,f,clock,HOME+V((.35,-1.1,.7)),V((.06,.03,-.17+.02*sin(5*clock))),V((0,.17,-.3)),.75+.12*sin(3*clock),.18*sin(4*clock))
    elif j=='partner':mine=idle(a,t,f,clock,HOME+V((1.6*ease((u-.25)/.35)-.2,-2,1.4)),V((.05,.1,-.27)),V((0,.17,-.3)),.75)
    elif j=='tug':mine=idle(a,t,f,clock,ahead,V((.1,.13,-.28)),V((-.04,.1,-.2)),.75,lean=.05*ease((u-.32)/.1)*(1-ease((u-.55)/.2)),crouch=.015*ease((u-.32)/.1)*(1-ease((u-.55)/.2)))
    elif j=='grip':
        # Loosen, roll the handle once, then clamp down.
        roll=.55*sin(2*pi*min(1,u/.55))*(1-ease((u-.4)/.15));firm=ease((u-.55)/.14)
        mine=idle(a,t,f,clock,HOME+V((.3,-1.4,1.0)),V((.14,-.04,-.03-.035*firm)),V((0,.14,-.26)),.12*sin(5*u)-.15*firm,roll)
    else:mine=idle(a,t,f,clock,ahead,V((.08,.12,-.24)),V((0,.17,-.3)),.7,turn=.05*sin(2*clock))
    bpy.context.view_layer.update()
    if j=='tug':
        # Reach for the bill, pull it down, hold, let go.
        reach=ease((u-.02)/.28)*(1-ease((u-.70)/.26));pull=ease((u-.34)/.13);lift=.030*(1-pull)+.004*pull;tilt=.47-.17*pull-.03*sin(pi*max(0,min(1,(u-.47)/.2)))
    elif j in ('grip','again','bounce','hitit','safe'):lift,tilt=.002,.30
    if on:
        props.wear(cap,a,f,lift,tilt)
        if j=='tug':hand(a,f,cap.location+cap.rotation_quaternion@V((-.20,-.235,-.035)),reach)
    else:
        x,q=loose(t);_key(cap,f,x,q)
        if j=='stare':
            # Pat the head where the cap used to be.
            h=a.head[0].matrix_world.translation;w=ease((u-.12)/.3);hand(a,f,h+V((-.19,-.08,.19+.02*sin(16*clock)*w)),w)
    props.bare(a,f,on)
    props.mouth(a,f,'open',gasp);props.mouth(d,f);yell=j=='point' and clock>12.9
    props.mouth(b,f,'open',.35+.6*max(0,sin(23*clock)) if yell else .5*max(0,sin(20*clock)) if j=='book' and 23.8<clock<25.4 else 0)
    other=rival(j,t,f,clock,ON if j in ('point','right') and (clock<13.4 or clock>14.1) else a.origin+Z*1.4 if j in ('point','look','book','right') else see)
    if j=='partner':
        d.origin=HOME+V((.70,.16,0));mate=idle(d,t,f,clock+.7,HOME+V((-.1-.4*ease((u-.2)/.3),-2.4,1.35)),V((.08,.12,-.25)),V(),.75)
        rig=a.objects['Climber | rig'];tip=rig.matrix_world@rig.pose.bones['upperarm_L'].head;hand(d,f,tip+V((.05,.085,.058)),1)
    else:d.origin=V((8.6,-9,0));mate=idle(d,t,f,clock,HOME)
    if j not in ('stare','tug'):hand(a,f,HOME,0)
    if j!='partner':hand(d,f,HOME,0)
    if j=='book':_key(b.objects['Grip.R'],f,rotation=Q())
    else:hand(b,f,HOME,0)
    for o in book:o.hide_render=o.hide_viewport=j!='book';o.keyframe_insert(data_path='hide_render',frame=f)
    for p,k in ((a,0),(b,.9),(d,1.7)):blink(p,f,clock,k)
    return {'players':dict([mine,other,mate]),'ball':path}

def camera(j,t,u,f):
    def look(at,axis,dist,lens=44):
        offset=V(axis).normalized()*dist;cam.location=V(at)+offset;cam.rotation_quaternion=(-offset).to_track_quat('-Z','Y');cam.data.lens=lens
    if j=='hook':look((2.24,1.84,.07),(.06,-1,.52),1.95,36)
    elif j=='stare':look((AX+.06,2.15,.48),(.55,-1,.40),2.45,24)
    elif j=='volley':look((AX+.1,2.25,1.02),(-.95,-1,.14),2.9)
    elif j=='winner':look((3.78,-3.9,.62),(.02,1,.2),4.9,36)
    elif j=='shoes':look((AX,2.36,.24),(-1,.12,.42),1.95)
    elif j=='capdown':look(LAID+V((0,.2,.12)),(.30,-1,.42),1.6)
    elif j=='swing':look((AX,2.3,1.18),(-1,-.12,.08),2.2)
    elif j=='fly':
        # The only moving camera: ride the cap down to the kitchen.
        x=loose(t)[0];e=ease((t-.06)/(TOUCH-.0));look(V((AX-.08,2.24,1.36)).lerp(V((x.x-.05,x.y+.17,LAID.z+.16)),e),(-.8,-1,.08+.36*e),2.35-.45*e,44-8*e)
    elif j=='point':look(NEAR+V((0,.42,.90)),(-1,.38,.07),3.3)
    elif j=='look':look((AX,2.45,1.2),(.32,-1,.06),2.15)
    elif j=='right':look((2.659,1.361,.649),(.221,.919,.326),2,30)
    elif j=='when':look((AX+.05,2.3,.82),(-.35,-1,.30),2.55,30)
    elif j=='hat':look((AX,2.4,1.40),(-.5,-1,.10),1.5)
    elif j=='paddle':look((AX+.31,2.17,.61),(.45,-1,.42),1.85)
    elif j=='partner':look((AX+.38,2.6,.92),(.1,-1,.08),3.4)
    elif j=='book':look(NEAR+V((.10,.2,1.12)),(.12,1,.04),2.1)
    elif j=='off':look((AX-.02,2.06,1.41),(-1,-.55,.05),1.75)
    elif j=='drop':look(loose(TOUCH)[0]+V((.08,-.0,.10)),(-.62,-1,.24),1.4,35)
    elif j=='tug':look((AX,2.4,1.27),(.48,-1,.05),1.9)
    elif j=='grip':look((AX+.27,2.14,1.0),(.6,-1,.9),1.1)
    elif j=='again':look((AX,2.2,.72),(-.4,-1,.20),3.9)
    elif j=='bounce':look(land+V((-.12,.12,.36)),(.9,-.8,.22),2.0)
    elif j=='hitit':look((AX+.1,2.12,.80),(-1,-.6,.13),3.1)
    else:look((AX,2.45,1.02),(.35,-1,.06),2.8)
    for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
    cam.data.keyframe_insert(data_path='lens',frame=f)
def screen(pt):
    x,y,z=world_to_camera_view(s,cam,V(pt));return [round(1080*x),round(1920*(1-y))]
def toes():
    dg=bpy.context.evaluated_depsgraph_get();return min((e.matrix_world@v.co).y for n in ('Climbing shoe','Climbing shoe.001') for e in [a.objects[n].evaluated_get(dg)] for v in e.data.vertices)

s.frame_start=1;s.frame_end=round(end*fps);rows=[];samples=[]
for (start,j,knots),stop in zip(cuts,[c[0] for c in cuts[1:]]+[end]):
    i0=round(start*fps);count=round(stop*fps)-i0;s.timeline_markers.new(j,frame=i0+1)
    keys={round(at*fps)-i0:t for at,t in knots};keys[count-1]=keys.pop(max(keys))
    ids=sorted({0,count//2,count-1}|{k for k,t in keys.items() if t in (0,TOUCH)})
    for i in (ids if proof else range(count)):
        lo=max(k for k in keys if k<=i);hi=min(k for k in keys if k>=i);u=i/(count-1);f=i+i0+1
        t=keys[i] if i in keys else keys[lo]+(keys[hi]-keys[lo])*(i-lo)/(hi-lo)
        m=motion(j,t,f,u);camera(j,t,u,f);s.frame_set(f)
        rows.append(dict(frame=f,cut=f if proof else j,shot=j,u=u,t=t,motion=m,ball=screen(ball.location),cap=screen(cap.location)))
        if j=='right':
            tip=b.paddle.matrix_world@V((0,0,.40));goal=LAID+Z*.26;rows[-1]['arrow']=[screen(tip.lerp(goal,k)) for k in (.06,.90)]
        if j=='winner':
            rows[-1]['size']=round(1920*.074*cam.data.lens/36/(ball.location-cam.location).length)
            rows[-1]['trail']=[screen(hit.outgoing.at(t-.011*k)[0]) for k in range(9)]
        if i in ids:samples.append(f-1);assert toes()>LINE+.05,(j,toes())
assert proof or len(rows)==s.frame_end
check_take(s,rows);print('Checked',name,len(rows),flush=True)
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
(out/'events.json').write_text(json.dumps(dict(hit=0,bounce=IN[0],cap=TOUCH,legal=LB-LA)))
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
render_poses()
