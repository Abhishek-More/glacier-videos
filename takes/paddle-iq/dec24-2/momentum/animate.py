from pathlib import Path
from math import pi,sin,cos,exp,sqrt
import sys,json,bpy
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
name,mode=sys.argv[-2:];proof=mode=='proof';assert name==out.name
sys.path.insert(0,str(out.parents[3]/'blender'))
from pickleball import V,Q,X,Y,Z,Shot,ease,check_take,_key,_swing,_OFF,_READY,DT
from paddle_court import court
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,ball,player=court();fps=s.render.fps;assert fps==24
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):obj.scale.z=2.2;obj.location.z*=2.2

# Time zero is your volley. LINE is the back edge of the kitchen line; a shoe reaches .21 ahead of its pivot, .1 behind.
LINE=2.134;TOE=.207;AX=2.1;OY=2.55
a=player((AX,OY,0));B=V((2.7,-4.1,0));b=player(B,pi,rival=True);players=[a,b]
# Your opponent drives a floating ball at you; solve his launch backwards from your paddle.
T=.62;C=a.contact('volley');P=b.contact('drive');v=(C-P)/T-Z*4.905*T
for _ in range(12):
    feed=a.flight('volley',v);v=v+(feed.at(-T)[0]-P)/T
assert (feed.at(-T)[0]-P).length<.001
hit=Shot(a,'volley',(4.6,-11,-.2),(-25,0,0),incoming=feed)
bounces=[];prev=None;k=0
while len(bounces)<5:
    now=hit.outgoing.at(k*DT)
    if prev and prev[1].z<0<now[1].z:bounces.append((k*DT,now[0]))
    prev=now;k+=1
IN,DEAD=bounces[0],bounces[1];REST=bounces[4][0]
assert 0<IN[1].x<6.096 and -6.706<IN[1].y<-2.134,IN
print('Bounces',[(round(t,3),[round(c,2) for c in p]) for t,p in bounces],flush=True)

S1,S2=.5,1.24;assert S2>DEAD[0]
# (pivot side, lift, land, from, to): a lunge, then one step, two steps. World y.
STEPS={'R':[(-.36,-.06,2.93,2.68),(.80,S2,2.68,1.70)],'L':[(.10,S1,2.93,2.36)]}
SPREAD={'L':[.21,.15],'R':[-.21,-.17,-.18]}
def step(side,t):
    """Pivot y, height, heel-up pitch and x. Each plant is fixed; the heel peels around a fixed toe before lifting."""
    x=SPREAD[side][0];y=2.93;pitch=z=0
    for k,(lift,land,y0,y1) in enumerate(STEPS[side]):
        roll=.62*ease((t-lift+.2)/.2)
        if t<lift:
            pitch=roll;y=y0-TOE*(1-cos(pitch));z=TOE*sin(pitch);break
        u=min(1,(t-lift)/(land-lift));e=ease(u);p0=.62
        pitch=p0*(1-ease(u*1.35))-.16*sin(pi*u)**2*(u>.5)
        y=(y0-TOE*(1-cos(p0)))*(1-e)+y1*e;z=TOE*sin(p0)*(1-e)+.085*sin(pi*u)
        x+=(SPREAD[side][k+1]-x)*e
        if u<1:break
        pitch=z=0;y=y1
    return x,y,z,pitch
def support(t):
    """Toe and heel limits of the shoes that are down."""
    toes=[];heels=[]
    for side in 'LR':
        if any(lift<t<land for lift,land,_,_ in STEPS[side]):continue
        _,y,z,pitch=step(side,t);toes.append(y-TOE*cos(pitch) if z else y-.19);heels.append(y-TOE*cos(pitch) if z else y+.08)
    return min(toes),max(heels)
# Your weight is an inverted pendulum over those shoes: it can only be braked from inside them.
OMEGA=sqrt(9.81/.95);T0=-1.5
def drift(press):
    y,v=2.93,0.;path=[]
    for k in range(round((8-T0)/DT)):
        t=T0+k*DT;path.append(y);xi=y+v/OMEGA
        aim=2.84 if t<-.6 else 2.5 if t<S2 else 2.02
        lo,hi=support(t);p=max(lo,min(hi,press if -.6<=t<-.1 else xi+.9*(xi-aim)))
        v+=OMEGA**2*(y-p)*DT;y+=v*DT
    return path
