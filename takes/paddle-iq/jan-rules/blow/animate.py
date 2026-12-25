from pathlib import Path
from math import pi,sin,cos,exp
import sys,json,bpy
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
name,mode=sys.argv[-2:];proof=mode=='proof';assert name==out.name
sys.path[:0]=[str(out.parents[3]/'blender'),str(out.parent)]
from pickleball import V,Q,X,Y,Z,RADIUS,Flight,Shot,ease,check_take,_key,_READY,_OFF,_FEET
from paddle_court import court
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,ball,player=court();fps=s.render.fps;assert fps==24
import props
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):obj.scale.z=2.2;obj.location.z*=2.2
you=player((5,1,0));opp=player((0,0,0),pi,rival=True);players=[you,opp];props.band(you)
hat=props.cap('Paper','Coral')
FACE={p:next(o for o in p.head[0].children if o.name.startswith('Face')) for p in players}
LIPS=V((0,-.182,-.06));up=bpy.context.view_layer.update
end=round((json.loads((out/'body.json').read_text())['duration']+.23)*fps)/fps

# The rival dinks from behind the kitchen line. OUT drifts past the sideline untouched; IN drops into the kitchen.
opp.origin=V((4.2,-1.65,0))-V((*opp.contact('dink').xy,0));RIVAL=opp.origin.copy()
def dink(p,vel,spin,**kw):return Shot(p,'dink',p.facing.inverted()@V(vel),spin,**kw)
feed=lambda p:p.flight('dink',(-.4,4.2,-1.6))
def bounce(flight):
    k=1
    while not (flight.at(k/2400)[1].z>0 and flight.at((k-1)/2400)[1].z<0):k+=1
    return k/2400
def when(flight,z,start):
    k=round(start*2400)
    while flight.at(k/2400)[0].z>z or flight.at(k/2400)[1].z>0:k+=1
    return k/2400
A=dink(opp,(3.0,4.2,3.6),(-8,0,0),incoming=feed(opp));OUT=A.outgoing;LAND=bounce(OUT);MARK=OUT.at(LAND)[0]
B=dink(opp,(.95,2.95,5.45),(-8,0,0),incoming=feed(opp));IN=B.outgoing;DROP=bounce(IN);SPOT=IN.at(DROP)[0]
assert MARK.x-RADIUS>6.096+.1 and 0<MARK.y<2.134,MARK
assert SPOT.x<5.9 and 0<SPOT.y<2.0,SPOT

# Poses in player space: hips, twist, lean, grip, blade rotation, free hand, shoulder turn.
def mixpose(a,b,w):return tuple(p.slerp(q,w) if isinstance(p,Q) else p+(q-p)*w for p,q in zip(a,b))
def path3(a,m,b,w):return mixpose(mixpose(a,m,min(1,2*w)),mixpose(m,b,w),w)
FEET=[V((.27,.05,0)),V((-.27,-.05,0))]
BLOW=(V((0,.17,.665)),0,1.17,V((.44,-.04,.64)),Q(Z,.95)@Q(Y,2.0),V((-.31,-.27,.50)),0)
WIDE=(V((0,.05,.77)),0,.5,V((.62,-.13,1.10)),Q(Z,.3)@Q(Y,1.2),V((-.62,-.15,1.02)),.05)
UP=(V((0,0,.865)),.04,.02,V((.37,-.14,1.80)),Q(Y,.25),V((-.41,-.08,1.76)),0)
DOWN=(V((.02,.01,.835)),-.04,.17,V((.41,-.11,.83)),Q(Z,-.2)@Q(Y,2.35),V((-.36,-.15,.80)),0)
FAN=(V((0,.06,.775)),0,.40,V((.36,-.47,.93)),Q(Y,-.62),V((-.33,.15,.85)),0)
CAP=(V((0,.06,.79)),0,.34,V((.45,-.06,.83)),Q(Z,.4)@Q(Y,2.3),V((-.17,-.40,1.02)),0)
SHOW=(V((.01,.02,.83)),.06,.14,V((.44,-.09,.84)),Q(Z,.2)@Q(Y,2.35),V((-.33,-.36,1.13)),.05)
def hands(p,f,sides='LR'):
    """Turn each glove in line with its forearm. The palm, and so the paddle, stays where the pose put it."""
    bones=p.objects['Climber | rig'].pose.bones
    for side in sides:
        g=p.objects['Grip.'+side];off=p.objects['Wrist.'+side].location.copy();palm=g.location.copy()
        for _ in range(6):
            up();shoulder=bones['upperarm_'+side].head;turn=off.rotation_difference(bones['lowerarm_'+side].head-g.location)
            far=palm+turn@off-shoulder;g.rotation_quaternion=turn
            g.location=palm+far*(min(1,p.arm/far.length)-1)
        _key(g,f,g.location,g.rotation_quaternion)
        if side=='L':_key(p.paddle,f,rotation=turn.inverted()@p.paddle.rotation_quaternion)
    up()
