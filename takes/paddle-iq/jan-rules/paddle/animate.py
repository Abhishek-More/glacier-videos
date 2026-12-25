from pathlib import Path
from math import pi,sin,cos,atan2,hypot
import sys,json,bpy
from mathutils import Matrix
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
name,mode=sys.argv[-2:];proof=mode=='proof';assert out.name==name
sys.path[:0]=[str(out.parents[3]/'blender'),str(out.parent)]
from pickleball import V,Q,X,Y,Z,Flight,Shot,ease,check_take,_key,_READY,_OFF
from paddle_court import court
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,ball,player=court();fps=s.render.fps;assert fps==24
from props import band,shirt,mouth
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):obj.scale.z=2.2;obj.location.z*=2.2

# Facing the net (heading pi) the paddle hand is world -X and the free hand world +X.
# You stand on the right half, your partner on the left, so his paddle flies across to you.
rival=player((1.67,6.88,0),rival=True);you=player((3.9,-5.4,0),pi);ally=player((4.55,6.9,0),rival=True);mate=player((1.9,-5.4,0),pi)
players=[rival,you,ally,mate];band(you);shirt(mate);shirt(ally,(.97,.49,.055))

# His paddle: a free mango copy, always keyed in world space. The library's own one stays hidden.
spare=bpy.data.objects.new('Spare paddle',None);s.collection.objects.link(spare);spare.rotation_mode='QUATERNION'
for part in mate.paddle.children:
    copy=part.copy();copy.data=part.data.copy();copy.parent=spare;s.collection.objects.link(copy)
    for k,m in enumerate(copy.data.materials):
        swap={'Cobalt':'Mango','Lime':'Paper'}.get(m.name)
        if swap:copy.data.materials[k]=bpy.data.materials[swap]
    part.hide_render=part.hide_viewport=True
grip=bpy.data.materials['Graphite'].copy();grip.name='Pale grip'
next(n for n in grip.node_tree.nodes if n.type=='EMISSION').inputs[0].default_value=(.23,.34,.56,1)
for part in spare.children:
    if part.name.startswith('Grip'):part.data.materials[0]=grip
def put(f,at,turn):_key(spare,f,V(at),turn)

# ---- rigid paddle: gravity, tumble, floor contact with friction
COM=V((0,0,.185));MASS=.23;INERTIA=V((.0026,.0034,.0009))
HULL=[V((x,y,z))-COM for y in (-.0145,.0145) for x,z in ((-.122,.167),(-.033,.094),(.033,.094),(.122,.167),(.122,.315),(.095,.354),(-.095,.354),(-.122,.315))]
HULL+=[V((x,y,z))-COM for x in (-.02,.02) for y in (-.018,.018) for z in (-.087,.117)]
class Tumble:
    """Throw the paddle from two nearby poses, then let it fall, clatter and stop."""
    def __init__(self,before,after,gap,keep=1,spin=1):
        (p0,q0),(p1,q1)=before,after;a,b=p0+q0@COM,p1+q1@COM
        turn=q1@q0.inverted();turn=turn if turn.w>0 else -turn
        p,q=b.copy(),q1.copy();v=(b-a)/gap*keep;w=turn.axis*(turn.angle/gap)*spin
        self.v=v.copy();self.w=w.copy();self.states=[(p.copy(),q.copy())];self.knocks=[];dt=1/2400;last=-1;still=0;self.rest=None
        def inverse(t):
            l=q.inverted()@t;return q@V((l.x/INERTIA.x,l.y/INERTIA.y,l.z/INERTIA.z))
        for k in range(1,2400*4):
            v.z-=9.81*dt
            l=q.inverted()@w;I=V((INERTIA.x*l.x,INERTIA.y*l.y,INERTIA.z*l.z));w-=inverse(q@l.cross(I))*dt
            arms=[q@h for h in HULL];touch=[r for r in arms if p.z+r.z<0];low=0
            if touch:
                start=[(v+w.cross(r)).z for r in touch]
                hard=-min(start)
                if hard>.35 and k/2400-last>.05:self.knocks.append((k/2400,hard));last=k/2400
                total=[0]*len(touch)
                for _ in range(8):
                    for i,r in enumerate(touch):
                        u=v+w.cross(r);n=1/MASS+inverse(r.cross(Z)).cross(r).z
                        want=.32*-start[i] if start[i]<-.35 else 0
                        j=max(-total[i],(want-u.z)/n);total[i]+=j
                        v+=Z*(j/MASS);w+=inverse(r.cross(Z*j))
                        u=v+w.cross(r);flat=V((u.x,u.y,0))
                        if flat.length>1e-6 and total[i]>0:
                            d=flat.normalized();m=1/MASS+inverse(r.cross(d)).cross(r).dot(d)
                            j=min(flat.length/m,.42*max(j,0)+.42*MASS*9.81*dt/len(touch));v-=d*(j/MASS);w-=inverse(r.cross(d*j))
                low=min(p.z+r.z for r in touch)
            p+=v*dt;p.z-=low*.1
            if w.length:q=Q(w.normalized(),w.length*dt)@q
            still=still+1 if touch and v.length<.06 and w.length<.5 else 0
            if k%10==0:self.states.append((p.copy(),q.copy()))
            if still>120:break
        self.stop=k/2400
        assert still>120 and abs((q@Y).z)>.98,('paddle never lay flat',v,w,q@Y)
    def at(self,t):
        i=max(0,t)*240;k=min(int(i),len(self.states)-1);n=min(k+1,len(self.states)-1);w=min(1,i-k)
        p=self.states[k][0].lerp(self.states[n][0],w);q=self.states[k][1].slerp(self.states[n][1],w)
        return p-q@COM,q