def mass(path,t):
    k=(max(T0,min(7.9,t))-T0)/DT;i=int(k);return path[i]+(path[i+1]-path[i])*(k-i)
# How hard you push off the heels decides whether you can still stop. Pick the push that tips you slowly onto the second step.
lo,hi=2.84,3.01
for _ in range(40):
    mid=(lo+hi)/2;lo,hi=(lo,mid) if mass(drift(mid),S2)<1.98 else (mid,hi)
fall=drift(hi);print('Push',round(hi,3),'weight',[(t,round(mass(fall,t),2)) for t in (-.36,-.06,0,.1,.3,S1,.7,.8,1,S2,1.4,1.7,2.2,3)],flush=True)
assert abs(mass(fall,3)-2.02)<.08

def pulse(t,at,rate=7):
    q=t-at;return exp(-rate*q)*sin(9*q) if q>0 else 0
def face(p,talk,blink):
    n='' if p is a else '.001'
    o=s.objects['Mouth'+n];o.scale.z=.006+.02*talk;o.keyframe_insert(data_path='scale',frame=face.f)
    for e in (('Eye','Eye.001') if p is a else ('Eye.002','Eye.003')):
        o=s.objects[e];o.scale.z=1-.94*blink;o.keyframe_insert(data_path='scale',frame=face.f)
def pose(p,f,feet,hips,lean,twist,grip,rot,free,shoulder,kind,t,watch,pitch=(0,0)):
    result=p._bake(f,feet,hips,twist,lean,grip,rot,free,shoulder,kind,t,watch)
    for side,sign,h in zip('LR',(1,-1),pitch):_key(p.objects['Pivot.'+side],f,rotation=Q(Z,.16*sign)@Q(X,h))
    return result
def wave(t,rate,phase=0):return sin(rate*t+phase)

def bad(t,f,clock,watch):
    """Lunge at the volley, then get dragged over the line."""
    raw=[step(k,t) for k in 'LR'];feet=[V((x,y-OY,z)) for x,y,z,_ in raw]
    y=mass(fall,t);breath=.007*sin(5*clock)
    # Stand over the shoe that is down before the other one lifts.
    side=-.05*ease((t+.55)/.17)*0+.055*ease((t+.55)/.17)*(1-ease((t+.12)/.2))-.055*ease((t+.1)/.18)*(1-ease((t-.42)/.25))+.06*ease((t-.5)/.27)*(1-ease((t-S2+.1)/.35))
    over=ease((t+.4)/.4);wind=ease((t-.24)/.3)*(1-ease((t-1.75)/.7));still=ease((t-2)/.6)
    height=.82-.05*over-.05*ease((t-1.0)/.35)-.05*pulse(t,-.06)-.07*pulse(t,S1)-.12*pulse(t,S2,5)+.03*still+breath
    hips=V((side+.012*sin(2.1*clock),y-OY+.03*over,height))
    base=mass(fall,0)-OY+.03
    lean=.15+.2*over+.12*ease((t-.35)/.3)*(1-ease((t-S2-.1)/.5))-.18*ease((t-S2)/.7)-.07*pulse(t,S2,4)
    grip,rot=_swing('volley',t,hit.pace)
    grip+=V((side,0,0))*(1-exp(-(t*9)**2))+V((0,hips.y-base,0))
    after=ease((t-.15)/.4);grip.z+=after*(height-.77)
    grip+=wind*V((.2+.07*wave(t,8),.16+.12*wave(t,8,1.5),.16+.13*wave(t,8,.4)))+still*V((.09,.1,-.2))
    rot=rot@Q(Y,wind*(.45+.3*wave(t,8,.9))+.65*still)
    free=V((side-.18-.1*over,hips.y-.26,height+.29+.03*sin(3*clock)))
    free+=wind*V((-.3-.05*wave(t,9),.16+.18*wave(t,9,1.2),.12+.21*wave(t,9,2.8)))+still*V((-.03,.17,-.3))
    return pose(a,f,feet,hips,lean,.16*wind*wave(t,8),grip,rot,free,-.2*wind*wave(t,8,.5),'volley',t,watch,(raw[0][3],raw[1][3]))