def straight(p,f):
    for side in 'LR':_key(p.objects['Grip.'+side],f,rotation=Q())
def bake(p,f,t,pose,q,amp=1,feet=FEET):
    """Breath and weight shift run on film time, so slow motion never freezes a body."""
    hips,twist,lean,grip,rot,free,shoulder=pose;w=sin(q*2.6)*amp;b=sin(q*4.1+.6)*amp
    d=V((.016*w,.006*cos(1.7*q)*amp,.007*b))
    straight(p,f);r=p._bake(f,feet,hips+d,twist+.03*w,lean+.012*b,grip+d*1.3+V((0,.008*b,.010*sin(3.3*q)*amp)),
        rot@Q(Y,.04*w),free+d+V((.006*w,0,.009*sin(3.7*q+1)*amp)),shoulder+.02*w,'ready',t,None)
    hands(p,f);return r
def look(p,f,target,roll=0):
    """Turn the head itself, so a bent-over neck can still face the ball."""
    up();sw=p.head[0];face=FACE[p];d=V(target)-face.matrix_world.translation
    parent=sw.matrix_world.to_quaternion()@sw.rotation_quaternion.inverted()
    _key(sw,f,rotation=parent.inverted()@d.to_track_quat('-Y','Z')@Q(Y,roll)@face.rotation_quaternion.inverted());up()
def puff(q):
    """One long blow and a quick breath in, repeating. Full strength on frame 1."""
    k=(q/1.42+.12)%1
    return ease(k/.1)*(1-ease((k-.72)/.12))
def blowing(f,t,origin,facing,q,extra=0,amp=1):
    you.origin,you.facing=origin.copy(),facing;e=puff(q)
    pose=(BLOW[0]+V((0,-.012*e,.012*(1-e))),0,BLOW[2]-.05*(1-e)+extra,*BLOW[3:])
    return bake(you,f,t,pose,q,amp),e
GAP=.20
def station(flight,heading):
    """Stand so the ball drifts past your lips. The flight is never bent to meet the mouth."""
    face=Q(Z,heading);you.origin=V((0,0,0));you.facing=face;fwd=face@-Y;at=V((0,0,0));tb=.6
    for _ in range(4):
        blowing(1,0,at,face,.3,amp=0);mid=FACE[you].matrix_world.translation.copy();look(you,1,mid+fwd*2-Z*.3)
        m=FACE[you].matrix_world@LIPS;tb=when(flight,m.z-.012,.3);gap=flight.at(tb)[0]-m-fwd*GAP;at=at+V((gap.x,gap.y,0))
    return at,face,tb
OA,HA,TA=station(OUT,pi/2+.06)
OB,HB,TB=station(IN,pi/2-.12)
fa=HA@-Y
def reach(flight,z,ahead,face,side=0):
    t=when(flight,z,.3);p=flight.at(t)[0]-face@V((side,-ahead,0));return V((p.x,p.y,0)),t
HF=Q(Z,pi/2-.05);OF,TF=reach(OUT,1.0,.87,HF,.04)
HH=Q(Z,pi/2+.15);OH,TH=reach(OUT,1.0,1.16,HH,-.12)
print('OUT lands',MARK,LAND,'IN lands',SPOT,DROP,'blow',OA,TA,OUT.at(TA)[0],'IN blow',OB,TB,'fan',OF,TF,'hat',OH,TH,flush=True)
for o,h in ((OA,HA),(OB,HB),(OF,HF),(OH,HH)):
    for foot in FEET:
        c=o+h@foot;assert 0<c.y-.12 and c.y+.12<2.134 and c.x+.14<6.096,('shoe not in the kitchen',c)
