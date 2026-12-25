from pathlib import Path
from math import pi,sin,cos,atan2,hypot
import sys,json,bpy
from mathutils import Matrix
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
name,mode=sys.argv[-2:];proof=mode=='proof';assert out.name==name
sys.path[:0]=[str(out.parents[3]/'blender'),str(out.parent)]
from pickleball import V,Q,X,Y,Z,RADIUS,Flight,Shot,ease,check_take,_key,_READY,_OFF
from paddle_court import court
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,ball,player=court();fps=s.render.fps;assert fps==24
import props
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):obj.scale.z=2.2;obj.location.z*=2.2
    if obj.name=='Apron':obj.scale.y=1.3

ends=[o for o in s.objects if o.name.startswith('Bleachers') and abs(o.location.y)>9]
# a is the wrong server, c should have served. You (b) receive on your right half, d waits at the kitchen.
a=player((1.55,7.35,0),rival=True);b=player((4.5,-7.2,0),pi);c=player((4.7,7.05,0),rival=True);d=player((1.7,-2.75,0),pi)
players=[a,b,c,d];props.band(b);props.shirt(d)

def aim(p,q,T,spin=V()):
    """World launch velocity that carries the ball from p to q in T seconds, before any bounce."""
    def end(v):
        z=Flight(p+Z*20,v,spin).at(T)[0];return z-Z*20
    v=(q-p)/T+Z*4.9*T
    for _ in range(20):
        miss=q-end(v)
        if miss.length<1e-6:break
        v+=Matrix([(end(v+e*.01)-end(v))/.01 for e in (X,Y,Z)]).transposed().inverted()@miss
    return v
def strike(p,kind,to,T,incoming=None,arrival=0,spin=(0,0,0)):
    turn=p.facing.inverted();w=p.facing@V(spin)
    return Shot(p,kind,turn@aim(p.contact(kind),V(to),T,w),spin,incoming=incoming,arrival=arrival)
def bounce_of(flight,start=0):
    k=round(start*2400)+1
    while not (flight.at(k/2400)[1].z>0>flight.at((k-1)/2400)[1].z):k+=1
    return k/2400
# The rally that matters: a legal diagonal serve, one bounce, your return.
serve=strike(a,'serve',(4.62,-5.35,RADIUS),1.5,spin=(20,0,0))
BOUNCE=bounce_of(serve.outgoing);LAND=serve.outgoing.at(BOUNCE)[0]
assert 3.048+.05<LAND.x<6.096 and -6.706<LAND.y<-2.134-.05,LAND
z=b.contact('drive').z;R=BOUNCE
while serve.outgoing.at(R)[0].z<z:R+=1/9600;assert serve.outgoing.at(R)[1].z>0
for _ in range(20):
    p0,v0,*_=serve.outgoing.at(R);R+=(z-p0.z)/v0.z
gap=serve.outgoing.at(R)[0]-b.contact('drive');b.origin+=V((gap.x,gap.y,0))
ret=strike(b,'drive',(2.5,5.2,RADIUS),1.15,serve.outgoing,R,(30,0,0))
IN=ret.outgoing.at(bounce_of(ret.outgoing))[0];assert 0<IN.x<6.096 and 2.134<IN.y<6.706,IN
back=dict(zip('abcd',[p.origin.copy() for p in players]));HIT=back['b']
net=dict(a=V((1.75,2.85,0)),b=V((4.1,-2.85,0)),c=V((4.55,2.85,0)),d=V((1.45,-2.85,0)));N=net['b']
print('serve',LAND,'at',BOUNCE,'return at',R,'you',HIT,'pace',serve.pace,ret.pace,'return lands',IN,flush=True)
# Late in the rally everybody is at the kitchen. STOP is the ball in the air when your hand goes up; AWAY is the one you stretch for.
a.origin=net['a'];c.origin=net['c'];start=a.contact('volley')
STOP=Flight(start,aim(start,N+V((.76,-.1,1.17)),.72,V((-9,0,0))),(-9,0,0));start=c.contact('volley');AWAY_T=.95
AWAY=Flight(start,aim(start,N+V((-1.66,.12,.86)),AWAY_T,V((-9,0,0))),(-9,0,0))
OUT=STOP.at(bounce_of(STOP))[0];assert OUT.x<6.096 and OUT.y>-6.706,OUT
print('stop ball lands',OUT,'at',bounce_of(STOP),flush=True)
# Six more shots: stroke, where you stand, where the ball comes from, flight time, target, flight time.
more=[('drop',(4.1,-5.5,0),(4.7,4.6,1.0),1.05,(3.2,1.5,RADIUS),1.2),
 ('dink',(4.35,-2.85,0),(4.7,2.4,.75),.9,(2.5,1.5,RADIUS),.95),
 ('volley',(3.8,-2.85,0),(2.0,2.9,1.1),.62,(1.4,4.8,RADIUS),.62),
 ('dink',(5.0,-2.85,0),(2.2,2.4,.75),1.0,(4.9,1.4,RADIUS),.9),
 ('volley',(4.5,-3.1,0),(4.6,4.2,1.1),.7,(4.6,5.6,RADIUS),.68),
 ('overhead',(4.2,-3.9,0),(3.2,3.6,1.0),1.5,(3.0,5.4,RADIUS),.62)]