def good(t,f,clock,watch):
    """Set a wide base behind the line, volley, settle over it."""
    l=ease((t+1.3)/.24);r=ease((t+.98)/.24);wide=(l+r)/2;breath=.008*sin(5*clock)
    feet=[V((.17+.17*l,0,.05*sin(pi*l))),V((-.17-.17*r,0,.05*sin(pi*r)))]
    calm=ease((t-1.5)/.8);drive=ease((t+.14)/.19);load=ease((t+.6)/.4)
    shift=-.05*ease((t+1.45)/.15)*(1-l)+.05*ease((t+1.08)/.1)*(1-r)
    settle=exp(-2.6*max(0,t))*sin(6.5*max(0,t))
    hips=V((shift+.02*load*(1-2*drive)*exp(-max(0,t)*3)+.014*sin(2.1*clock),.03*load-.075*drive*exp(-1.8*max(0,t))-.045*settle,
            .84-.085*wide-.02*load+.012*drive-.025*settle+.055*calm+breath))
    grip,rot=_swing('volley',t,hit.pace);after=ease((t-.12)/.5)
    grip+=after*V((0,hips.y,hips.z-.77))+calm*V((.09,.13,-.27))
    rot=rot@Q(Y,.75*calm)
    free=V((-.24-.08*wide*(1-calm),hips.y-.3,hips.z+.29+.02*sin(3*clock)))+calm*V((.0,.17,-.3))
    return pose(a,f,feet,hips,.15+.1*load*(1-calm)+.05*drive*exp(-2*max(0,t))-.07*calm,.07*load*(1-2*drive)*exp(-max(0,t)*3),grip,rot,free,.06*load*(1-2*drive)*exp(-max(0,t)*3),'volley',t,watch)

REACH=V((-.6,0,0));LATE=.36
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
def rival(t,f,clock,point,watch,present):
    """Drive the ball to you, reach late for the winner, then point at your shoe."""
    b.origin=B
    if present or t+T>.62:
        q=t-LATE
        if present:q=-1
        if q<.62:return stretch(b.move(REACH[:2],q,f,watch=watch),q,f)
    else:return b.stroke('drive',t+T,f,watch=ball.location)
    b.origin=B+b.facing@REACH;w=ease((q-.62)/.5);breath=.02*sin(4.2*clock)*w
    hips=V((.03*sin(2.3*clock)*w,-.05*point,.82+breath-.02*point))
    shoulder=hips+V((.19,-.15,.47));aim=b.facing.inverted()@(V((AX-.18,1.6,.1))-b.origin)-shoulder;aim.normalize()
    jab=.03*sin(9*clock)*point
    grip=_READY+hips-Z*.82;grip=grip.lerp(shoulder+aim*(.50+jab),point)
    rot=Q(Y,.55).slerp(Z.rotation_difference(aim)@Q(Z,1.3),point)
    free=_OFF+hips-Z*.82+point*V((-.17,.2,-.27))
    return stretch(b._bake(f,[V((.27,0,0)),V((-.27,0,0))],hips,-.22*point,.16+.06*point,grip,rot,free,-.3*point,'point',t,watch),q,f)

