from pathlib import Path
from math import pi,sin,exp
import sys,json,bpy
from mathutils import Matrix
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
name,mode=sys.argv[-2:];proof=mode=='proof';assert name==out.name
sys.path.insert(0,str(out.parents[3]/'blender'))
from pickleball import V,Q,X,Y,Z,RADIUS,Shot,Flight,ease,check_take,_key
from paddle_court import court
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,ball,player=court();fps=s.render.fps;assert fps==24
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):obj.scale.z=2.2;obj.location.z*=2.2
    # Room for the ball to bounce away behind your baseline.
    if obj.name.startswith('Bleachers') and obj.location.y>9:obj.location.y=14.6
    if obj.name.startswith('Bleachers') and abs(obj.location.x)>5:
        obj.scale.x=1.36
        for sign in obj.children:
            if sign.type=='FONT':sign.scale.x=1/1.36
    if obj.name=='Apron':obj.scale.y=1.3
H=V((2.4,7.64,0));O=V((4.15,-6.95,0));T=1.0;STEP=.6
you=player(H);opp=player(O,pi,rival=True);players=[you,opp]
end=round((json.loads((out/'body.json').read_text())['duration']+.23)*fps)/fps

def catcher(t,f,j='',u=0):
    """You reach for the drive, give with it at T, then hold it."""
    tau=t-T;b=sin(3.1*t+.4)
    give=1-exp(-max(0,tau)/.055);settle=ease((tau-.12)/.45)
    hips=V((.02*b-.035*ease((tau+.46)/.28),.012*sin(2.3*t)+.04*ease(tau/.2),.812+.009*sin(5.1*t)-.02*ease((tau+.4)/.3)+.02*settle))
    free=V((-.27,-.29,.13)).lerp(V((-.11,-.43,.27)),ease((tau+.32)/.3))+V((0,.1,-.045))*give
    free=free.lerp(V((-.2,-.40,.24+.012*sin(4.3*t))),settle)
    grip=V((.24,-.33,.19+.012*sin(3.7*t)));roll=.62+.05*b;lean=.14;turn=.05*b+.10*ease((tau+.35)/.3)
    if j=='offer':
        e=ease(u*2.3);free=free.lerp(V((-.17,-.60,.40+.012*sin(4*t))),e);lean+=.05*e;turn+=.1*e
    if j in ('lost','fault'):
        e=ease(u*2.1);grip+=V((.21,.10,.07))*e;roll+=.35*e;free+=V((-.05,-.04,.05))*e
    seen=O+Z*1.4 if j=='offer' else H+hips+free+Z*.093 if tau>0 else (FLIGHT if t>=0 else incoming).at(t)[0]
    pose=you._bake(f,[V((.27,.05,0)),V((-.27,-.07,0))],hips,turn,lean,grip+hips,Q(Y,roll),hips+free,.05*b,'ready',t,seen)
    return pose,you.origin+you.facing@you.objects['Grip.R'].location+Z*.093

def cheer(p,t,f,watch,hop=.1):
    """Both arms up over small ballistic hops: crouch, push, float, land."""
    v=(2*9.81*hop)**.5;air=2*v/9.81;floor=.52;w=t%(air+floor)
    if w<floor:lift=0;dip=-v*w+v*w*w/floor
    else:lift=max(0,v*(w-floor)-4.905*(w-floor)**2);dip=0
    b=sin(2*pi*t/(air+floor));hips=V((.018*b,0,.80+dip+lift));arms=.5*dip
    return p._bake(f,[V((.27,.03,lift)),V((-.27,-.05,lift))],hips,.09*b,.05,
        hips+V((.36+.03*b,-.15,.98+arms)),Q(Y,.22+.13*b),hips+V((-.40+.02*b,-.10,.93+.7*arms)),.07*b,'cheer',t,watch)

# Solve the drive so it meets your hand at T. The incoming ball falls onto his paddle from your side.
FLIGHT=Flight((0,0,5),(0,0,0))
meet=catcher(T,1)[1]
start=opp.contact('drive');vel=(meet-start)/T+Z*4.9
for _ in range(30):
    miss=meet-Flight(start,vel).at(T)[0]
    if miss.length<1e-6:break
    jac=Matrix([(Flight(start,vel+a*.01).at(T)[0]-Flight(start,vel).at(T)[0])/.01 for a in (X,Y,Z)]).transposed()
    vel+=jac.inverted()@miss