extra=[]
for kind,at,src,T,to,T2 in more:
    b.origin=V(at);src=V(src);feed=Flight(src,aim(src,b.contact(kind),T,V()))
    extra.append((strike(b,kind,to,T2,feed,T),b.origin.copy()));print(kind,'pace',round(extra[-1][0].pace,2),flush=True)

cuts=[(0,'stop',[(0,.445),(1.739,.525)]),(1.739,'wide',[(1.739,.3),(2.922,.5)]),
 (2.922,'raise',[(2.922,.28),(4.104,.6),(5.148,1.2)]),(5.148,'guilty',[(5.148,-.56),(5.843,0),(6.643,.5)]),
 (6.643,'right',[(6.643,1.5),(7.93,1.8)]),(7.93,'lost',[(7.93,1.8),(9.391,2.1)]),
 (9.391,'rewind',[(9.391,1.15),(10.643,.42)]),(10.643,'serves',[(10.643,-.32),(10.94,0),(11.652,.66)]),
 (11.652,'return',[(11.652,R-.38),(12.07,R),(12.583,R+.42)]),
 *[(12.583+k*.3125,f'm{k+1}',[(12.583+k*.3125,-.12),(12.583+k*.3125+.125,0),(12.583+(k+1)*.3125,.15)]) for k in range(6)],
 (14.458,'reach',[(14.458,.42),(15.791,AWAY_T-.035)]),(15.791,'sly',[(15.791,.1),(16.835,.4)]),(16.835,'whose',[(16.835,.12),(18.504,.5)]),
 (18.504,'track',[(18.504,.62),(20.0,BOUNCE),(20.487,R-.15)]),(20.487,'intime',[(20.487,R-.168),(22.609,R-.055)]),
 (22.609,'contact',[(22.609,R-.055),(22.85,R),(23.25,R+.2),(24.0,R+.6)]),(24.0,'late',[(24.0,R+.6),(26.435,R+1.1)]),
 (26.435,'noscore',[(26.435,-1.9),(28.3,0),(28.452,.12)]),(28.452,'speak',[(28.452,.75),(28.95,1.35),(29.913,R-.13)]),
 (29.913,'replay',[(29.913,-3.3),(31.235,-2)]),(31.235,'check',[(31.235,-4),(33.113,-2.2)]),
 (33.113,'who',[(33.113,-4),(34.922,-2.2)]),(34.922,'sayso',[(34.922,-3.4),(37.148,-1.2)]),
 (37.148,'play',[(37.148,R-.36),(37.62,R),(38.4,R+.52)]),(38.4,'keep',[(38.4,-.42),(38.86,0),(39.47,.5)])]
end=round((json.loads((out/'body.json').read_text())['duration']+.23)*fps)/fps
NET={'stop','wide','raise','right','lost','rewind','reach','sly','whose'}