# Each shot: start on a word, then (seconds, volley time) knots.
cuts=[(0,'hook',[(0,S2+.03),(1.6,2.1)]),
      (1.6,'nobody',[(1.6,.2),(2.78,.85)]),
      (2.783,'toe',[(2.783,1.5),(4.591,2.75)]),
      (4.591,'ignore',[(4.591,1.07),(6.052,1.36)]),
      (6.052,'point',[(6.052,2.3),(7.304,3.5)]),
      (7.304,'foot',[(7.304,3),(8.557,4.2)]),
      (8.557,'rewind',[(8.557,1.5),(9.35,0),(9.67,-.58),(10.922,-.4)]),
      (10.922,'air',[(10.922,-.4),(11.76,0),(12.383,.14)]),
      (12.383,'perfect',[(12.383,.12),(13.983,.7)]),
      (13.983,'lunge',[(13.983,-.5),(14.75,0),(16.487,.6)]),
      (16.487,'steps',[(16.487,.2),(16.87,S1),(17.85,S2),(18.435,1.62)]),
      (18.435,'kitchen',[(18.435,1.3),(19.904,2.6)]),
      (19.904,'momentum',[(19.904,-.12),(20.38,0),(21.496,.72)]),
      (21.496,'cross',[(21.496,.62),(23.617,1.5)]),
      (23.617,'double',[(23.617,DEAD[0]-.42),(24.6,DEAD[0]),(25.183,DEAD[0]+.14)]),
      (25.183,'dead',[(25.183,DEAD[0]-.03),(25.61,S2),(26.374,1.72)]),
      (26.374,'again',[(26.374,-2.3),(27.478,-1.5)]),
      (27.478,'set',[(27.478,-1.46),(28.661,-.68)]),
      (28.661,'swing',[(28.661,-.5),(29.9,0),(30.47,.26)]),
      (30.47,'balance',[(30.47,.2),(31.722,1.3)]),
      (31.722,'stop',[(31.722,.7),(33.365,2.1)]),
      (33.365,'relax',[(33.365,1.7),(35.43,3.9)])]
end=round((json.loads((out/'body.json').read_text())['duration']+.23)*fps)/fps
steady={'again','set','swing','balance','stop','relax'}
def motion(j,t,f,clock):
    face.f=f;safe=j in steady;present=t<-T+.02
    if not present:
        # Hold the ball at the floor once it has stopped bouncing.
        flight,q=(hit.outgoing,min(t,REST)) if t>=0 else (feed,t);path=flight.bake(ball,q,f)
    toe=V((AX-.18,1.6,.05));w=ease((t-1.05)/.35) if not safe else ease((t-1.1)/.4)
    see=(hit.outgoing.at(min(t,REST))[0] if t>=0 else feed.at(max(t,-T+.02))[0])
    ahead=V((AX-.25,-3,1.25)) if safe else toe
    act=good if safe else bad
    act=act(t,f,clock,see.lerp(ahead,w))
    point={'point':ease((clock-6.1)/.75),'ignore':0}.get(j,1 if j in ('foot','toe') else 0)
    other=rival(t,f,clock,point,see.lerp(toe,ease((t-1)/.3)) if not safe else see,present)
    if present:
        hand=b.objects['Grip.R'];_key(ball,f,b.origin+b.facing@hand.location+Z*.093,Q());path=[ball.name,None,hand.name]
    gasp=ease((t-.2)/.2)*(1-ease((t-2.4)/.4)) if not safe else 0
    face(a,.75*gasp+.12*sin(7*clock)*gasp,max(0,1-abs((clock%2.7)-1.3)/.08))
    face(b,(.45+.4*sin(26*clock)) if j=='point' and clock>6.7 else 0,max(0,1-abs((clock%3.1)-.6)/.08))
    return {'players':dict([act,other]),'ball':path}