# ---- one rally on one clock: partner hits at -R1, rival at 0, ball reaches you at T
def rise(flight,z):
    k=1
    while not (flight.at(k/240)[1].z>0 and flight.at((k-1)/240)[1].z<0):k+=1
    bounce=k/240
    while flight.at(k/240)[0].z<z:
        k+=1;assert flight.at(k/240)[1].z>0,('Ball never reaches the paddle',z)
    lo,hi=(k-1)/240,k/240
    for _ in range(30):
        m=(lo+hi)/2
        if flight.at(m)[0].z<z:lo=m
        else:hi=m
    return bounce,hi
def place(p,kind,flight,at):
    gap=flight.at(at)[0]-p.contact(kind);p.origin+=V((gap.x,gap.y,0))
z=rival.contact('drive').z
feed=Flight((2.05,6.3,z),(-.55,-10.6,7.3));_,AT=rise(feed,z);place(mate,'drive',feed,AT);MATE=mate.origin.copy()
SM=Shot(mate,'drive',(.2,-10.4,8.1),incoming=feed,arrival=AT);_,R1=rise(SM.outgoing,z);place(rival,'drive',SM.outgoing,R1);RIVAL=rival.origin.copy()
YOU=V((MATE.x+2.05,MATE.y+.05,0));you.origin=YOU.copy();T=1.1
start=rival.contact('drive');goal=you.contact('volley');vel=(goal-start)/T+Z*4.9
for _ in range(30):
    miss=goal-Flight(start,vel).at(T)[0]
    if miss.length<1e-6:break
    jac=Matrix([(Flight(start,vel+a*.01).at(T)[0]-Flight(start,vel).at(T)[0])/.01 for a in (X,Y,Z)]).transposed();vel+=jac.inverted()@miss
SR=Shot(rival,'drive',rival.facing.inverted()@vel,incoming=SM.outgoing,arrival=R1);assert (SR.outgoing.at(T)[0]-goal).length<1e-4
SV=Shot(you,'volley',(.4,-9.8,4.0),incoming=SR.outgoing,arrival=T)
# The last ball bounces first, so the closing swing is an ordinary groundstroke.
best=None
for k in range(40):
    vy=-8.2-.1*k;vx=(YOU.x-start.x)/1.6
    try:
        for _ in range(4):
            g=Flight(start,(vx,vy,8.1));_,at=rise(g,z);end_=g.at(at)[0];vx+=(YOU.x-.3-end_.x)/at
    except (AssertionError,ValueError):continue
    if best is None or abs(end_.y-(YOU.y+.5))<abs(best[1].y-(YOU.y+.5)):best=((vx,vy,8.1),end_)