def idle(p,t,f,pose='',w=0,amp=1,turn=0):
    # Breath and weight shift run on film time, so slow motion never freezes a body.
    k=players.index(p);q=f/fps*2.7+1.9*k;sway=sin(q)*amp
    hips=V((.034*sway,.01*cos(.7*q)*amp,.82+(-.018+.014*cos(1.6*q))*amp));lean=.16
    grip=_READY+V((.034*sway,.016*cos(q)*amp,(-.018+.03*sin(1.6*q+.5))*amp))
    free=_OFF+V((.03*sway,-.014*sin(q+.8)*amp,(-.018+.026*sin(1.6*q-.4))*amp));roll=.55+.09*sway
    if pose=='shrug':grip+=V((.2,.03,.1))*w;free+=V((-.25,.02,.2))*w;roll+=.4*w
    if pose=='stand':hips.z+=.05*w;lean-=.09*w;grip+=V((.13,.12,-.17))*w;roll+=.75*w
    if pose=='slump':
        hips+=V((0,.06,-.035))*w;lean+=.36*w;roll+=1.75*w
        grip=grip.lerp(hips+V((.31,-.27,.03)),w);free=free.lerp(hips+V((-.31,-.29,.0)),w)
    if pose=='low':hips.z-=.05*w;lean+=.07*w;grip.z-=.06*w;free.z-=.06*w
    return p._bake(f,[V((.27,0,0)),V((-.27,0,0))],hips,.07*sway+.3*turn,lean,grip,Q(Y,roll),free,.05*sway+.24*turn,'ready',t,ball.location)
def cheer(p,t,f,hop=.09):
    """Both arms up over small ballistic hops: crouch, push, float, land."""
    v=(2*9.81*hop)**.5;air=2*v/9.81;floor=.5;w=t%(air+floor)
    if w<floor:lift=0;dip=-v*w+v*w*w/floor
    else:lift=max(0,v*(w-floor)-4.905*(w-floor)**2);dip=0
    q=sin(2*pi*t/(air+floor));hips=V((.018*q,0,.80+dip+lift));arms=.5*dip
    return p._bake(f,[V((.27,.03,lift)),V((-.27,-.05,lift))],hips,.09*q,.05,hips+V((.36+.03*q,-.15,.95+arms)),Q(Y,.22+.13*q),
        hips+V((-.40+.02*q,-.10,.90+.7*arms)),.07*q,'cheer',t,None)
def angles(p,pt):
    v=p.facing.inverted()@(V(pt)-p.origin)-p.objects['Climber | rig'].pose.bones['head'].head
    return max(-1.12,min(1.12,atan2(v.x,-v.y))),max(-.48,min(.5,atan2(-v.z,hypot(v.x,v.y))))
def gaze(p,f,start,stop,w,nod=0,turn=0):
    (y0,p0),(y1,p1)=angles(p,start),angles(p,stop);swivel,neutral=p.head
    _key(swivel,f,rotation=Q(Z,max(-1,min(1,y0+(y1-y0)*w))-.54*turn)@Q(X,p0+(p1-p0)*w+nod)@neutral)
def limb(p,f,side,goal,direction,w):
    """Blend a hand to a goal with the glove running along the forearm, inside Pip's real arm span."""
    grip=p.objects['Grip.'+side];turn=Q().slerp((-Z).rotation_difference(V(direction).normalized()),w)
    at=grip.location.lerp(V(goal),w);offset=turn@p.objects['Wrist.'+side].location
    bpy.context.view_layer.update();span=at+offset-p.objects['Climber | rig'].pose.bones['upperarm_'+side].head
    if span.length>p.arm:at+=span*(p.arm/span.length-1)
    _key(grip,f,at,turn)
def halt(p,f,w):
    """Free hand up like a stop sign, with a small push of the palm."""
    q=f/fps;h=p.objects['Hips'].location
    limb(p,f,'R',h+V((-.37+.012*sin(3.1*q),-.33-.02*sin(4.3*q),.79+.012*sin(5.3*q))),(-.22,-.24,1),w)
def stretch(p,f,w):
    """Lunge past your balance: the trunk tips over the lead foot and the free arm flies up behind."""
    o=p.objects;h=o['Hips'];_key(h,f,h.location+V((.10,-.03,-.05))*w,Q(Y,.38*w)@h.rotation_quaternion);bpy.context.view_layer.update()
    at=h.location;grip=o['Grip.L'].location.lerp(at+V((.80,-.36,.13)),w)
    span=grip+o['Wrist.L'].location-o['Climber | rig'].pose.bones['upperarm_L'].head
    if span.length>p.arm:grip+=span*(p.arm/span.length-1)
    _key(o['Grip.L'],f,grip);_key(p.paddle,f,rotation=p.paddle.rotation_quaternion.slerp(Q(Y,1.5)@Q(Z,-.35),w))
    limb(p,f,'R',at+V((-.50,.0,.62+.05*sin(f*.5))),(-1,.1,.5),w)

