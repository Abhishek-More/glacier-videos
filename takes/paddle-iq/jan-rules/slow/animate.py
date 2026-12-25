from pathlib import Path
from math import pi,sin,exp,ceil
import sys,json,bpy
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
name,mode=sys.argv[-2:];proof=mode=='proof';assert name==out.name
sys.path[:0]=[str(out.parents[3]/'blender'),str(out.parent)]
from pickleball import V,Q,X,Y,Z,RADIUS,Shot,Flight,ease,check_take,_key,_READY,_OFF
from paddle_court import court
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,ball,player=court();fps=s.render.fps;assert fps==24
import props
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):obj.scale.z=2.2;obj.location.z*=2.2
    # Room for a long lens behind your baseline.
    if obj.name.startswith('Bleachers') and abs(obj.location.y)>9:obj.location.y*=1.46
    if obj.name.startswith('Bleachers') and abs(obj.location.x)>5:
        obj.scale.x=1.36
        for sign in obj.children:
            if sign.type=='FONT':sign.scale.x=1/1.36
    if obj.name=='Apron':obj.scale.y=1.3
O=V((4.3,-7.1,0))
you=player((1.7,7.3,0));opp=player(O,pi,rival=True);players=[you,opp]
props.band(you);hat=props.cap('Coral','Paper');props.bare(opp,1,True)

# One real serve into the diagonal box. Stand where it climbs to your paddle, for the whole video.
serve=Shot(opp,'serve',(1.25,-12.7,8.0));sent=serve.outgoing;z=you.contact('drive').z
k=1
while not (sent.at(k/2400)[1].z>0 and sent.at((k-1)/2400)[1].z<0):k+=1
LAND=k/2400;MARK=sent.at(LAND)[0]
while sent.at(k/2400)[0].z<z:
    k+=1;assert sent.at(k/2400)[1].z>0,'serve never climbs to the paddle'
R=k/2400;gap=sent.at(R)[0]-you.contact('drive');you.origin+=V((gap.x,gap.y,0));H=you.origin.copy()
ret=Shot(you,'drive',(-1.5,-14.4,5.4),(28,0,0),incoming=sent,arrival=R)
assert 0<MARK.x<3.048 and 2.134<MARK.y<6.706,MARK
k=1
while not (ret.outgoing.at(k/240)[1].z>0 and ret.outgoing.at((k-1)/240)[1].z<0):k+=1
BACK=ret.outgoing.at(k/240)[0];assert 0<BACK.x<6.096 and -6.706<BACK.y<0,BACK
print('land',LAND,MARK,'hit',R,'you',H,'return lands',BACK,flush=True)

# His routine: push the ball down, clear the hand, scoop it at the top of the rebound.
DROP=V((-.28,-.44,.76))
def world(p,v):return p.origin+p.facing@V(v)
def local(p,v):return p.facing.inverted()@(V(v)-p.origin)
def rebound(push):
    path=Flight(world(opp,DROP)+Z*.093,opp.facing@V((0,-.10,-push)));k=1
    while not (path.at(k/2400)[1].z>0 and path.at((k-1)/2400)[1].z<0):k+=1
    floor=k/2400
    while path.at(k/2400)[1].z>0:k+=1
    return path,floor,k/2400
lo,hi=3.5,7
for _ in range(24):
    mid=(lo+hi)/2;path,floor,top=rebound(mid);lo,hi=(mid,hi) if path.at(top)[0].z<DROP.z+.093 else (lo,mid)