SR2=Shot(rival,'drive',rival.facing.inverted()@V(best[0]),incoming=SM.outgoing,arrival=R1);B2,T2=rise(SR2.outgoing,z)
place(you,'drive',SR2.outgoing,T2);DR=you.origin.copy();SD=Shot(you,'drive',(.3,-11.6,6.2),incoming=SR2.outgoing,arrival=T2)
print('EX rally mate',MATE,'you',YOU,'last',DR,'rival',RIVAL,'R1',R1,'T',T,'T2',T2,'bounce',B2,'speed',vel.length,'pace',SM.pace,SR.pace,SV.pace,SR2.pace,SD.pace,flush=True)
def path(t,f,last=False):
    if last:return SR2.outgoing.bake(ball,t,f) if t<T2 else SD.outgoing.bake(ball,t-T2,f)
    if t<-R1:return feed.bake(ball,t+R1+AT,f)
    if t<0:return SM.outgoing.bake(ball,t+R1,f)
    return SR.outgoing.bake(ball,t,f) if t<T else SV.outgoing.bake(ball,t-T,f)

def hand(p,side):return p.origin+p.facing@p.objects['Grip.'+side].location
def held(p):
    # Where the library paddle sits in his left hand right now.
    return hand(p,'L'),p.facing@p.paddle.rotation_quaternion
# ---- the slip, at the end of his follow-through
SLIP=.078
def swung(t):
    mate.origin=MATE;mate.facing=Q(Z,pi);mate.stroke('drive',t,1,pace=SM.pace);return held(mate)
FLY=Tumble(swung(SLIP-.004),swung(SLIP),.004,.80,1.5);REST,RESTQ=FLY.at(99)
print('EX fly v',FLY.v,'w',FLY.w,'knocks',FLY.knocks,'stop',FLY.stop,'rest',REST,'blade',RESTQ@Z,'from you',REST-YOU,flush=True)
assert REST.y+.36<-2.134 and 3.048<REST.x<6.1

TIP=V((0,0,.335));SPARE=Q(Y,-.5)
def pose(p,f,t,feet,hips,turn,lean,grip,roll,free,shoulder,seen,kind='ready'):
    want=[V(grip),V(free)];r=p._bake(f,[V(x) for x in feet],V(hips),turn,lean,want[0].copy(),roll,want[1].copy(),shoulder,kind,t,seen)
    return r,max((p.objects['Grip.'+k].location-w).length for k,w in zip('LR',want))