incoming=opp.flight('drive',(.4,6.6,-2.7),(-9,0,4))
drive=Shot(opp,'drive',opp.facing.inverted()@vel,(0,0,0),incoming=incoming)
FLIGHT=drive.outgoing;assert (FLIGHT.at(T)[0]-meet).length<1e-5
LAND=next(k/2400 for k in range(1,6000) if FLIGHT.at(k/2400)[1].z>0 and FLIGHT.at(k/2400-1/2400)[1].z<0 and FLIGHT.at(k/2400)[0].z<.1)
MARK=FLIGHT.at(LAND)[0];MARK.z=RADIUS
assert MARK.y-RADIUS>6.706,'this drive must be going out'
print('drive',round(vel.length,2),'m/s pace',round(drive.pace,2),'meet',meet,'untouched landing',MARK,'at',LAND,'speed there',FLIGHT.at(T)[1],flush=True)

print('after bounce',[(k/5,[round(c,2) for c in FLIGHT.at(LAND+k/5)[0]]) for k in range(9)],flush=True)
cuts=[(0,'grab',T,T+.42),(1.18,'flying',T-.20,T-.03),(2.64,'lost',T+.55,T+1.9),
 (4.24,'behind',-.62,-.02),(5.77,'coming',-.13,T-.13),(7.58,'catch',T-.25,T+.38),(8.66,'polite',T+.5,T+1.5),
 (9.67,'offer',T+1.3,T+2.6),(11.13,'cheer',T+1.42,T+2.55),(12.31,'party',T+2.55,T+3.6),
 (13.36,'rewind',T+.42,T-.36),(15.37,'live',T-.125,T-.03),(17.04,'until',T-.10,T-.02),
 (18.99,'touch',T-.05,T+.05),(20.31,'fault',T+.6,T+1.7),(21.5,'shoes',T+1.1,T+2.2),(22.61,'line',T+1.4,T+2.5),
 (23.79,'again',0,.58),(25.04,'dodge',.5,T-.08),(26.5,'clear',T-.16,T+.13),(28.17,'land',LAND-.20,LAND+.13),(30.09,'win',LAND+.03,LAND+.9),(end,'',0,0)]
DODGE={'again','dodge','clear','land','win'}
CHEER={'offer','cheer','party','lost'}

def motion(j,t,f,u):
    dodge=j in DODGE;you.origin=H.copy()
    if dodge or t<T:path=FLIGHT.bake(ball,t,f) if t>=0 else incoming.bake(ball,t,f)
    if j=='win':
        you.origin=H+V((STEP,0,0));pose=cheer(you,u*1.95+.3,f,O+Z*1.3,.07)
    elif dodge:pose=you.move((STEP,0),t-T+.70,f,dodge=True,watch=ball.location)
    else:
        pose,hand=catcher(t,f,j,u)
        if t>=T:
            _key(ball,f,hand,FLIGHT.at(T)[3]);path=[ball.name,None,you.objects['Grip.R'].name]
    if j in CHEER:other=cheer(opp,t,f,H+Z*1.2)
    elif t<.62:other=opp.stroke('drive',t,f,watch=ball.location,pace=drive.pace)
    else:
        # Leave the finished stroke through its own ready pose.
        w=ease((t-.62)/.3)*sin(4*(t-.62));hips=V((.03*w,0,.82))
        other=opp._bake(f,[V((.27,0,0)),V((-.27,0,0))],hips,.05*w,.16,V((.17,-.38,1.05+.02*w)),Q(Y,.55),V((-.18,-.34,1.06-.02*w)),0,'ready',t,ball.location)
    return {'ball':path,'players':dict([pose,other])}

