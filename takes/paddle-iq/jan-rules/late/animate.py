from pathlib import Path
from math import pi,sin,cos,exp,atan2,hypot
import sys,json,bpy
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
name,mode=sys.argv[-2:];proof=mode=='proof';assert name==out.name
sys.path[:0]=[str(out.parents[3]/'blender'),str(out.parent)]
from pickleball import V,Q,X,Y,Z,Shot,ease,check_take,_key,_swing,_OFF,_READY,DT
from paddle_court import court
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,ball,player=court();fps=s.render.fps;assert fps==24
from props import band,shirt,mouth
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):obj.scale.z=2.2;obj.location.z*=2.2
    # Room behind both baselines for the long lenses.
    if obj.name.startswith('Bleachers') and abs(obj.location.y)>9:obj.location.y*=1.46
    if obj.name.startswith('Bleachers') and obj.location.x>9:obj.location.x=15
    if obj.name.startswith('Bleachers'):
        obj.scale.x=1.36
        for sign in obj.children:
            if sign.type=='FONT':sign.scale.x=1/1.36
    if obj.name.startswith('Wall') and obj.data:obj.scale.z=8
    if obj.name=='Apron':obj.scale.y=1.3

# You and your partner play y > 0. The rival serves from his right, so your partner receives and you wait at the net.
YOU=V((4.2,2.75,0));MATE=V((2.25,2.72,0));BACK=V((1.7,7.25,0))
SERVE=V((4.4,-7.17,0));FOE=V((4.0,-2.05,0));FOE2=V((1.6,-4.9,0));NET2=V((1.9,-2.6,0));ASIDE=V((5.6,-5.6,0));DEEP=V((1.7,-7.2,0));MINE=V((4.0,2.05,0))
you=player(YOU);mate=player(MATE);foe=player(SERVE,pi,rival=True);foe2=player(FOE2,pi,rival=True)
players=[you,mate,foe,foe2];band(you);shirt(mate)
serve=Shot(foe,'serve',(3.1,-19,3.7),(52,0,0))
T=.62
def volley(p,at,hitter,stand,v):
    """Solve the drive that reaches p's volley, backwards from his paddle."""
    p.origin=at.copy();hitter.origin=stand.copy();C=p.contact('volley');P=hitter.contact('drive');v0=(C-P)/T-Z*4.905*T
    for _ in range(14):
        feed=p.flight('volley',p.facing.inverted()@v0);v0=v0+(feed.at(-T)[0]-P)/T
    assert (feed.at(-T)[0]-P).length<.001
    return Shot(p,'volley',v,(-25,0,0),incoming=feed)
FAR=V((3.2,-4.3,0))
theirs=volley(foe,FOE,mate,MATE,(1.7,-10.5,-.2));mine=volley(you,MINE,foe,FAR,(1.2,-10.5,-.2))
def bounces(flight,n):
    r=[];prev=None;k=0
    while len(r)<n:
        now=flight.at(k*DT)
        if prev and prev[1].z<0<now[1].z:r.append((k*DT,now[0]))
        prev=now;k+=1
    return r
B1=bounces(theirs.outgoing,4);B2=bounces(mine.outgoing,4);B3=bounces(serve.outgoing,1)
print('Bounces',[[(round(t,2),[round(c,2) for c in q]) for t,q in b] for b in (B1,B2,B3)],flush=True)
assert 0<B1[0][1].x<6.096 and 2.134<B1[0][1].y<6.706 and 0<B2[0][1].x<6.096 and -6.706<B2[0][1].y<-2.134
assert 0<B3[0][1].x<3.048 and 2.134<B3[0][1].y<6.706

# One lunge for both teams, in player space. The line is .051 wide and ends .033 behind the origin.
LIFT,LAND=-.54,-.22;TOE=.207;Y0,Y1=.37,-.32
def step(t):
    """Front shoe: peel the heel around a fixed toe, swing over the line, land flat in the kitchen."""
    pitch=.5*ease((t-LIFT+.16)/.16)
    if t<LIFT:return -.21,Y0-TOE*(1-cos(pitch)),TOE*sin(pitch),pitch
    u=min(1,(t-LIFT)/(LAND-LIFT));e=ease(u)
    if u==1:return -.2,Y1,0,0
    return -.21+.01*e,(Y0-TOE*(1-cos(.5)))*(1-e)+Y1*e,TOE*sin(.5)*(1-e)+.075*sin(pi*u),.5*(1-ease(u*1.35))-.2*sin(pi*u)**2*(u>.5)