STAND=((.27,0,0),(-.27,0,0))
def idle(p,t,f,kind='',w=0,amp=1,turn=0,seen=None):
    # Breath and weight shift run on film time, so slow motion never freezes a body.
    k=players.index(p);q=f/fps*2.7+1.9*k;sway=sin(q)*amp
    hips=V((.034*sway,.01*cos(.7*q)*amp,.82+(-.018+.014*cos(1.6*q))*amp))
    grip=_READY+V((.034*sway,.016*cos(q)*amp,(-.018+.03*sin(1.6*q+.5))*amp))
    free=_OFF+V((.03*sway,-.014*sin(q+.8)*amp,(-.018+.026*sin(1.6*q-.4))*amp));roll=.55+.09*sway;other=-.5-.08*sin(q+.7);lean=.16;tip=0
    if kind in ('both','panic'):
        grip+=V((.13,.03,.02))*w;free+=V((-.15,.01,.06))*w;roll+=.10*w;other-=.16*w
    if kind=='panic':lean-=.15*w;hips.y+=.05*w;grip+=V((.02,.03,.11))*w;free+=V((-.03,.02,.05))*w
    if kind=='show':
        a=w;b=ease((w-.45)*2.2);grip+=V((.12,-.03,.05+.15*b));free+=V((-.14,-.02,.08+.12*ease(a*2.6)*(1-.55*b)));roll-=.25*b;other+=.2*ease(a*2.6)*(1-.6*b)
    if kind=='empty':
        grip+=V((.21,-.06,-.02))*w;free+=V((-.22,-.03,.05))*w
    if kind=='stare':grip+=V((-.03,-.08,.24+.03*sin(q*2.1)))*w;free+=V((-.10,.05,-.12))*w;hips.z-=.02*w
    if kind=='point':free+=V((.02,-.31,.22+.025*sin(3*q)))*w;grip+=V((.20,.12,-.17))*w;lean+=.07*w;roll+=.3*w
    if kind=='pair':
        grip=V((.20,-.50,1.03))+V((.02*sway,0,.012*sin(1.6*q)));free=V((-.19,-.49,1.05))+V((.018*sway,0,.012*sin(1.6*q+1.3)));roll=.13+.05*sway;other=-.17-.05*sin(q+.7);tip=-.1
    r,_=pose(p,f,t,STAND,hips,.07*sway+.3*turn,lean,grip,Q(Y,roll)@Q(X,tip),free,.05*sway+.24*turn,seen or ball.location)
    return r,Q(Y,other)@Q(X,tip)
def carry(f,rot):put(f,hand(you,'R'),you.facing@rot)
def gaze(p,f,a,b,w,nod=0,down=.36):
    def angles(pt):
        v=p.facing.inverted()@(V(pt)-p.origin)-p.objects['Climber | rig'].pose.bones['head'].head
        return max(-1.1,min(1.1,atan2(v.x,-v.y))),max(-.45,min(down,atan2(-v.z,hypot(v.x,v.y))))
    (y0,p0),(y1,p1)=angles(a),angles(b);swivel,neutral=p.head
    _key(swivel,f,rotation=Q(Z,y0+(y1-y0)*w)@Q(X,p0+(p1-p0)*w+nod)@neutral)
def face(p):return p.origin+Z*1.38

# ---- picking it up
YAW=pi+.12;PF=Q(Z,YAW);GRAB=V((-.17,-.54,0));PO=REST-PF@GRAB;PO.z=0;PALM=V((0,0,.066-REST.z))
def pick(q,f,t):
    you.origin=PO;you.facing=PF
    down=ease((q+.80)/.62);up=ease((q-.16)/.72);low=down*(1-up);b=sin(2.6*f/fps)
    hips=V((.015*b-.03*low,.10*low,.81-.46*low+.008*b));lean=.16+1.06*low
    floor=PF.inverted()@(REST+PALM-PO)
    ready=_OFF+V((-.07,.0,.02+.012*b));over=V((-.24,-.44,.52))
    w=ease((q+.62)/.60);free=(ready.lerp(over,w)).lerp(over.lerp(floor,w),w)
    if q>=0:free=floor.copy()
    lift=ease((q-.10)/.80);free=free.lerp(ready+V((.0,-.05*(1-lift),0)),lift)
    grip=_READY.lerp(V((.40,.02,hips.z+.27)),low)
    r,miss=pose(you,f,t,((.26,-.20*1,0),(-.27,.20,0)),hips,.10*b*(1-low)-.16*low,lean,grip+V((.01*b,0,.01*b)),Q(Y,.55+.35*low),free,-.12*low,REST)
    if -.02<=q<=.12:assert miss<.004,('hand misses the grip',q,miss)
    if q<0:put(f,REST,RESTQ)
    else:put(f,hand(you,'R')-PALM*(1-lift),RESTQ.slerp(you.facing@SPARE,ease((q-.10)/.70)))
    gaze(you,f,REST,face(mate),ease((q-.75)/.4),down=.62)
    return r