HEAD=Z*1.36
trail=[None,0]
def fly(flight,t,f):
    trail[:]=[flight,t];return flight.bake(ball,t,f)
def hold(p,f):
    hand=p.objects['Grip.R'];_key(ball,f,p.origin+p.facing@hand.location+Z*.093,Q());return [ball.name,None,hand.name]
def motion(j,t,f,u,clock):
    trail[:]=[None,0];m={'players':{},'ball':None};who=m['players'];k=int(j[1])-1 if j[0]=='m' and j[1:].isdigit() else 2 if j=='keep' else None
    near=j in NET or k is not None
    for key,p in zip('abcd',players):p.origin=(net if near else back)[key].copy();p.facing=Q(Z,0 if p in (a,c) else pi)
    _key(b.objects['Grip.R'],f,rotation=Q());_key(c.objects['Grip.R'],f,rotation=Q());_key(a.objects['Grip.R'],f,rotation=Q())
    up=lambda at,n=.3:ease((clock-at)/n)
    if j=='reach':d.origin.x=.8
    if j=='wide':a.origin.x=2.4
    if j=='lost':a.origin.x=2.1;c.origin.x=3.4
    # Your partner comes over before the serve, so you can ask.
    if j=='who':d.origin=HIT+V((-1.32,.1,0));d.facing=Q(Z,pi-.25)
    if j=='whose':a.origin.x=2.1;c.origin.x=3.9
    if j=='lost':b.origin=N+V((.05,-1.0,0));b.facing=Q(Z,-.12)
    # Ball first, so every head can follow it.
    if k is not None:
        shot,b.origin=extra[k][0],extra[k][1].copy()
        if k==2 and j=='keep':d.origin=V((1.3,-2.85,0))
        m.update(shot.sample(ball,t,f));who=m['players'];trail[:]=[shot.outgoing,t] if t>=0 else [shot.incoming,shot.arrival+t]
    elif near:m['ball']=fly(AWAY if j=='reach' else STOP,t,f)
    elif t>R-.6:
        if t-R<=.62:got=ret.sample(ball,t-R,f);who.update(got['players'])
        m['ball']=fly(ret.outgoing,t-R,f) if t>=R else fly(serve.outgoing,t,f)
    elif t>=-.21:m['ball']=fly(serve.outgoing,t,f) if t>=0 else fly(a.toss,t,f)
    if j in ('speak',):who.clear()
    if not near and -.6<=t<=.64:
        pose=serve.sample(ball,t,f);who.update(pose['players']);m['ball']=pose['ball']
    if j=='reach':who.update([b.move((.62,0),t-AWAY_T+.66,f,watch=ball.location)]);stretch(b,f,ease((t-AWAY_T+.52)/.42))
    for p in players:
        if p.paddle.name in who:continue
        pose='';w=1;turn=0;amp=1
        if not near and p==a and t<-.6:amp=ease((-.6-t)/.35)
        if not near and p==b and t<R:amp=ease((R-.6-t)/.35) if j!='speak' else 1
        if not near and p==b and t>R:amp=ease((t-R-.62)/.35)
        if j=='right' and p==b:pose='stand'
        if j=='lost':
            if p in (a,c):who.update([cheer(p,clock-7.93+(.25 if p==a else .52),f)]);continue
            pose='slump' if p==b else 'shrug';w=.35+.65*up(7.95,.55) if p==b else 1
        if j in ('guilty','raise') and p==(c if j=='guilty' else d):pose='shrug';w=up(5.35 if j=='guilty' else 3.7,.5)
        if j=='sayso' and p==b:pose='low';w=up(36.2,.5)
        if j in ('check','who') and p==b:pose='low';w=.4
        if j=='late' and p in (a,c,d):pose='shrug';w=up(24.5,.5)
        who.update([idle(p,t,f,pose,w,amp,turn)])
    if m['ball'] is None:m['ball']=hold(a,f)
    # Your free hand and voice.
    h={'stop':1,'wide':1,'raise':up(3.25,.34),'rewind':1-up(9.55,.6),'intime':up(20.62,.36),'contact':up(23.2,.4),'late':1,'speak':up(28.5,.34),
       'sayso':up(35.2,.3)*(1-up(36.35,.45)),'right':1-up(6.7,.45)}.get(j,0)
    if h:halt(b,f,h)
    talk=.62+.38*abs(sin(11*clock));say=0
    if j in ('stop','wide','late'):say=talk
    if j in ('raise','contact','speak','sayso','intime'):say=talk*h
    if j=='sly':say=.8*up(16.3,.2)
    if j=='rewind':say=h
    props.mouth(b,f,'open',say)
    props.mouth(a,f,'open',talk if j=='replay' and 30.05<clock<31.0 or j=='lost' else 0)
    props.mouth(c,f,'open',talk if j=='lost' else 0);props.mouth(d,f,'open',0)
    # Eyes.
    A,B,C,D=[p.origin+HEAD for p in players]
    if j in ('stop','wide','raise','late','contact') and (j!='contact' or t>R+.2):gaze(b,f,ball.location,A,.8 if j=='late' else .45 if j=='stop' else 0)
    if j in ('stop','wide','raise','right'):gaze(d,f,ball.location,B,1 if j!='raise' else up(3.5,.4))
    if j=='right':gaze(b,f,A,A,1,.2*sin(2*pi*max(0,clock-6.8)/.5)**2)
    if j=='lost':gaze(b,f,b.origin+b.facing@V((0,-2,1.2)),b.origin+b.facing@V((-.1,-2,1.22)),up(7.95,.6));gaze(d,f,B,B,1);[gaze(p,f,N+HEAD,N+HEAD,1) for p in (a,c)]
    if j=='sly':gaze(b,f,V((3.9,-1.2,.7)),A,up(16.05,.38))
    if j=='whose':gaze(b,f,C,A,up(17.05,.4));gaze(a,f,B,V((-1,1,1.9)),up(17.6,.4))
    if j=='guilty':gaze(c,f,A,A,1)
    if j=='noscore' and t<-.7:gaze(a,f,B,a.origin+V((1.2,-1.6,1.3)),sin(pi*min(1,max(0,(clock-26.6)/.8))))
    if j=='noscore' and -.7<=t<-.21:gaze(a,f,B,a.origin+a.facing@a.release,ease((t+.7)/.3))
    if j=='replay':gaze(a,f,B,B,1,.1*sin(2*pi*(clock-29.9)/.6)**2)
    if j=='check':gaze(b,f,C,A,up(31.7,.4))
    if j=='who':gaze(b,f,A,D,.68*up(33.85,.36));gaze(d,f,A,B,.2+.4*up(33.7,.35),.2*sin(2*pi*(clock-34.1)/.5)**2 if clock>34.1 else 0)
    if j=='sayso':gaze(b,f,A,A,1)
    return m