def pulse(t,at,rate=6):
    q=t-at;return exp(-rate*q)*sin(9*q) if q>0 else 0
def sway(p,clock):
    k=players.index(p);q=clock*2.7+1.9*k;return V((.030*sin(q),.012*cos(.7*q),-.012+.012*cos(1.6*q))),q
def overlay(p,hips,grip,rot,free,q,up=0,point=0,target=None,shrug=0,low=0,show=0):
    """Layer gestures over the ready arms. Offsets are from the hips, in player space."""
    if low:grip=grip+V((.13,.13,-.27))*low;rot=rot@Q(Y,.85*low)
    if show:free=free.lerp(hips+V((-.24,-.44,.36+.012*sin(1.7*q))),show)
    if shrug:grip=grip.lerp(hips+V((.47,-.22,.20+.02*sin(2*q))),shrug);rot=rot.slerp(Q(Y,1.15),shrug);free=free.lerp(hips+V((-.45,-.24,.23+.02*sin(2*q+1))),shrug)
    if point:
        shoulder=hips+V((.19,-.15,.47));aim=(p.facing.inverted()@(target-p.origin)-shoulder).normalized()
        grip=grip.lerp(shoulder+aim*(.49+.018*sin(3.1*q)),point);rot=rot.slerp(Z.rotation_difference(aim)@Q(Z,1.3),point)
    if up:
        # Arc out in front, then overhead.
        a,b,c=free,hips+V((-.50,-.46,.52)),hips+V((-.37+.012*sin(1.9*q),-.10,.99+.012*cos(2.3*q)));free=a*(1-up)**2+b*2*up*(1-up)+c*up*up
    return grip,rot,free
def raised(q):
    """Hand height against seconds since you decide: anticipation, a fast swing, a small settle."""
    return ease(q/.36)-(.05*exp(-7*(q-.36))*sin(12*(q-.36)) if q>.36 else 0)
def stand(p,f,t,clock,*,turn=0,up=0,brace=0,**kw):
    d,q=sway(p,clock);hips=V((0,0,.82))+d+V((.045*brace,.01*brace,-.02*brace+.015*up))
    grip=_READY+d+V((0,.014*cos(q),.018*sin(1.6*q+.5)));free=_OFF+d+V((0,-.012*sin(q+.8),.016*sin(1.6*q-.4)))
    grip,rot,free=overlay(p,hips,grip,Q(Y,.55+.06*sin(q)),free,q,up,**kw)
    return p._bake(f,[V((.27,0,0)),V((-.27,0,0))],hips,.05*sin(q)+.3*turn,.16-.07*up,grip,rot,free,.04*sin(q)+.24*turn-.1*up,'ready',t,None)
def weight(t):
    """Hips before noise: load the back leg, fall into the front shoe, catch it, sit there."""
    load=ease((t+.86)/.24)*(1-ease((t+.58)/.3));go=ease((t+.66)/.62);rest=ease((t-.45)/.8)
    return V((.075*load-.05*ease((t+.4)/.3)*(1-.6*rest),.33-.37*go+.05*rest,.80-.025*load-.055*go-.06*pulse(t,LAND)+.035*rest))
def lunge(p,shot,t,f,clock,**kw):
    x,y,z,pitch=step(t);d,q=sway(p,clock);n=1-exp(-(t*7)**2);d=d*.8*n;hips=weight(t)+d;delta=hips-weight(0)
    grip,rot=_swing('volley',t,shot.pace);grip+=delta
    after=ease((t-.12)/.5);free=hips+V((-.27,-.22,.33))+after*V((.08,-.06,-.07))+V((-.05*pulse(t,0,4),.12*pulse(t,-.1,4),.05*pulse(t,LAND,4)))
    grip,rot,free=overlay(p,hips,grip,rot,free,q,**kw);heel=.42*ease((t+.36)/.4)*(1-.72*ease((t-.35)/.6))
    result=p._bake(f,[V((.21,Y0-TOE*(1-cos(heel)),TOE*sin(heel))),V((x,y,z))],hips,.10*pulse(t,-.05,3)+.03*sin(q)*n,.2+.12*ease((t+.4)/.4)*(1-.75*ease((t-.4)/.8)),grip,rot,free,-.06*pulse(t,0,3),'volley',t,None)
    for side,h in (('L',heel),('R',pitch)):_key(p.objects['Pivot.'+side],f,rotation=Q(Z,.16*(1 if side=='L' else -1))@Q(X,h))
    return result