# Hitting it: stand where the bounce comes up.
z=you.contact('dink').z;you.facing=Q();RISE=DROP
while IN.at(RISE)[0].z<z:
    RISE+=1/2400;assert IN.at(RISE)[1].z>0,('bounce too low',IN.at(RISE)[0].z,z)
you.origin=V((0,0,0));c=IN.at(RISE)[0]-you.contact('dink');OHIT=V((c.x,c.y,0));you.origin=OHIT.copy()
HIT=dink(you,(-.35,-3.9,3.35),(8,0,0),incoming=IN,arrival=RISE);BACK=HIT.outgoing;BLAND=bounce(BACK)
q=BACK.at(BLAND)[0];assert -2.134<q.y<0 and 0<q.x<6.096,q
STEP=(-.36,.42);OS=V((4.95,1.32,0));HS=Q(Z,.30)
print('hit',RISE,OHIT,'back lands',q,flush=True)

cuts=[(0,'grab',TA-.042,TA-.006),(1.74,'cheeks',TA-.016,TA+.012),(3.13,'wide',TA-.03,TA+.014),(4.66,'candle',TA-.012,TA+.018),
 (5.70,'front',TA-.012,TA+.012),(7.30,'work',TA+.012,TA+.062),(8.49,'follow',TA+.05,LAND-.035),(10.16,'land',LAND-.05,LAND+.15),
 (11.34,'stand',LAND+.2,LAND+.65),(13.57,'point',LAND+.65,LAND+.85),(14.64,'caught',LAND+.85,LAND+1.1),(15.86,'fault',LAND+1.1,LAND+1.3),
 (16.90,'live',TA-.05,TA+.016),(19.41,'wave',TF-.10,TF+.05),(20.94,'paddle',TF-.045,TF+.035),(22.05,'hat',TH-.05,TH+.035),
 (23.23,'hatwide',TH-.045,TH+.045),(24.83,'says',LAND+.3,LAND+.9),(26.16,'moves',TB-.16,DROP+.07),(28.31,'trying',TA-.014,TA+.014),
 (29.50,'look',0,.46),(30.99,'back',.30,LAND-.10),(32.56,'letland',LAND-.10,LAND+.14),(33.67,'drop',DROP-.26,DROP+.06),(34.71,'hit',RISE-.18,RISE+.36),(end,'',0,0)]
INSIDE={'moves','drop','hit'};BLOWING={'grab','cheeks','wide','candle','front','work','follow','live','trying'};HATS={'hat','hatwide','says'}

def holdcap(f,towards,crown):
    """The bill is pinched in the free hand; `towards` runs from hand to crown, `crown` is the cap's top."""
    up();hand=you.objects['Grip.R'].matrix_world.translation;y=towards.normalized();zc=(crown-y*crown.dot(y)).normalized()
    from mathutils import Matrix
    r=Matrix((y.cross(zc),y,zc)).transposed().to_quaternion()
    hat.location=hand-r@V((0,-.272,.012));hat.rotation_quaternion=r
    for prop in ('location','rotation_quaternion'):hat.keyframe_insert(data_path=prop,frame=f)

def rival(j,t,f,q,dt):
    opp.origin=RIVAL.copy();opp.facing=Q(Z,pi)
    if j in ('point','caught','fault'):
        v=OA-RIVAL;opp.facing=Q(Z,pi-.10);w=ease(dt*3.4+.25) if j=='point' else 1
        jab=.5+.5*sin(q*7.5);free=V((-.30,-.30,1.10)).lerp(V((-.13,-.56-.07*jab,1.33+.05*jab)),w)
        r=bake(opp,f,t,(V((0,-.02,.83)),.14*w,.12,V((.33,-.24,.93)),Q(Y,.95),free,.10*w),q)
        look(opp,f,OA+Z*1.5);props.mouth(opp,f,'open',.35+.65*abs(sin(q*8)) if j=='point' else .4);return r
    props.mouth(opp,f);straight(opp,f)
    if t<=.62:r=opp.stroke('dink',t,f,watch=ball.location,pace=(B if j in INSIDE else A).pace);hands(opp,f);return r
    w=ease((t-.62)/.3);r=bake(opp,f,t,(V((0,0,.82)),0,.16,_READY,Q(Y,.55),_OFF,0),q,w,_FEET)
    look(opp,f,ball.location);return r