dribble,FLOOR,TOP=rebound(hi);CATCH=local(opp,dribble.at(TOP)[0])-Z*.093;BEAT=TOP+.13
print('bounce push',hi,'floor',FLOOR,'top',TOP,'catch',CATCH,flush=True)
def routine(t,first):
    """Free hand (local), flight time or None, how low the body is."""
    if t<first:
        e=1 if first<.3 else ease((t-first+.55)/.42);return V((-.19,-.38,1.02)).lerp(DROP+Z*.05,e)-Z*.05*ease((t-first+.13)/.13),None,e
    n=int((t-first)/BEAT);q=t-first-n*BEAT
    if q>=TOP:
        w=(q-TOP)/(BEAT-TOP);return CATCH.lerp(DROP,ease(w))+Z*.035*sin(pi*w),None,1
    # The palm rides down with the ball while it slips off to the side, then comes back under the top of the rebound.
    clear=(1-exp(-q/.022))*(1-ease((q-TOP+.17)/.17));ride=.10*(1-exp(-q/.019))*(1-ease((q-.10)/.25));e=ease((q-.05)/(TOP-.05))
    return DROP.lerp(CATCH,e)+V((-.17,.05,0))*clear-Z*ride,q,1

def capture(p,fn):
    """The library's own pose arguments, so two poses can be blended before one bake."""
    p._bake=lambda *a:a
    try:return fn()
    finally:del p._bake
def hand(p,f,goal,side='R'):
    """Reach a raised hand with the glove in line with the forearm. _bake keeps gloves hanging down."""
    o=p.objects;rig=o['Climber | rig'];b=rig.pose.bones;grip=o['Grip.'+side];base=o['Wrist.'+side].location.copy();goal=V(goal);rot=Q()
    for _ in range(4):
        bpy.context.view_layer.update();offset=rot@base;shoulder=b['upperarm_'+side].head
        reach=goal+offset-shoulder;at=goal
        if reach.length>p.arm:at=goal+reach*(p.arm/reach.length-1)
        _key(grip,f,at,rot);bpy.context.view_layer.update()
        rot=Z.rotation_difference(b['lowerarm_'+side].head-(at+rot@base))
    at=goal;reach=goal+rot@base-b['upperarm_'+side].head
    if reach.length>p.arm:at=goal+reach*(p.arm/reach.length-1)
    _key(grip,f,at,rot);return at
def head(p):
    bpy.context.view_layer.update();r=p.objects['Climber | rig'];return r.matrix_world@r.pose.bones['head'].head+Z*.1
def shake(q):return .010*sin(47*q)+.006*sin(63*q+1)
WIDE=[V((.36,.05,0)),V((-.35,-.07,0))]

def crouch(t,f,q,up=0,watch=None,arms=None,tremble=1):
    """The deep receiving crouch, legs shaking. up=1 is standing tall on the same shoes."""
    b=sin(1.9*q);w=1-up;k=tremble*w;dx=shake(q)*k;dz=.005*sin(55*q+.6)*k
    hips=V((dx+.022*b*(1-.3*w),.15*w+.01*sin(1.3*q),.475+.395*up+dz+.007*sin(2.6*q)))
    grip=hips+V((.31,-.55,.31)).lerp(V((.30,-.20,.02)),up)+V((-.6*dx,0,.012*sin(2.6*q+.7)))
    free=hips+V((-.25,-.58,.24)).lerp(V((-.31,-.13,-.02)),up)+V((.7*dx,0,.012*sin(2.6*q-.5)))
    rot=Q(Y,.45+1.65*up+.03*b)
    r=you._bake(f,WIDE,hips,.03*b+1.2*dx,.56*w+.05*up,grip,rot,free,.03*b,'ready',t,watch or O+Z*1.25)
    # Bent knees point over the shoes, and tremble with the hips.
    for side,sign in (('L',1),('R',-1)):
        _key(you.objects['Knee guide.'+side],f,V((sign*.62,-.75,.42+.2*up))+V((2.6*dx*sign,0,0)))
    return r
def wave(q,rate,phase=0):return sin(rate*q+phase)

def tall(q):
    """Loose, upright receiving stance on the library's shoe spots."""
    b=sin(2.1*q);hips=V((.03*b,.01*sin(1.4*q),.885+.008*sin(2.9*q)))
    return (0,[V((.27,0,0)),V((-.27,0,0))],hips,.05*b,.07,hips+V((.24,-.30,.08+.015*b)),Q(Y,1.0+.06*b),hips+V((-.24,-.31,.05-.012*b)),.05*b,'ready',0,None)