def angles(p,pt):
    v=p.facing.inverted()@(V(pt)-p.origin)-p.objects['Climber | rig'].pose.bones['head'].head
    return max(-1.1,min(1.1,atan2(v.x,-v.y))),max(-.48,min(.5,atan2(-v.z,hypot(v.x,v.y))))
def gaze(p,f,a,b=None,w=0,turn=0,yaw=0,nod=0):
    bpy.context.view_layer.update()
    (y0,p0),(y1,p1)=angles(p,a),angles(p,b if b is not None else a);swivel,neutral=p.head
    _key(swivel,f,rotation=Q(Z,max(-1,min(1,y0+(y1-y0)*w))-.54*turn+yaw)@Q(X,p0+(p1-p0)*w+nod)@neutral)
def blink(p,f,clock):
    k=players.index(p);h=max(0,1-abs((clock+.7*k)%2.9-1.45)/.07)
    for e in next(o for o in p.head[0].children if o.name.startswith('Face')).children:
        if e.name.startswith('Eye'):e.scale.z=1-.92*h;e.keyframe_insert(data_path='scale',frame=f)

# Each shot starts on a spoken word: (word, name, [(seconds into the shot, clock)...]). A negative second counts from the end.
words=json.loads((out/'body.json').read_text());W=[w['start'] for w in words['words']];end=round((words['duration']+.23)*fps)/fps
plan=[(0,'hook',[(0,-.045),(.30,0),(-0.,.44)]),(5,'profile',[(0,-.09),(.38,0),(-0.,.42)]),(8,'slide',[(0,.8),(-0.,2.1)]),
 (15,'saw',[(0,.5),(-0.,1.2)]),(18,'silent',[(0,1.2),(-0.,2.6)]),(24,'youlook',[(0,2.6),(-0.,3.7)]),(29,'matelook',[(0,3.7),(-0.,4.9)]),
 (34,'server',[(0,-5),(-0.,-4.4)]),(38,'score',[(0,-4.4),(-0.,-3.4)]),(42,'yell',[(0,-3.4),(-0.,-2)]),(46,'late',[(0,-.5),(.72,0),(-0.,.2)]),
 (48,'jan',[(0,.6),(-0.,2.8)]),(57,'before',[(0,-5),(-0.,-3.5)]),(63,'was',[(0,-.58),(1.39,0),(-0.,.32)]),
 (71,'ways',[(0,-.60),(1.05,0),(-0.,.16)]),(76,'mine',[(0,-.42),(.5,LAND),(.92,0),(-0.,.12)]),(81,'self',[(0,.5),(-0.,2.5)]),
 (88,'noref',[(0,-.50),(-0.,-.16)]),(93,'again',[(0,-.48),(.55,0),(-0.,.7)]),(100,'kitchen',[(0,1),(-0.,2.3)]),(102,'need',[(0,2.2),(-0.,3.2)]),
 (106,'disagree',[(0,3.2),(-0.,4.2)]),(110,'replay',[(0,-.46),(.5,0),(-0.,.42)]),(113,'wait',[(0,-5),(-0.,-4)]),(119,'nothing',[(0,-.3),(.42,0),(-0.,.5)])]
SERVING={'server','score','yell','late','before','was','replay','wait','nothing'};OWN={'ways','mine','self'};STROKE={'late','was','replay','nothing'}
CALL={'score':.08,'before':.72,'wait':.12}  # the rival starts the score this long into the shot
SHOUT={'yell':W[45]-W[42]-.12,'jan':W[54]-W[48],'self':W[84]-W[81]-.1,'again':.42,'kitchen':-1}
def say(q,beats):
    """Mouth opening for syllables at these seconds."""
    return max(max(0,1-abs(q-b-.13)/.16) for b in beats)