def camera(j,t,u,f):
    def look(at,axis,dist,lens=44):
        offset=V(axis).normalized()*dist;cam.location=V(at)+offset;cam.rotation_quaternion=(-offset).to_track_quat('-Z','Y');cam.data.lens=lens
    if j=='hook':look((1.98,1.25,.55),(-1.88,3.07,1.7),4.15,34)
    elif j=='nobody':look((3.76,-4.0,.55),(.06,1,.2),6,36)
    elif j=='toe':look((1.98,1.78,.14),(-1,.10,.5),2.0)
    elif j=='ignore':look((5.34,-5.97,.28),(2.06,-3.43,.2),4)
    elif j=='point':look((3.15,-3.75,.86),(-1,.55,.12),3.5)
    elif j=='foot':look((1.95,1.8,.13),(-.2,-1,.62),1.5)
    elif j=='rewind':look((2.1,2.33,.72),(-1,-.06,.18),4.2)
    elif j=='air':look((2.2,2.25,.86),(1,-.55,.12),3.3)
    elif j=='perfect':look(IN[1]+V((.1,-.2,.2)),(.3,-1,.36),2.7,34)
    elif j=='lunge':look((2.1,2.25,.84),(-.8,-1,.14),3.5)
    elif j=='steps':
        # The only moving camera: slide forward with the shoes over the line.
        look((2.05,2.5-.6*ease((u-.05)/.8),.2),(-1,-.12,.24),2.35)
    elif j=='kitchen':look((2.1,1.95,.66),(.55,-1,.42),3.6)
    elif j=='momentum':look((2.1,2.25,.86),(-1,-.2,.1),3.5)
    elif j=='cross':look((2.0,2.0,.2),(-.42,-1,.42),2.1)
    elif j=='double':look(DEAD[1]+V((.12,.1,.08)),(.26,-1,.33),1.9,34)
    elif j=='dead':look((1.95,1.77,.14),(-1,-.55,.3),1.95)
    elif j=='again':look((2.1,2.5,.74),(.35,-1,.2),3.6)
    elif j=='set':look((2.1,2.4,.12),(.12,-1,.6),2.1)
    elif j=='swing':look((2.1,2.2,.8),(-.8,-1,.14),3.4)
    elif j=='balance':look((2.1,2.4,.7),(.6,-1,.2),3.5)
    elif j=='stop':look((2.1,2.36,.12),(-.3,-1,.5),2.2)
    else:look((2.1,2.5,.74),(-.3,-1,.16),3.5)
    for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
    cam.data.keyframe_insert(data_path='lens',frame=f)
def screen(pt):
    x,y,z=world_to_camera_view(s,cam,V(pt));return [round(1080*x),round(1920*(1-y))]
def soles(f):
    dg=bpy.context.evaluated_depsgraph_get();r=[]
    for n,side in (('Climbing shoe','L'),('Climbing shoe.001','R')):
        e=a.objects[n].evaluated_get(dg);r.append([(e.matrix_world@v.co).y for v in e.data.vertices])
    return [(min(r_),max(r_)) for r_ in r]

s.frame_start=1;s.frame_end=round(end*fps);rows=[];samples=[]
for (start,j,knots),stop in zip(cuts,[c[0] for c in cuts[1:]]+[end]):
    i0=round(start*fps);count=round(stop*fps)-i0;s.timeline_markers.new(j,frame=i0+1)
    keys={round(at*fps)-i0:t for at,t in knots};keys[count-1]=keys.pop(max(keys))
    ids=sorted({0,count//2,count-1}|(set(keys) if not proof else {k for k,t in keys.items() if t==0}))
    for i in (ids if proof else range(count)):
        lo=max(k for k in keys if k<=i);hi=min(k for k in keys if k>=i);u=i/(count-1);f=i+i0+1
        t=keys[i] if i in keys else keys[lo]+(keys[hi]-keys[lo])*(i-lo)/(hi-lo)
        m=motion(j,t,f,(f-1)/fps);camera(j,t,u,f);s.frame_set(f)
        r=dict(frame=f,cut=f if proof else j,shot=j,u=u,t=t,motion=m,ball=screen(ball.location),
               toe=screen(a.objects['Pivot.R'].matrix_world@V((0,-.1,.09))),hips=screen(a.objects['Hips'].matrix_world.translation))
        if j=='hook':r['route']=[screen(hit.outgoing.at(IN[0]+(min(t,REST)-IN[0])*k/60)[0]) for k in range(61)]
        if j=='momentum':h=a.objects['Hips'].matrix_world.translation;r['drift']=[screen(h+V((-.3,-.12,.12))),screen(h+V((-.3,-.62,.12)))]
        rows.append(r)
        if i in ids:
            samples.append(f-1);y=soles(f)
            if j in steady:assert min(q[0] for q in y)>LINE+.05,(j,y)
            if j in ('hook','toe','foot','kitchen'):assert y[1][1]<LINE-.051 and y[1][0]>0,(j,y)
            if j in ('air','lunge') and t<=0:assert min(q[0] for q in y)>LINE,(j,y)
assert proof or len(rows)==s.frame_end
check_take(s,rows);print('Checked',name,len(rows),flush=True)
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
(out/'events.json').write_text(json.dumps(dict(hit=0,bounce=IN[0],dead=DEAD[0],one=S1,two=S2)))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
render_poses()