def low(q):
    b=sin(3.1*q);hips=V((.018*b,.07,.60+.008*sin(6*q)))
    return (0,[V((.27,0,0)),V((-.27,0,0))],hips,.03*b,.36,hips+V((.25,-.47,.34)),Q(Y,.5+.03*b),hips+V((-.21,-.47,.33)),.03*b,'ready',0,None)
def mix(a,b,w):
    lerp=lambda x,y:x+(y-x)*w
    return (0,b[1],a[2].lerp(b[2],w),lerp(a[3],b[3]),lerp(a[4],b[4]),a[5].lerp(b[5],w),a[6].slerp(b[6],w),a[7].lerp(b[7],w),lerp(a[8],b[8]))
def receive(t,f,q,watch):
    """Tall until his swing starts, low by contact, then a full return off the bounce."""
    rt=t-R;down=ease((t+.42)/.42);pose=mix(tall(q),low(q),down)
    stroke=capture(you,lambda:you.stroke('drive',rt,f,pace=ret.pace));live=rt>-.57
    if live:
        w=ease((rt+.57)/.27);pose=mix(pose,stroke,w)
        pose[2].z-=.05*w*(1-ease((rt-.25)/.4))
        after=ease((rt-.35)/.3);pose[2].x+=.02*after*sin(3*q);pose[5].z+=.02*after*sin(4*q)
    feet=[v.copy() for v in (stroke[1] if live else pose[1])]
    # A small split hop as he makes contact.
    hop=.035*max(0,1-((t-.04)/.075)**2);pose[2].z+=hop-.03*exp(-14*max(0,t-.115))*ease((t-.09)/.03)
    for v in feet:v.z+=hop
    return you._bake(f,feet,*pose[2:9],'drive' if live else 'ready',rt,watch)
def loose(t,f,q):
    """Shake out one leg, then the other. The other shoe stays planted under your weight."""
    a=ease((t+.05)/.2)*(1-ease((t-.62)/.2));b=ease((t-.98)/.18)*(1-ease((t-1.5)/.18))
    lean=.125*(1-ease((t-.68)/.3))-.125*ease((t-.68)/.3)*(1-ease((t-1.62)/.3))
    def foot(x,e,p):return V((x*(1+.25*e)+.045*e*sin(25*t+p),-.10*e+.05*e*sin(25*t+p+1.1),.17*e+.018*e*sin(25*t+p+2)))
    feet=[foot(.19,b,.3),foot(-.19,a,1)];e=max(a,b)
    hips=V((lean,.012*sin(2*q),.925-.02*e+.006*sin(25*t)*e))
    grip=hips+V((.31+.02*sin(7*t),-.14+.03*sin(12.5*t)*e,-.01));free=hips+V((-.33-.05*a-.02*sin(6*t),-.10+.04*sin(12.5*t+1)*e,.0+.05*a))
    r=you._bake(f,feet,hips,.06*sin(4*t),.03,grip,Q(Y,2.25+.08*sin(12.5*t)*e),free,-.9*lean,'ready',t,O+Z*1.3)
    for side,sign,k in (('L',1,b),('R',-1,a)):
        if k:_key(you.objects['Pivot.'+side],f,rotation=Q(Z,.16*sign)@Q(X,k*(.30+.28*sin(25*t))))
    return r