SHOE=FOE+V((.2,.42,.04));HEAD=Z*1.34
def motion(j,t,f,clock,q,u):
    you.origin=(MINE if j in OWN else YOU).copy();mate.origin=(BACK if j in SERVING else MATE).copy()
    foe.origin=(SERVE if j in SERVING else FAR if j in OWN else FOE).copy();foe2.origin=(DEEP if j in SERVING|OWN else NET2 if j=='noref' else ASIDE if j in ('hook','profile','slide','disagree') else FOE2).copy()
    m={};talk={p.paddle.name:0 for p in players};hand=False
    if j in STROKE:
        r=serve.sample(ball,t,f);path=r['ball'];m.update(r['players'])
    elif j in SERVING:hand=True
    else:
        shot,B=(mine,B2) if j in OWN else (theirs,B1);t0=min(t,B[-1][0])
        path=(shot.outgoing.bake(ball,t0,f) if t>=0 else shot.incoming.bake(ball,t,f))
    seen=ball.location.copy() if not hand else SERVE+V((.2,.4,1.2))
    at=SHOUT.get(j);up=raised(q-at) if at is not None else 0;brace=0 if at is None else ease((q-at+.2)/.22)
    # You.
    if j in OWN:
        m.update([lunge(you,mine,t,f,clock,up=up,low=ease((t-.5)/.6))]);shoe=MINE+V((-.2,-.42,.04))
        if j=='self':gaze(you,f,shoe,FOE+V((0,-3,1.3)),ease((q-.35)/.4))
        else:gaze(you,f,seen)
    else:
        kw={};turn=0
        if j in ('again','kitchen','need'):w=ease((q-.55)/.4) if j=='again' else 1;kw=dict(point=w,target=SHOE)
        if j in ('disagree','silent','youlook','matelook','yell','late','nothing','jan','wait'):kw=dict(low=1 if j!='silent' else .6)
        if j=='nothing':up=.60-.16*ease((q-.35)/.6)
        if j=='late':up=1-.12*ease((q-.5)/.5)
        if j=='need':up=1
        if j=='youlook':turn=-ease((q-.16)/.42)
        if j=='matelook':turn=-1
        m.update([stand(you,f,t,clock,turn=turn,up=up,brace=brace,**kw)])
        if j=='youlook':gaze(you,f,SHOE,mate.origin+HEAD,ease((q-.10)/.40),turn)
        elif j=='matelook':gaze(you,f,mate.origin+HEAD,turn=turn)
        elif j in SERVING:gaze(you,f,foe.origin+HEAD)
        elif j in ('hook','profile'):gaze(you,f,seen,SHOE,ease((t-.02)/.2))
        elif j=='noref':gaze(you,f,seen)
        elif j=='again':gaze(you,f,seen,SHOE,ease((t+.3)/.2))
        elif j=='silent':gaze(you,f,SHOE,V((2.9,-.6,1.2)),ease((q-1.05)/.4))
        elif j=='saw':gaze(you,f,SHOE,nod=.10*ease(q/.35))
        elif j=='jan':gaze(you,f,SHOE,FOE+HEAD,ease((q-1.5)/.3))
        else:gaze(you,f,SHOE)
    # Your partner feeds the rally, then has nothing to add.
    if j not in SERVING|OWN and t+T<.62:m.update([mate.stroke('drive',t+T,f,watch=seen)]);gaze(mate,f,seen)
    else:
        w=ease((q-.18)/.42) if j=='matelook' else 0
        m.update([stand(mate,f,t,clock,turn=w,low=1 if j in ('silent','youlook','matelook') else 0)])
        gaze(mate,f,FOE+Z*1.0 if j not in SERVING else seen,you.origin+HEAD,ease((q-.12)/.40) if j=='matelook' else 0,w)
    # The rival.
    if j in SERVING:
        if j not in STROKE:
            e=ease((q-.1)/.45) if j=='server' else 1
            m.update([stand(foe,f,t,clock,low=1,show=.35+.65*e)]);path=[ball.name,None,foe.objects['Grip.R'].name]
            _key(ball,f,foe.origin+foe.facing@foe.objects['Grip.R'].location+Z*.093,Q())
            gaze(foe,f,ball.location.copy(),BACK+HEAD,ease((q-.42)/.35) if j=='server' else 1)
        else:gaze(foe,f,seen)
    elif j in OWN:
        m.update([foe.stroke('drive',t+T,f,watch=seen)] if t+T<.62 and t>-T else [stand(foe,f,t,clock)]);gaze(foe,f,seen)
    else:
        no=ease(q/.3) if j=='disagree' else 0;grin=ease((t-.5)/.5)
        m.update([lunge(foe,theirs,t,f,clock,low=.7*grin*(1-no),shrug=no)])
        if j=='need':gaze(foe,f,YOU+HEAD,SHOE+V((0,-.12,0)),ease((q-.18)/.35),nod=.22*ease((q-.18)/.35))
        elif j=='disagree':gaze(foe,f,YOU+HEAD,yaw=.34*sin(11*q)*no)
        else:gaze(foe,f,V((max(seen.x,3.97),max(seen.y,-1.2),seen.z)) if t<.5 else seen,YOU+HEAD,grin)
    m.update([stand(foe2,f,t,clock,low=1 if hand else 0)]);gaze(foe2,f,seen if j not in ('need','disagree') else YOU+HEAD)
    # Mouths.
    a,b=you.paddle.name,foe.paddle.name
    if j in CALL:c=CALL[j];talk[b]=say(q,(c,c+.40,c+.80)) if j!='wait' else say(q,(c,c+.36,c+.72))
    if j=='disagree':talk[b]=say(q,(.15,.45,.72))
    if j=='silent':talk[a]=.55*ease((q-.2)/.16)*(1-ease((q-.62)/.2))
    if j=='saw':talk[a]=.75*ease((q-.1)/.2)
    if j=='yell':talk[a]=ease((q-at-.02)/.12)*(1-.35*ease((q-at-.75)/.25))
    if j in ('jan','self'):talk[a]=say(q,(at+.08,at+.36))
    if j=='again':talk[a]=ease((q-.6)/.12)*(.65+.35*sin(13*q))
    if j=='kitchen':talk[a]=max(say(q,(.02,.26)),say(q,(W[101]-W[100]+.02,)))
    if j=='late':talk[a]=.4
    for p in players:mouth(p,f,'open',talk[p.paddle.name]);blink(p,f,clock)
    return {'players':m,'ball':path}