# ---- handing it back, grip first
MID=V((3.05,MATE.y+.25,0));HALF=.64;ANG=1.12;MEET=V((MID.x-.17,MID.y+.44,1.06));OFFER=Q(Y,1.42)@Q(X,-.10)
def handoff(h,f,t):
    you.origin=MID+X*HALF;you.facing=Q(Z,pi+ANG);mate.origin=MID-X*HALF;mate.facing=Q(Z,pi-ANG)
    a=2.7*f/fps;b=sin(a);c=sin(a*.9+1.7);inv=you.facing.inverted();minv=mate.facing.inverted()
    out_=ease((h+1.15)/.75);take=ease((h+.58)/.58);go=ease((h-.20)/.55);free_=ease((h-.20)/.50)
    bob=V((.004*b,.006*c,.008*b))
    offer=MEET+bob-X*.02*ease(h/.18);near=you.origin+you.facing@V((-.17,-.40,.98))-OFFER@TIP+bob
    at=near.lerp(offer,out_);turn=OFFER
    ready=mate.origin+mate.facing@(_READY+V((.02,.0,.012*c)));at=at.lerp(ready,go)+Y*.06*sin(pi*go);turn=turn.slerp(mate.facing@Q(Y,.55),go)
    yours=at+turn@TIP
    if h>.20:yours=(offer+OFFER@TIP).lerp(you.origin+you.facing@(_OFF+V((-.05,.02,-.05+.012*b))),free_)
    his=at if h>=0 else (mate.origin+mate.facing@V((.20,-.36,.99+.012*c))).lerp(at,take)
    lead=take*(1-go);push=out_*(1-free_)
    r,m1=pose(you,f,t,STAND,(.016*b-.03*push,-.05*push,.815+.008*b-.012*push),-.05*b+.10*push,.16+.05*push,(.29,-.24,.90+.012*c),Q(Y,.85+.05*b),inv@(yours-you.origin),.09*push,face(mate))
    o,m2=pose(mate,f,t,STAND,(.016*c+.02*lead,-.05*lead,.815+.008*c-.01*lead),.04*c-.08*lead,.16+.05*lead,minv@(his-mate.origin),Q(Y,.55),(-.20,-.31,.98+.016*b),-.08*lead,face(you))
    if h<=.2:assert m1<.004,('your hand leaves the blade',h,m1)
    if h>=0:assert m2<.004,('his hand misses the grip',h,m2)
    put(f,at,turn)
    gaze(you,f,face(mate),at,ease((h+.95)/.35)*(1-ease((h-.45)/.35)));gaze(mate,f,face(you),at,ease((h+.80)/.3)*(1-ease((h-.62)/.35)))
    return [r,o]

# ---- letting it fall behind you
def swing_back(q,f,t):
    you.origin=DR;you.facing=Q(Z,pi);b=sin(2.6*f/fps)
    w=ease((q+.36)/.62);back=ease((q-.20)/.50);w2=w*(1-back)
    A=_OFF+V((-.06,.0,-.02));B=V((-.33,.30,.84))
    free=A.lerp(B,w2)+V((-.09,0,-.10))*sin(pi*w2)
    hips=V((.014*b+.03*w2,-.02*w2,.80+.008*b-.02*w2));grip=_READY+V((.03+.05*w2,-.05*w2,.012*b))
    r,_=pose(you,f,t,STAND,hips,-.20*w2+.04*b,.17+.03*w2,grip,Q(Y,.55+.06*b),free,-.24*w2,ball.location)
    return r,SPARE.slerp(Q(X,-1.72)@Q(Z,.10),ease((q+.50)/.60))
def back_pose(q):
    _,rot=swing_back(q,1,0);return hand(you,'R'),you.facing@rot
DROP=Tumble(back_pose(-.004),back_pose(0),.004,1,.7);SPOT,SPOTQ=DROP.at(99)
print('EX drop v',DROP.v,'w',DROP.w,'knocks',DROP.knocks,'stop',DROP.stop,'rest',SPOT-DR,'blade',SPOTQ@Z,flush=True)
assert SPOT.y<DR.y-.35 and (SPOT+SPOTQ@TIP).y<DR.y-.3,'it must land behind you'