E=N+V((0,0,0))
def camera(j,t,u,f):
    def look(at,eye,lens=44):
        at,eye=V(at),V(eye);cam.location=eye;cam.rotation_quaternion=(at-eye).to_track_quat('-Z','Y');cam.data.lens=lens
    def front(at,axis,dist,lens=44):look(at,V(at)+V(axis).normalized()*dist,lens)
    if j=='stop':front(N+V((.16,.1,1.2)),(-.23,1,.1),3.4)
    elif j=='wide':look((3.8,-1.1,1.0),(3.0,-6.1,1.65),34)
    elif j=='raise':front(N+V((.36,0,.92)),(.03,1,.06),2.6,24.5)
    elif j=='guilty':look((2.0,7.1,1.0),(-2.5,5.3,1.35),44)
    elif j=='right':front(N+V((-.08,0,1.05)),(.3,1,.03),2.9)
    elif j=='lost':look((3.74,-2.4,.86),(3.2,-8.3,1.15),38)
    elif j=='rewind':front(N+V((.3,0,.96)),(-.05,1,.04),2.55,26)
    elif j=='serves':look((2.7,2.6,.95),(1.0,10.0,2.0),38)
    elif j=='return':front(HIT+V((-.12,.35,.78)),(-.75,1,.16),3.7)
    elif j=='m1':front(extra[0][1]+V((-.1,.2,.78)),(-.9,.8,.12),3.6)
    elif j=='m2':front(extra[1][1]+V((-.14,.2,.88)),(.7,1,.1),3.6)
    elif j=='m3':front(extra[2][1]+V((-.05,.2,.95)),(-.45,1,.05),3.0)
    elif j=='m4':front(extra[3][1]+V((-.05,.25,.7)),(-1,.35,.2),3.4)
    elif j=='m5':front(extra[4][1]+V((-.1,.2,1.0)),(.55,1,.02),3.4)
    elif j=='m6':front(extra[5][1]+V((-.05,.1,1.2)),(-.5,1,-.1),3.6)
    elif j=='reach':front(N+V((-.74,0,.86)),(-.05,1,.12),2.8,22.5)
    elif j=='sly':front(N+V((-.02,.05,1.36)),(-.12,1,.02),1.75)
    elif j=='whose':look((3.65,0,1.0),(3.0,-6.7,1.65),38)
    elif j=='track':
        # The only moving camera: ride behind the served ball. Average its height so the bounce does not jolt the lens.
        lo,hi=.5,R-.15;mean=sum((serve.outgoing.at(max(lo,min(hi,t+q*.05)))[0] for q in range(-6,7)),V())/13
        at=mean+Z*(.1+.2*ease((t-1.1)/.5));look(at+Z*.12*ease((t-1.4)/.3),at+V((-.42,2.45,.42)),36)
    elif j=='intime':front(HIT+V((-.27,.18,1.0)),(-1,.62,.1),2.95)
    elif j=='contact':front(HIT+V((-.12,.3,.92)),(-1,.72,.1),3.3)
    elif j=='late':look((5.18,-1.5,.95),(5.1,-10.6,1.95),41)
    elif j=='noscore':front(back['a']+V((0,-.15,.95)),(.3,-1,.04),3.1)
    elif j=='speak':front(HIT+V((-.4,.4,.84)),(.2,1,.16),4.0,41)
    elif j=='replay':front(back['a']+V((.05,-.1,1.1)),(-.4,-1,.03),2.7)
    elif j=='check':look((5.05,-1,.8),(4.9,-10.6,2.0),41)
    elif j=='who':front(HIT+V((-.7,.05,.98)),(.05,1,.05),3.9,34)
    elif j=='sayso':front(HIT+V((-.08,0,.96)),(.3,1,.1),3.5)
    elif j=='play':front(HIT+V((-.28,.3,.78)),(-.3,1,.14),4.0)
    elif j=='keep':look((2.65,-1.0,.8),(2.3,-8.5,1.9),33)
    cam.data.keyframe_insert(data_path='lens',frame=f)
    for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
    # The end wall behind the lens steps back when a camera stands past it. It is never in that picture.
    for o in ends:
        o.location.y=(15 if cam.location.y*o.location.y>0 and abs(cam.location.y)>8.8 else 10)*(1 if o.location.y>0 else -1)
        o.keyframe_insert(data_path='location',index=1,frame=f)