def camera(j,t,u,f):
    def aim(eye,at,lens):
        eye,at=V(eye),V(at);cam.location=eye;cam.rotation_quaternion=(at-eye).to_track_quat('-Z','Y');cam.data.lens=lens
    if j=='hook':aim((4.74,-1.10,.25),(3.92,-1.72,.52),15)
    elif j=='profile':aim((6.75,-.45,.62),(3.98,-1.72,.62),43)
    elif j=='slide':
        # The only moving camera: low along the kitchen line to the shoe.
        e=ease(u*1.18);aim((6.75-1.42*e,-1.50+.12*e,.30-.05*e),(5.1-.93*e,-1.88+.13*e,.12-.04*e),42)
    elif j=='saw':aim((3.55,.35,1.25),(4.27,2.7,1.0),44)
    elif j=='silent':aim((4.42,1.05,1.32),(4.19,2.7,1.36),50)
    elif j=='youlook':aim((3.98,.50,1.30),(4.10,2.7,1.14),43)
    elif j=='matelook':aim((2.45,.50,1.30),(2.35,2.7,1.14),43)
    elif j=='server':aim((3.1,-3.55,1.0),(4.4,-7.1,.72),44)
    elif j=='score':aim((4.05,-5.15,1.30),(4.34,-7.05,1.14),39)
    elif j=='yell':aim((4.0,.45,1.25),(4.13,2.7,1.17),40)
    elif j=='late':aim((2.2,12.6,2.0),(3.70,2.75,.86),98)
    elif j=='jan':aim((5.6,.25,1.1),(4.18,2.7,.98),42)
    elif j=='before':aim((2.9,-4.75,1.15),(4.4,-7.1,.92),42)
    elif j=='was':aim((2.2,-3.75,1.0),(4.35,-7.05,.72),51)
    elif j=='ways':aim((1.75,.35,.85),(3.95,1.80,.68),35)
    elif j=='mine':aim((2.72,1.10,.30),(3.82,1.86,.33),29)
    elif j=='self':aim((2.75,.28,1.10),(3.93,1.95,.68),24)
    elif j=='noref':aim((13.4,-.1,4.3),(3.5,0,.75),32)
    elif j=='again':aim((1.9,11.2,4.8),(4.31,1.1,.90),80)
    elif j=='kitchen':aim((2.95,.5,1.2),(4.33,2.7,1.12),36)
    elif j=='need':aim((3.62,-.35,.72),(4.25,-1.80,.20),38)
    elif j=='disagree':aim((4.6,-.12,1.25),(3.93,-2.05,.68),23)
    elif j=='replay':aim((3.0,13.6,3.9),(2.85,2.2,.55),42)
    elif j=='wait':aim((3.6,-5.35,1.12),(4.41,-7.05,1.14),36)
    elif j=='nothing':aim((3.3,-12.9,2.35),(4.44,-4.2,.98),64)
    else:raise KeyError(j)
    for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
    cam.data.keyframe_insert(data_path='lens',frame=f)