# Sweat: a few drops off his empty hand, in free fall.
drops=[]
for k in range(5):
    d=bpy.data.objects.new(f'Drop {k}',next(o for o in ball.children if o.name.startswith('Shell')).data.copy());s.collection.objects.link(d)
    d.data.materials[0]=bpy.data.materials['Chalk'];d.scale=V((.013,.013,.019))*(1-.09*(k%3));d.rotation_mode='QUATERNION';drops.append(d)

# start, shot, rally clock from/to, action clock from/to
cuts=[(0,'hook',T-.166,T-.075,0,0),(1.32,'hook2',T-.088,T-.022,0,0),(3.20,'two',.15,.45,0,0),(4.80,'none',.2,.5,0,0),
 (6.40,'coming',.60,T-.045,0,0),(8.42,'flew',-R1-.24,-R1+.50,0,0),(9.18,'fly',-R1+.50,-R1+1.67,0,0),(10.30,'sweaty',-R1+.6,-R1+1.0,0,0),
 (11.34,'pick',.1,.5,-.80,1.38),(13.50,'jan',.1,.4,-1.35,-.30),(14.96,'allowed',.2,.45,-.62,.10),
 (16.35,'grab',.1,.5,-.52,.40),(17.77,'rally',-.22,.62,.45,1.5),(18.78,'back',.3,.5,-.16,.88),(19.83,'hit',T-.62,T+.42,0,0),(21.0,'both',T-.12,T+.055,0,0),
 (22.33,'fault',T+.75,T+1.0,0,0),(23.44,'swap',.2,.5,0,0),(25.74,'over',.1,.7,-.80,.72),
 (27.20,'notime',.20,.75,0,0),(28.07,'drop',.30,.95,-.52,.95),(29.54,'away',.62,B2+.12,0,0),(30.71,'one',T2-1.10,T2-.24,0,0),(32.17,'swing',T2-.27,T2+.50,0,0)]
end=round((json.loads((out/'body.json').read_text())['duration']+.23)*fps)/fps
cuts.append((end,)+('',)*5)
LAST={'notime','drop','away','one','swing'};HELD={'hook','hook2','two','none','coming','hit','both','fault','swap','notime'}