rest=bpy.data.objects.new('Ball rest',None);s.collection.objects.link(rest)
def idle(t,f,q,free=None,lower=0,crouched=0,watch=None,turn=0,grip=None,rot=None):
    """The server standing around: weight on one leg, paddle hanging."""
    b=sin(1.55*q+.5);hips=V((.055*b*(1-crouched),.012*sin(1.1*q),.90-.15*crouched+.008*sin(2.7*q)-.012*lower))
    lean=.03+.36*crouched+.03*lower
    grip=grip or hips+V((.31+.012*b,-.12+.02*sin(1.9*q),-.05-.03*lower));rot=rot or Q(Y,2.45+.10*sin(1.9*q+.4))
    free=free or hips+V((-.17,-.40,.20)).lerp(V((-.27,-.27,-.03)),lower)+V((0,0,.012*sin(2.7*q-.6)))
    return opp._bake(f,[V((.2,.04,0)),V((-.2,-.05,0))],hips,.05*b+.2*turn,lean,grip,rot,free,-.09*b,'ready',t,watch)
def nudge(p,f,yaw=0,nod=0,tilt=0):
    swivel,_=p.head;_key(swivel,f,rotation=Q(Z,yaw)@Q(X,nod)@Q(Y,tilt)@swivel.rotation_quaternion)
def carried(p,f):
    at=p.origin+p.facing@p.objects['Grip.R'].location+Z*.093;_key(ball,f,at,Q());return [ball.name,None,p.objects['Grip.R'].name]
def tug(t,f,q,at):
    """Ball parked on the flat paddle while the free hand fusses with the bill."""
    up=ease((t-at)/.42);work=ease((t-at-.38)/.12);wob=.02*sin(3.1*q)
    hips=V((.03*sin(1.55*q),0,.90+.008*sin(2.7*q)));grip=hips+V((.24,-.36,.10+.01*sin(2.1*q)))
    level=Q(Z,-.55)@Q(X,pi/2+wob*.5)@Q(Y,wob*.4)
    kick=work*sin(13*(t-at));yaw=.13*kick;tilt=.34+.05*work*sin(8.3*(t-at)+.5)
    def stand(f):return idle(t,f,q,free=hips+V((-.27,-.25,-.02)),grip=grip,rot=level,watch=world(opp,(-.02,-2.2,.95)))
    pose=stand(f);c,r=props.worn(opp,0,tilt);r=r@Q(Z,yaw)
    goal=local(opp,c+r@V((-.228,-.165,.012)));start=hips+V((-.27,-.25,-.02))
    path=start.lerp(goal,up)+V((-.16,-.10,0))*sin(pi*up);hand(opp,f,path)
    hat.location,hat.rotation_quaternion=c,r
    for prop in ('location','rotation_quaternion'):hat.keyframe_insert(data_path=prop,frame=f)
    at=world(opp,opp.objects['Grip.L'].location+level@V((0,.014+RADIUS,.235)))
    _key(rest,f,at-Z*.093);_key(ball,f,at,Q());return pose,[ball.name,None,rest.name]

# Sweat: beads leave the brow and fall under gravity.
beads=[];bead=next(o for o in s.objects if o.name=='Shell').data.copy();bead.materials.clear();bead.materials.append(bpy.data.materials['Aqua'])
for i in range(5):
    o=bpy.data.objects.new('Sweat',bead);s.collection.objects.link(o);beads.append(o)
def sweat(f,q,on):
    base=head(you) if on else V((0,0,-3))
    for i,o in enumerate(beads):
        a=(q*1.05+i*.37)%1.0;side=(-1,1,-1,1,1)[i];vel=V((side*(.42+.07*i),(-.25,.1,-.1,-.3,.05)[i],1.0+.1*i))
        at=base+V((side*.17,-.07,.07))+vel*a+Z*(-4.905*a*a)
        o.location=at if on and at.z>.02 else V((0,0,-3));o.scale=V((.011,.011,.017))
        for prop in ('location','scale'):o.keyframe_insert(data_path=prop,frame=f)