def screen(pt):
    x,y,z=world_to_camera_view(s,cam,V(pt));return [round(1080*x),round(1920*(1-y)),round(z,3)]
def shoe(p):
    """World y range of the front shoe."""
    e=p.objects['Climbing shoe.001'].evaluated_get(bpy.context.evaluated_depsgraph_get());y=[(e.matrix_world@v.co).y for v in e.data.vertices];return min(y),max(y)
def flown(j,t):
    if j in STROKE:return serve.outgoing.at(t)[0] if t>=0 else None
    h=mine if j in OWN else theirs;return h.outgoing.at(t)[0] if t>=0 else h.incoming.at(t)[0] if t>-T else None

s.frame_start=1;s.frame_end=round(end*fps);rows=[];samples=[];starts=[W[k] for k,_,_ in plan]+[end]
for (_,j,knots),start,stop in zip(plan,starts,starts[1:]):
    i0=round(start*fps);count=round(stop*fps)-i0;s.timeline_markers.new(j,frame=i0+1)
    keys={count-1 if k==len(knots)-1 else round(at*fps):t for k,(at,t) in enumerate(knots)}
    ids=sorted({0,count//2,count-1}|{k for k,t in keys.items() if t==0})
    for i in (ids if proof else range(count)):
        lo=max(k for k in keys if k<=i);hi=min(k for k in keys if k>=i);u=i/(count-1);f=i+i0+1
        t=keys[i] if i in keys else keys[lo]+(keys[hi]-keys[lo])*(i-lo)/(hi-lo)
        m=motion(j,t,f,(f-1)/fps,i/fps,u);camera(j,t,u,f);s.frame_set(f)
        faces={k:next(o for o in p.head[0].children if o.name.startswith('Face')).matrix_world@V((0,-.17,-.06)) for k,p in (('you',you),('foe',foe))}
        r=dict(frame=f,cut=f if proof else j,shot=j,u=u,t=t,q=i/fps,motion=m,ball=screen(ball.matrix_world.translation),you=screen(faces['you']),foe=screen(faces['foe']))
        if j in ('hook','profile','again','late','was','ways','replay','nothing'):r['trail']=[screen(p) for k in range(11) if (p:=flown(j,t-.010*k))]
        rows.append(r)
        if i in ids:
            samples.append(f-1)
            # The fault is never ambiguous: the whole shoe is past the line, short of the net.
            if j in OWN and t>=LAND:lo_,hi_=shoe(you);assert .3<lo_ and hi_<2.05,(j,lo_,hi_)
            if j not in OWN|SERVING and t>=LAND:lo_,hi_=shoe(foe);assert -2.05<lo_ and hi_<-.3,(j,lo_,hi_)
assert proof or len(rows)==s.frame_end
check_take(s,rows);print('Checked',name,len(rows),flush=True)
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
(out/'events.json').write_text(json.dumps(dict(hit=0,land=LAND,bounce=B1[0][0])))
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
render_poses()