def motion(j,t,f,u,q):
    you.origin=(DR if j in LAST else YOU).copy();mate.origin=MATE.copy();you.facing=mate.facing=Q(Z,pi);rival.origin=RIVAL.copy()
    if j in ('hook','hook2'):mate.origin=YOU+V((-1.2,-.3,0))
    m={'ball':path(t,f,j in LAST),'players':{}};done=m['players'];say={}
    if -.6<t<.6:done.update([rival.stroke('drive',t,f,watch=ball.location,pace=(SR2 if j in LAST else SR).pace)])
    mt=t+R1
    if j in ('flew','fly'):
        done.update([mate.stroke('drive',mt,f,watch=ball.location if mt<.12 else FLY.at(mt-SLIP)[0],pace=SM.pace)])
        put(f,*(held(mate) if mt<SLIP else FLY.at(mt-SLIP)))
        done.update([idle(you,t,f,seen=ball.location if mt<.2 else FLY.at(mt-SLIP)[0])[0]])
    if j in ('pick','grab','rally'):done.update([pick(q,f,t)])
    if j in ('jan','allowed','back','over'):done.update(handoff(q,f,t))
    if j in ('hit','both'):
        done.update([you.stroke('volley',t-T,f,watch=ball.location,pace=SV.pace)])
        carry(f,Q(Y,-.62-.06*sin(3*f/fps)))
    if j=='drop':
        r,rot=swing_back(q,f,t);done.update([r]);put(f,*((hand(you,'R'),you.facing@rot) if q<0 else DROP.at(q)))
    if j in ('away','one','swing'):
        put(f,SPOT,SPOTQ)
        if t>T2-.6:done.update([you.stroke('drive',t-T2,f,watch=ball.location,pace=SD.pace)])
        else:done.update([idle(you,t,f)[0]])
    if you.paddle.name not in done:
        kind={'hook':'both','hook2':'panic','two':'show','none':'both','coming':'both','fault':'both','swap':'pair','notime':'panic'}.get(j,'')
        w={'two':u,'hook2':.35+.65*ease(u*1.4),'notime':ease((u-.3)*3)}.get(j,1);r,rot=idle(you,t,f,kind,w);done.update([r])
        if j in HELD:carry(f,rot)
        L=hand(you,'L')+you.facing@V((.03,-.22,.16));R=hand(you,'R')+you.facing@V((-.03,-.22,.16))
        if j=='two':gaze(you,f,R,L,ease((u-.42)/.22))
        if j=='swap':
            a=ease((u-.20)/.16)-ease((u-.55)/.16);gaze(you,f,L,R,a)
        if j=='notime':gaze(you,f,face(mate),ball.location,ease((u-.22)/.2))
    if mate.paddle.name not in done:
        kind,w,seen={'none':('empty',ease((u-.02)*3),None),'sweaty':('stare',ease(.35+u*2),None),'hook':('empty',.55,None),'hook2':('empty',.8,None),
            'coming':('empty',.6,None),'swing':('',0,None)}.get(j,('empty',.35,None))
        done.update([idle(mate,t,f,kind,w,seen=seen)[0]])
        if j=='none':gaze(mate,f,hand(mate,'L'),face(you),ease((u-.42)/.2),.0)
        if j=='sweaty':gaze(mate,f,hand(mate,'L')+Z*.05,REST,ease((u-.66)/.2))
        if j in ('pick','rally'):gaze(mate,f,REST,face(you),ease((q-.5)/.4))
        if j in ('hook','hook2'):gaze(mate,f,ball.location,face(you),.55)
    if j=='sweaty':put(f,REST,RESTQ)
    if j=='fault':
        done.update([idle(rival,t,f,'point',ease(.3+u*3),seen=RIVAL+V((-1.1,-2.4,1.35)))[0]]);say[rival]=('open',.35+.65*abs(sin(f*.55)))
    for p in players:
        if p.paddle.name not in done:done.update([idle(p,t,f)[0]])
    if j in ('hook','hook2','notime','coming'):say[you]=('open',ease(u*3) if j=='notime' else 1)
    if j=='sweaty':say[mate]=('open',.55)
    for p in (rival,you,mate):mouth(p,f,*say.get(p,('neutral',1)))
    for k,d in enumerate(drops):
        a=(f/fps*1.0+k*.084)%.42;_key(d,f,hand(mate,'L')+V((.035*sin(2.4*k),.035*cos(2.4*k),-.055-4.905*a*a)) if j=='sweaty' and a<.40 else V((0,0,-1)))
    return m