def motion(j,t,f,u):
    q=(f-1)/fps;dt=q-START[j];flight=IN if j in INSIDE else OUT;info={}
    if j=='hit' and t>RISE:path=BACK.bake(ball,t-RISE,f)
    else:path=flight.bake(ball,t,f) if t>=0 else (B if j in INSIDE else A).incoming.bake(ball,t,f)
    kind=('neutral',1);hide=j not in HATS
    if j in BLOWING|{'land','moves'}:
        o,h,tb,fl=(OB,HB,TB,IN) if j=='moves' else (OA,HA,TA,OUT)
        pose,e=blowing(f,t,o,h,q)
        m=fl.at(tb)[0];look(you,f,m.lerp(ball.location,.35 if t<tb else .7) if j!='land' else ball.location,.05*sin(q*2.1))
        if j=='land':e=0
        kind=('blow',.3+.7*e) if j!='land' else ('neutral',1)
        info['puff']=e
    elif j=='stand':
        w=ease(dt/.62);you.origin,you.facing=OA.copy(),HA
        pump=ease((dt-.7)/.2)*sin(2*pi*(dt-.7)/.62)
        P=path3(BLOW,WIDE,UP,w);P=(P[0]+V((.03*pump,0,-.035*abs(pump))),P[1]+.09*pump,P[2],P[3]+V((.03*pump,-.02*pump,-.08+.08*cos(2*pi*max(0,dt-.7)/.62)))*ease((dt-.7)/.2),P[4]@Q(Y,.14*pump),P[5]+V((.03*pump,0,.07*pump-.04*ease((dt-.7)/.2))),P[6]+.06*pump)
        pose=bake(you,f,t,P,q);look(you,f,MARK.lerp(OA+HA@V((.5,-3,1.75)),ease((dt-.25)/.45)),-.10*pump);kind=('open',ease((dt-.5)/.25))
    elif j in ('point','caught','fault'):
        k=max(0,dt-.22) if j=='caught' else 9;w=ease(k/.72);s1=exp(-4*max(0,k-.6))*sin(9*max(0,k-.6))
        you.origin,you.facing=OA.copy(),Q(Z,-.06)
        P=UP if j=='point' else path3(UP,WIDE,DOWN,w)
        P=(P[0]+V((0,0,-.012*s1)),P[1],P[2]+.03*s1,P[3]+V((.03,.03,0))*s1,P[4]@Q(Y,.12*s1),P[5]+V((-.02,.035,0))*s1,P[6])
        pose=bake(you,f,t,P,q)
        eye=RIVAL+Z*1.55;down=ease((dt-.42)/.4) if j=='fault' else 0
        look(you,f,eye.lerp(you.origin+V((.25,-1.2,.35)),down),.10*down)
    elif j in ('wave','paddle'):
        you.origin,you.facing=OF.copy(),HF;a=2*pi*1.55*q;w=sin(a)
        P=(FAN[0]+V((0,-.012*w,0)),.05*w,FAN[2]+.02*w,FAN[3]+V((-.05*w,-.075*w,.02*cos(a))),Q(Z,.22-.55*sin(a-.45))@Q(X,.10+.34*sin(a-.45))@FAN[4],FAN[5]+V((0,.03*w,0)),.07*w)
        pose=bake(you,f,t,P,q);look(you,f,ball.location)
    elif j in ('hat','hatwide'):
        you.origin,you.facing=OH.copy(),HH;a=2*pi*1.5*q;w=sin(a)
        P=(CAP[0]+V((0,-.012*w,0)),-.05*w,CAP[2]+.02*w,CAP[3]+V((0,.02*w,0)),CAP[4],CAP[5]+V((.01*w,-.035*w,.015*cos(a))),-.06*w)
        pose=bake(you,f,t,P,q);look(you,f,ball.location);flap=.05+.40*sin(a-.5)
        # Swing from the wrist: the crown lags the hand.
        holdcap(f,HH@V((.10,-cos(flap),sin(flap))),HH@V((0,sin(flap),cos(flap))))
    elif j=='says':
        you.origin,you.facing=OH.copy(),HH;w=sin(q*3)
        pose=bake(you,f,t,(SHOW[0],SHOW[1]+.03*w,*SHOW[2:]),q)
        holdcap(f,HH@V((.93,-.28,.10+.05*w)),HH@V((-.08,-.20,1)))
        look(you,f,hat.location.lerp(OH+HH@V((.1,-3,1.55)),ease((dt-.62)/.22)),.07*ease((dt-.62)/.3))
    elif j in ('look','back','letland'):
        straight(you,f)
        you.origin,you.facing=OS.copy(),HS
        pose=you.move(STEP,t-.24,f,dodge=True,watch=ball.location)
        # Keep breathing at the end of the step.
        if t-.24>.55 or j=='look':
            w=sin(q*3)
            for side,k in (('Grip.L',1),('Grip.R',-1)):
                g=you.objects[side];_key(g,f,g.location+V((.004*k*w,0,.008*w)))
        hands(you,f)
        look(you,f,ball.location)
    else:
        straight(you,f);you.origin,you.facing=OHIT.copy(),Q();pose=you.stroke('dink',t-RISE,f,watch=ball.location,pace=HIT.pace);hands(you,f);look(you,f,ball.location)
    props.mouth(you,f,*kind)
    for o in hat.children:o.hide_render=hide;o.keyframe_insert(data_path='hide_render',frame=f)
    if hide:hat.location=(0,0,-3);hat.keyframe_insert(data_path='location',frame=f)
    return {'ball':path,'players':dict([pose,rival(j,t,f,q,dt)])},info