end=round((json.loads((out/'body.json').read_text())['duration']+.23)*fps)/fps
# Without a span, t is seconds since the cut; the last four run on the serve's own clock.
cuts=[(0,'wait'),(1.739,'ache'),(3.13,'stuck'),(4.383,'legs'),(6.052,'score'),(7.235,'nine'),(9.252,'cap'),
 (11.339,'yell'),(13.565,'stare'),(15.235,'date'),(16.66,'lower'),(18.991,'clock'),
 (21.565,'ref'),(22.887,'first'),(24.522,'again'),(26.087,'tech'),(28.243,'casual'),(29.287,'noref'),
 (31.026,'rise'),(32.835,'loose'),(34.435,'eyes'),
 (36.104,'swing',-.60,.14),(37.426,'low',-.50,.40),(38.4,'legs2',LAND-.80,LAND+.17),(39.652,'back',R-.50,R+.62),(end,'')]
PLAY={'swing','low','legs2','back'}
FIRST={'nine':.10,'again':.62}

def motion(j,t,f,u,q):
    for p in players:_key(p.objects['Grip.R'],f,rotation=Q())
    talk=.55+.45*abs(sin(11*t));beads_on=j in ('wait','ache','stuck','legs','yell','noref');worn=False
    if j in PLAY:
        if t<=0 or t<R:m=serve.sample(ball,t,f) if t<.62 else {'players':{},'ball':sent.bake(ball,t,f)}
        else:m={'players':{},'ball':ret.outgoing.bake(ball,t-R,f)}
        see=ball.location.copy();m['players'].update([receive(t,f,q,see if t>.1 else world(opp,opp.objects['Grip.L'].location) if t>-.6 else O+Z)])
        if len(m['players'])<2:
            w=ease((t-.62)/.3);sway=V((.03*w*sin(3*q),0,.012*w*sin(5*q)))
            m['players'].update([opp._bake(f,[V((.27,0,0)),V((-.27,0,0))],V((0,0,.82))+sway,.05*w*sin(3*q),.16,_READY+sway,Q(Y,.55),_OFF+sway,0,'ready',t,see)])
        path=m['ball'];pose=None
    else:
        # The receiver.
        up=0;call=0
        if j=='rise':
            up=ease((t-.42)/.95);over=max(0,t-1.3);up+=.055*exp(-4.5*over)*sin(9*over) if over else 0
        if j=='loose':mine=loose(t,f,q)
        elif j=='eyes':
            a=tall(q);mine=you._bake(f,*a[1:9],'ready',t,world(opp,(.3,-.3,.9)))
        else:
            mine=crouch(t,f,q,up=up if j=='rise' else .20*ease((t-.92)/.3) if j=='yell' else .20*(1-.35*ease((t-1.3)/.8)) if j=='lower' else 0,tremble=.75 if j in ('yell','lower') else 1)
        hips=you.objects['Hips'].location.copy()
        if j in ('yell','lower','stare','date'):
            # Hand up to call it, then slowly down when nobody cares.
            call=ease((t-.98)/.26) if j=='yell' else 1-ease((t-.75)/.9) if j=='lower' else 1
            jab=.035*exp(-3*max(0,t-1.2))*sin(16*max(0,t-1.2)) if j=='yell' else 0
            down=you.objects['Grip.R'].location.copy();top=hips+V((-.37,-.36,1.02+jab+.012*sin(3*q)))
            count=.05*ease((t-.1)/.2)*abs(sin(2*pi*t/.42))*(t<.9) if j=='yell' else 0
            goal=down.lerp(top,call)+V((-.16,-.16,0))*sin(pi*call)-Z*count
            if call>.02:hand(you,f,goal)
            else:_key(you.objects['Grip.R'],f,goal)
        # The server.
        path=None;gaze=H+Z*1.0
        if j in FIRST:
            free,flying,deep=routine(t,FIRST[j]);dip=.012*sin(2*pi*t/BEAT)
            if flying is not None:path=dribble.bake(ball,flying,f);gaze=ball.location.copy()
            else:gaze=world(opp,free)+Z*.09
            if j=='again':gaze=gaze.lerp(H+Z,1-ease((t-.1)/.3))
            pose=idle(t,f,q,free=free,crouched=deep+dip*3,watch=gaze)
            got=opp.objects['Grip.R'].location;assert flying is not None or t<FIRST[j] or (got-free).length<1e-4,('ball hand out of reach',t,got,free)
        elif j in ('cap','tech'):
            pose,path=tug(t,f,q,.16 if j=='cap' else .30);worn=True
        elif j=='ref':
            pose=idle(t,f,q,watch=gaze.lerp(O+V((3.2,1.6,1.5)),ease((t-.2)/.35)) if t<.55 else O+V((3.2,1.6,1.5)),turn=-.4*ease((t-.2)/.4))
        elif j=='first':
            pose=idle(t,f,q,lower=ease((t-.45)/.65),watch=O+V((3.2,1.6,1.5)).lerp(H+Z*.9,ease((t-.9)/.35)))
        else:
            look=world(opp,(-.17,-.5,1.0)) if j=='wait' else gaze
            pose=idle(t,f,q,watch=look,lower=.35 if j=='date' else 0)
            if j=='stare':nudge(opp,f,tilt=.16*ease((t-.55)/.35))
        if path is None:path=carried(opp,f)
        m={'players':dict([mine,pose]),'ball':path}
    if not worn:props.wear(hat,opp,f)
    props.bare(opp,f,True)
    yelling=ease((t-.98)/.12)*(1-ease((t-2.0)/.15)) if j=='yell' else 0
    if j=='yell' and t<.95:yelling=.5*abs(sin(2*pi*t/.42))
    props.mouth(you,f,'open',yelling)
    props.mouth(opp,f,'open',talk*ease((t-.1)/.1)*(1-ease((t-.95)/.12)) if j=='score' else 0)
    for p,phase in ((you,.4),(opp,1.5)):
        # Blink.
        w=max(0,1-abs((q+phase)%2.6-1.3)/.09);face=next(o for o in p.head[0].children if o.name.startswith('Face'))
        for eye in face.children:
            if eye.name.startswith('Eye'):eye.scale.z=1-.92*w;eye.keyframe_insert(data_path='scale',frame=f)
    sweat(f,q,beads_on);return m