def camera(j,t,u,f):
    def look(at,axis,dist,lens=44):
        offset=V(axis).normalized()*dist;cam.location=V(at)+offset;cam.rotation_quaternion=(-offset).to_track_quat('-Z','Y');cam.data.lens=lens
    def aim(eye,to,lens):look(to,V(eye)-V(to),(V(eye)-V(to)).length,lens)
    def at(x,y,z):return H+V((x,y,z))
    if j=='grab':look(at(-.05,-.45,.72),(-.62,-1,.30),3.5)
    elif j=='flying':look(at(.1,-.62,.80),(-1,.12,.36),5.4)
    elif j=='lost':look(at(.13,-.1,.98),(-.25,-1,.10),3.1)
    elif j=='behind':look(at(.05,-1.1,.62),(.42,1,.50),6.4)
    elif j=='coming':aim(at(-1.5,4.3,1.75),at(-.32,-.6,1.02),50)
    elif j=='catch':look(at(-.03,-.25,.80),(-.85,-1,.14),3.4)
    elif j=='polite':look(at(.03,-.2,1.24),(.30,-1,.06),2.2)
    elif j=='offer':aim(at(-1.5,4.6,1.80),at(-.15,-.6,1.10),60)
    elif j=='cheer':look(O+V((0,0,1.08)),(-.30,1,.10),4.6)
    elif j=='party':look(O+V((0,0,1.50)),(.42,1,-.05),2.9)
    elif j=='rewind':look(at(-.05,-.42,.90),(-1,-.22,.12),4.3)
    elif j=='live':look(at(-.1,-.50,.72),(-1,-.35,.05),3.8)
    elif j=='until':look(at(0,.30,.62),(-1,.15,.42),8.2)
    elif j=='touch':look(H+V((-.03,-.3,1.27)),(-.8,-1,.12),2.05,52)
    elif j=='fault':look(at(.17,-.1,1.32),(-.52,-1,.03),2.65)
    elif j=='shoes':look(at(0,-.55,.10),(-.55,-1,.42),2.15)
    elif j=='line':look(at(0,-.35,.72),(.75,-1,.75),4.6)
    elif j=='again':look(FLIGHT.at(max(0,t))[0]+V((-.10,.8,-.12)),(-.10,-1,.24),3.5,40)
    elif j=='dodge':look(at(.16,-.2,.84),(-.10,-1,.20),4.5)
    elif j=='clear':look(at(.35,-.15,.90),(.06,-1,.15),6.5,75)
    elif j=='land':aim((MARK.x-.75,12.1,1.0),(MARK.x+.30,8.3,.70),38)
    elif j=='win':aim(at(.2,-6.2,1.7),at(.18,.2,.86),58)
    cam.data.keyframe_insert(data_path='lens',frame=f)
    for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
def screen(pt):
    x,y,_=world_to_camera_view(s,cam,V(pt));return [round(1080*x),round(1920*(1-y))]

s.frame_start=1;s.frame_end=round(end*fps);rows=[];samples=[]
for (start,j,lo,hi),(stop,*_) in zip(cuts,cuts[1:]):
    i0=round(start*fps);count=round(stop*fps)-i0
    knots={0:lo,count-1:hi}
    for h in (0,T,LAND):
        if min(lo,hi)<h<max(lo,hi):knots[round((count-1)*(h-lo)/(hi-lo))]=h
    ids=sorted(set(knots)|{count//2});s.timeline_markers.new(j,frame=i0+1)
    for i in (ids if proof else range(count)):
        low=max(k for k in knots if k<=i);high=min(k for k in knots if k>=i);u=i/(count-1);f=i+i0+1
        t=knots[i] if i in knots else knots[low]+(knots[high]-knots[low])*(i-low)/(high-low)
        m=motion(j,t,f,u);camera(j,t,u,f);s.frame_set(f)
        r=dict(frame=f,cut=f if proof else j,shot=j,u=u,t=t,catch=t-T,bounce=t-LAND,motion=m,ball=screen(ball.location))
        if j in ('until','flying'):r['route']=[screen(FLIGHT.at(t+(LAND-t)*k/24)[0]) for k in range(25)]
        if j in ('until','land','flying'):r['land']=screen(MARK)
        rows.append(r)
        if i in ids:samples.append(f-1)
assert proof or len(rows)==s.frame_end
check_take(s,rows);print('Checked',name,len(rows),flush=True)
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
render_poses()