M=OUT.at(TA)[0]-fa*GAP
def camera(j,t,u,f):
    def aim(eye,to,lens=44):
        eye,to=V(eye),V(to);cam.location=eye;cam.rotation_quaternion=(to-eye).to_track_quat('-Z','Y');cam.data.lens=lens
    def off(o,h,eye,to,lens=44):aim(o+h@V(eye),o+h@V(to),lens)
    if j=='grab':aim(M+V((1.42,1.05,.24)),M+V((-.13,-.06,-.12)))
    elif j=='cheeks':aim(M+V((1.0,.77,.03)),M+V((.03,.0,.01)),46)
    elif j=='wide':aim((7.9,2.75,1.35),(5.36,.80,.56),44)
    elif j=='candle':aim(M+V((.75,-1.35,.62)),M+V((-.02,0,-.02)),44)
    elif j=='front':aim(M+V((1.28,.36,.50)),M+V((.04,.0,-.03)),46)
    elif j=='work':aim((3.75,2.0,1.75),(5.75,.72,.66),44)
    elif j=='follow':
        p=OUT.at(t)[0];aim((p.x+.20,p.y+1.8,.52+.45*p.z),(p.x+.24,p.y,p.z*.8+.06),42)
    elif j=='land':aim((6.52,3.15,.52),(6.51,1.55,.24),42)
    elif j=='stand':aim((8.75,1.75,1.25),(5.2,OA.y,1.10),44)
    elif j=='point':aim((6.75,-.55,1.42),RIVAL+V((-.02,.18,1.20)),46)
    elif j=='caught':aim(RIVAL+V((1.0,-2.35,2.0)),(4.62,0,1.10),36)
    elif j=='fault':aim(OA+V((-.45,-2.35,1.62)),OA+V((0,0,1.22)),46)
    elif j=='live':aim((5.95,3.15,3.05),(5.48,.78,.42),44)
    elif j=='wave':off(OF,HF,(1.70,-2.7,1.35),(.05,-.3,.86),42)
    elif j=='paddle':off(OF,HF,(1.10,-2.35,1.22),(-.02,-.53,1.08),44)
    elif j=='hat':aim(OH+HH@V((1.0,-2.6,1.28)),OH+HH@V((-.12,-.62,1.10)),44)
    elif j=='hatwide':off(OH,HH,(-2.95,-1.95,1.35),(-.05,-.64,.86),42)
    elif j=='says':off(OH,HH,(.35,-2.35,1.45),(.0,-.1,1.25),44)
    elif j=='moves':aim((7.2,2.75,1.15),(4.98,1.0,.90),44)
    elif j=='trying':aim(M+V((.64,-1.10,.17)),M+V((-.03,0,.0)),42)
    elif j=='look':aim((7.4,4.6,2.45),(4.98,.23,.06),39)
    elif j=='back':aim((7.9,2.7,1.35),(5.45,1.28,.80),36)
    elif j=='letland':aim((8.75,2.95,1.45),(5.80,1.50,.62),43)
    elif j=='drop':aim((5.75,-1.25,2.35),(5.02,1.60,.74),39)
    elif j=='hit':aim((7.8,.75,1.25),(5.10,1.62,.80),42)
    cam.data.keyframe_insert(data_path='lens',frame=f)
    for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