def camera(j,t,u,f):
    def look(at,axis,dist,lens=44):
        offset=V(axis).normalized()*dist;cam.location=V(at)+offset;cam.rotation_quaternion=(-offset).to_track_quat('-Z','Y');cam.data.lens=lens
    def aim(eye,to,lens):look(to,V(eye)-V(to),(V(eye)-V(to)).length,lens)
    def at(x,y,z):return H+V((x,y,z))
    def his(x,y,z):return O+V((x,y,z))
    if j=='wait':aim((H.x-.35,14.0,2.25),(H.x+.22,H.y,.94),74)
    elif j=='ache':look(at(0,-.2,.50),(-.62,-1,.12),3.1)
    elif j=='stuck':look(at(.09,-.45,.84),(.45,-1,.02),2.15)
    elif j=='legs':look(at(.05,-.10,.12),(-.35,-1,.14),2.25)
    elif j=='score':look(his(0,0,1.18),(-.42,1,.02),2.35)
    elif j=='nine':look(his(.10,.22,.66),(.50,1,.10),3.15)
    elif j=='cap':look(his(.03,.12,1.20),(.42,1,.26),2.45)
    elif j=='yell':look(at(-.04,-.2,.90),(-.30,-1,.05),3.3)
    elif j=='stare':look(his(0,0,1.28),(-.10,1,.02),1.9)
    elif j=='date':look(his(.02,0,.84),(-.62,1,.12),3.7)
    elif j=='lower':aim((H.x-.55,14.0,2.0),(H.x+.32,H.y,.86),66)
    elif j=='clock':look(his(.10,.1,1.02),(.35,1,.06),2.9)
    elif j=='ref':look(his(-.03,0,1.22),(.25,1,.02),2.4)
    elif j=='first':look(his(.02,0,.89),(.55,1,.12),3.4)
    elif j=='again':look(his(.08,.22,.80),(-.55,1,.10),3.5)
    elif j=='tech':look(his(.04,.08,1.22),(-.40,1,.24),2.3)
    elif j=='casual':aim((4.75,-13.6,2.5),(3.72,O.y,.86),66)
    elif j=='noref':look(at(0,-.2,.55),(.28,-1,.24),3.0)
    elif j=='rise':
        # The only moving camera: it comes up with you.
        e=ease((t-.36)/1.15);look(at(0,-.12*(1-e),.50+.35*e),(-.45,-1,.10-.04*e),3.0+.7*e)
    elif j=='loose':look(at(0,0,.84),(.35,-1,.08),3.8)
    elif j=='eyes':aim((H.x+.05,14.0,2.05),(H.x+.45,H.y,.98),72)
    elif j=='swing':look(his(-.05,.1,.87),(.60,1,.12),3.5)
    elif j=='low':look(at(0,-.1,.80),(-.40,-1,.10),3.6)
    elif j=='legs2':aim((H.x+.3,12.6,2.0),(H.x+.44,H.y,.92),56)
    elif j=='back':look(at(.22,-.50,.72),(.86,-1,.16),4.0)
    cam.data.keyframe_insert(data_path='lens',frame=f)
    for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