def camera(j,t,u,f):
    def aim(eye,to,lens=44):
        to,eye=V(to),V(eye);cam.location=eye;cam.rotation_quaternion=(to-eye).to_track_quat('-Z','Y');cam.data.lens=lens
    def on(o,to,eye,lens=44):aim(V(o)+V(eye),V(o)+V(to),lens)
    M=(YOU+MATE)/2
    if j=='hook':on(YOU,(-.48,0,.84),(-.40,3.85,1.95),32)
    elif j=='hook2':on(YOU,(-.02,.2,1.12),(-.85,2.55,1.45),34)
    elif j=='two':on(YOU,(0,0,1.02),(-.35,3.1,1.15),41)
    elif j=='none':on(MATE,(0,0,.98),(.6,3.0,1.15),42)
    elif j=='coming':on(YOU,(-.05,1.5,1.42),(.10,-2.0,1.80),36)
    elif j=='flew':on(MATE,(.04,.2,1.24),(1.2,3.7,1.35),32)
    elif j=='fly':
        # Follow a smoothed version of the flight, ending low beside the resting paddle.
        w=u*u*(3-2*u);g=sum((FLY.at(t+R1-SLIP+.055*n)[0] for n in range(-3,4)),V((0,0,0)))/7
        aim(g+V((.35,2.7,.55)).lerp(V((-.35,1.45,.85)),w),g+V((0,-.05,-.02)),36)
    elif j=='sweaty':on(MATE,(.0,0,1.20),(.45,2.1,1.30),44)
    elif j=='pick':on(PO,(.02,.25,.66),(-1.0,3.5,.95),42)
    elif j=='jan':on(MID,(0,.15,.84),(-.3,4.0,1.3),38)
    elif j=='allowed':aim(MEET+V((.30,2.3,.50)),MEET+V((.15,0,.10)),35)
    elif j=='grab':aim(REST+V((-.75,1.5,.62)),REST+V((.02,-.10,.30)),37)
    elif j=='rally':on(PO,(-.60,1.6,.95),(.55,-2.7,1.85),31)
    elif j=='back':on(MID,(.10,.1,1.0),(.95,3.0,1.45),34)
    elif j=='hit':on(YOU,(-.02,.1,.95),(-1.1,3.3,1.25),40)
    elif j=='both':on(YOU,(.0,.28,1.12),(-1.5,2.1,1.5),38)
    elif j=='fault':on(RIVAL,(-.05,-.22,1.05),(-2.15,-2.35,1.25),42)
    elif j=='swap':on(YOU,(0,0,1.12),(.12,2.7,1.2),44)
    elif j=='over':on(MID,(.10,.1,.90),(1.5,3.3,1.8),38)
    elif j=='notime':on(DR,(0,0,1.10),(-.45,3.15,1.25),43)
    elif j=='drop':on(DR,(.1,-.25,.70),(3.3,-1.3,1.10),36)
    elif j=='away':on(DR,(.15,.15,.10),(1.2,-3.1,3.1),29)
    elif j=='one':on(DR,(-.02,0,.90),(.7,3.3,1.1),41)
    elif j=='swing':on(DR,(-.18,.15,.90),(-1.0,3.3,1.1),40)
    cam.data.keyframe_insert(data_path='lens',frame=f)
    for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
def screen(pt):
    x,y,z=world_to_camera_view(s,cam,V(pt));return [round(1080*x),round(1920*(1-y)),round(z,3)]
s.frame_start=1;s.frame_end=round(end*fps);rows=[];samples=[]
for (start,j,lo,hi,q0,q1),(stop,*_) in zip(cuts,cuts[1:]):
    i0=round(start*fps);count=round(stop*fps)-i0;knots={0:lo,count-1:hi}
    for h in ((0,T2) if j in LAST else (-R1,0,T)):
        if lo<h<hi:knots[round((count-1)*(h-lo)/(hi-lo))]=h
    ids=sorted(set(knots)|{count//2});s.timeline_markers.new(j,frame=i0+1);knock=0
    for i in (ids if proof else range(count)):
        low=max(k for k in knots if k<=i);high=min(k for k in knots if k>=i);u=i/(count-1);f=i+i0+1;q=q0+(q1-q0)*u
        t=knots[i] if i in knots else knots[low]+(knots[high]-knots[low])*(i-low)/(high-low)
        m=motion(j,t,f,u,q);camera(j,t,u,f);s.frame_set(f)
        r=dict(frame=f,cut=f if proof else j,shot=j,u=u,t=t,q=q,motion=m,ball=screen(ball.location),
               hit=any(k in ('drive','volley') and x==0 for k,x,_ in m['players'].values()))
        _,launch,sec=m['ball'];flight=Flight(*launch)
        r['trail']=[screen(flight.at(sec-.012*k)[0]) for k in range(11) if sec-.012*k>=0]
        clock=t+R1-SLIP if j in ('flew','fly') else q if j=='drop' else None
        if clock is not None:
            n=sum(a<=clock for a,_ in (DROP if j=='drop' else FLY).knocks)
            if n>knock and i:r['knock']=(DROP if j=='drop' else FLY).knocks[n-1][1]
            knock=n
        rows.append(r)
        if i in ids:samples.append(f-1)
assert proof or len(rows)==s.frame_end
check_take(s,rows);print('Checked',name,len(rows),flush=True)
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
render_poses()