def screen(pt):
    x,y,z=world_to_camera_view(s,cam,V(pt));return [round(1080*x),round(1920*(1-y)),round(z,3)]

START={j:a for a,j,*_ in cuts};s.frame_start=1;s.frame_end=round(end*fps);rows=[];samples=[];near={}
for (start,j,lo,hi),(stop,*_) in zip(cuts,cuts[1:]):
    i0=round(start*fps);count=round(stop*fps)-i0;knots={0:lo,count-1:hi}
    for h in ((0,DROP,RISE) if j in INSIDE else (0,LAND)):
        if lo<h<hi:knots[round((count-1)*(h-lo)/(hi-lo))]=h
    ids=sorted(set(knots)|{count//2});s.timeline_markers.new(j,frame=i0+1)
    for i in (ids if proof else range(count)):
        low=max(k for k in knots if k<=i);high=min(k for k in knots if k>=i);u=i/(count-1);f=i+i0+1
        t=knots[i] if i in knots else knots[low]+(knots[high]-knots[low])*(i-low)/(high-low)
        m,info=motion(j,t,f,u);camera(j,t,u,f);s.frame_set(f)
        r=dict(frame=f,cut=f if proof else j,shot=j,u=u,t=t,hit=t-RISE,bounce=t-(DROP if j in INSIDE else LAND),motion=m,ball=screen(ball.location),**info)
        c=ball.matrix_world.translation;blade=you.paddle.matrix_world.inverted()@c
        gaps=dict(head=(c-FACE[you].matrix_world.translation).length-.19-RADIUS,hand=min((c-you.objects[g].matrix_world.translation).length for g in ('Grip.L','Grip.R'))-.055-RADIUS,
            blade=V((max(0,abs(blade.x)-.124),max(0,abs(blade.y)-.014),max(0,.094-blade.z,blade.z-.356))).length-RADIUS)
        if j in HATS:gaps['hat']=(c-hat.location).length-.21-RADIUS if j!='says' else 1
        for k,v in gaps.items():
            near[j,k]=min(near.get((j,k),9),round(v,3))
            assert v>.02 or j=='hit' and k=='blade',('ball touches',j,k,v)
        if 'puff' in info:
            turn=FACE[you].matrix_world;lips=turn@LIPS;d=(c-lips);span=min(.30,d.length-RADIUS-.02);n=d.normalized() if d.length<.5 else turn.to_quaternion()@-Y
            side=n.cross(Z).normalized();top=side.cross(n);r['breath']=[]
            for k,(a,b) in enumerate(((0,1),(-.45,-.05),(.45,-1))):
                x=(f/fps*2.1+k*.37)%1;at=lambda w:screen(lips+n*(.055+(span-.04)*w)+(side*a+top*b)*(.020+.045*w))
                r['breath'].append([at(x*.62),at(min(1,x*.62+.38)),round(sin(pi*x),3)])
        face=FACE[you].matrix_world.translation;x,y,z=screen(face);r['face']=[x,y,round(1920*cam.data.lens/36*.196/max(.1,z))]
        r['size']=round(1920*cam.data.lens/36*RADIUS/max(.1,r['ball'][2]))
        fl,k=(BACK,t-RISE) if j=='hit' and t>RISE else (IN if j in INSIDE else OUT,t)
        if j in ('back','letland','drop','hit','moves'):r['trail']=[screen(fl.at(k-.012*n)[0]) for n in range(11) if k-.012*n>=0]
        if j in ('look','moves'):
            stop_=LAND if j=='look' else DROP;fl=OUT if j=='look' else IN;a=max(0,t) if j=='look' else TB-.42
            r['route']=[screen(fl.at(a+(stop_-a)*k/40)[0]) for k in range(41)]
        if j in ('look','land','letland'):r['mark']=screen(MARK)
        rows.append(r)
        if i in ids:samples.append(f-1)
print('gaps',near,flush=True)
assert proof or len(rows)==s.frame_end
check_take(s,rows);print('Checked',name,len(rows),flush=True)
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
render_poses()