def screen(pt):
    x,y,z=world_to_camera_view(s,cam,V(pt));return [round(1080*x),round(1920*(1-y)),round(z,3)]
s.frame_start=1;s.frame_end=round(end*fps);rows=[];samples=[]
for (start,j,knots),stop in zip(cuts,[c_[0] for c_ in cuts[1:]]+[end]):
    i0=round(start*fps);count=round(stop*fps)-i0;s.timeline_markers.new(j,frame=i0+1)
    keys={round(at*fps)-i0:t for at,t in knots};keys[count-1]=keys.pop(max(keys))
    ids=sorted({0,count//2,count-1}|{i for i,t in keys.items() if t in (0,R)})
    for i in (ids if proof else range(count)):
        low=max(k for k in keys if k<=i);high=min(k for k in keys if k>=i);u=i/(count-1);f=i+i0+1
        t=keys[i] if i in keys else keys[low]+(keys[high]-keys[low])*(i-low)/(high-low)
        m=motion(j,t,f,u,(f-1)/fps);camera(j,t,u,f);s.frame_set(f)
        r=dict(frame=f,cut=f if proof else j,shot=j,u=u,t=t,rt=t-R,motion=m,ball=screen(ball.location),
               heads=[screen(p.objects['Climber | rig'].matrix_world@p.objects['Climber | rig'].pose.bones['head'].head) for p in players])
        flight,sec=trail
        if flight:r['trail']=[screen(flight.at(sec-.014*q)[0]) for q in range(11) if sec-.014*q>=0]
        rows.append(r)
        if i in ids:samples.append(f-1)
assert proof or len(rows)==s.frame_end
check_take(s,rows);print('Checked',name,len(rows),flush=True)
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
(out/'events.json').write_text(json.dumps(dict(ret=R,bounce=BOUNCE,stop=bounce_of(STOP))))
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
render_poses()