def screen(pt):
    x,y,w=world_to_camera_view(s,cam,V(pt));return [round(1080*x),round(1920*(1-y)),round(w,3)]

s.frame_start=1;s.frame_end=round(end*fps);rows=[];samples=[]
for (start,j,*span),(stop,*_) in zip(cuts,cuts[1:]):
    i0=ceil(start*fps-1e-6);count=ceil(stop*fps-1e-6)-i0
    lo,hi=span or (0,(count-1)/fps);knots={0:lo,count-1:hi};live=j in PLAY
    if live:
        for h in (0,LAND,R):
            if lo<h<hi:knots[round((count-1)*(h-lo)/(hi-lo))]=h
    ids=sorted((set(knots) if live else {0,count-1})|{count//2});s.timeline_markers.new(j,frame=i0+1);was=None
    for i in (ids if proof else range(count)):
        low_=max(k for k in knots if k<=i);high=min(k for k in knots if k>=i);u=i/(count-1);f=i+i0+1
        t=knots[i] if i in knots else knots[low_]+(knots[high]-knots[low_])*(i-low_)/(high-low_)
        m=motion(j,t,f,u,(f-1)/fps);camera(j,t,u,f);s.frame_set(f)
        r=dict(frame=f,cut=f if proof else j,shot=j,u=u,t=t,motion=m,ball=screen(ball.location),
               head=screen(head(opp if j in ('score','cap','stare','date','clock','ref','first','tech') else you)),paddle=screen(opp.paddle.matrix_world@V((0,0,.24))),hand=screen(you.objects['Grip.R'].matrix_world.translation))
        if j=='legs':
            rig=you.objects['Climber | rig'];r['knees']=[screen(rig.matrix_world@rig.pose.bones['calf_'+k].head) for k in 'LR']
        if live:
            r['hit']='serve' if t==0 else 'return' if t==R else 'bounce' if t==LAND else ''
            if m['ball'][1]:
                path,at=(sent,t) if t<R else (ret.outgoing,t-R)
                r['trail']=[screen(path.at(at-.013*k)[0]) for k in range(11) if at-.013*k>=0]
        if j in FIRST:
            hits=int((t-FIRST[j]-FLOOR)//BEAT)+1;r['count']=max(0,hits);r['floor']=was is not None and r['count']>was;was=r['count']
        rows.append(r)
        if i in ids:samples.append(f-1)
assert proof or len(rows)==s.frame_end
check_take(s,rows);print('Checked',name,len(rows),flush=True)
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
render_poses()
