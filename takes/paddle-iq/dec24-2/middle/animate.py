from pathlib import Path
from math import pi,sin,cos,atan2,hypot
import sys,json,bpy
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
name,mode=sys.argv[-2:];proof=mode=='proof';assert out.name==name
sys.path.insert(0,str(out.parents[3]/'blender'))
from pickleball import V,Q,X,Y,Z,Flight,Shot,ease,check_take,_key,_READY,_OFF
from paddle_court import court
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,ball,player=court();fps=s.render.fps;assert fps==24
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):obj.scale.z=2.2;obj.location.z*=2.2

# Paddle is in the left hand (local +X). Facing the net (heading pi) that is world -X,
# so the teammate on the right half (x > 3.048) has his forehand on the centerline.
a=player((1.67,6.88,0),rival=True);b=player((4,-7,0),pi);c=player((4.55,6.9,0),rival=True);d=player((1.9,-7,0),pi)
players=[a,b,c,d]
# The library recolors the band by exact material name, which misses later players' copies. Match the sign-off.
band=[(o,k) for o in b.head[0].children if hasattr(o.data,'materials') for k,m in enumerate(o.data.materials) if m and m.name.startswith('Ink | tangerine')]
assert band and all(o.data.users==1 for o,_ in band)
for o,k in band:o.data.materials[k]=bpy.data.materials['Lime']
for side,color in ((c,(.97,.49,.055,1)),(d,(.018,.63,.44,1))):
    side.objects['Pip | kit'].data.materials[3].node_tree.nodes['Emission'].inputs[0].default_value=color

def rise(flight,z):
    # First moment after the first bounce that the ball climbs back to paddle height.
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
    # Stand where the ball arrives. The flight is never bent to meet the paddle.
    gap=flight.at(at)[0]-p.contact(kind);p.origin+=V((gap.x,gap.y,0))
z=a.contact('drive').z
feed=Flight((4.2,-6.3,z),(-1.6,11.3,7.7));_,AT=rise(feed,z);place(a,'drive',feed,AT)
drv=Shot(a,'drive',(.52,-10.75,7.65),incoming=feed,arrival=AT)
T1,R=rise(drv.outgoing,z);place(b,'drive',drv.outgoing,R)
ret=Shot(b,'drive',(2.75,-14.6,5.5),(30,0,0),incoming=drv.outgoing,arrival=R)
T2=R
while drv.outgoing.at(T2+1/240)[1].z<0 or T2<R+.2:T2+=1/240
while drv.outgoing.at(T2)[1].z<0:T2+=1/2400
P1=drv.outgoing.at(T1)[0];P2=drv.outgoing.at(T2)[0]
STEP=(.45,-.46);HIT=b.origin.copy();HOME=HIT-b.facing@V((*STEP,0));MATE=V((2*P2.x-HOME.x+.1,HOME.y-.06,0))
RIVAL=a.origin.copy();COVER=V((-(HOME.x+.28-MATE.x),.5,0));SWAP=V((1.72,.12,0))
assert 0<P1.x<6.096 and -6.706<P1.y<-2.134,P1
k=0
while ret.outgoing.at(k/240)[1].z>0 or ret.outgoing.at(k/240)[0].z>.05:k+=1
LAND=ret.outgoing.at(k/240)[0]
assert 0<LAND.x<6.096 and 2.134<LAND.y<6.706,LAND
print('T1',T1,P1,'R',R,'T2',T2,P2,'hit',HIT,'home',HOME,'mate',MATE,'rival',RIVAL,'land',LAND,k/240,flush=True)

cuts=[(0,'gap',R+.02,R+.33),(1.32,'behind',R-.3,R+.2),(2.5,'neither',R+.09,R+.24),
 (3.83,'youlook',R+.13,R+.16),(5.01,'matelook',R+.16,R+.19),(6.54,'both',R+.17,T2-.03),
 (8.7,'bounce1',T1-.15,T1+.19),(9.74,'bounce2',T2-.16,T2+.2),(11.06,'point',T2+.1,T2+.47),
 (12.17,'reach',T2-.07,T2+.09),(13.63,'never',T2+.1,T2+.33),
 (15.58,'default',-.9,-.5),(16.83,'hand',-.9,-.5),(19.27,'swing',R-.62,R+.4),
 (21.7,'settle',-.9,-.5),(23.17,'call',.02,.3),(24.14,'comes',.3,1.22),
 (25.39,'same',-.4,.35),(26.37,'step',.12,1.03),(27.27,'hit',R-.46,R+.45),(28.24,'cover',R+.38,R+2.3)]
end=round((json.loads((out/'body.json').read_text())['duration']+.23)*fps)/fps
cuts.append((end,'','',''))
# A shaded lane down the middle, parked under the court when a shot does not use it.
mesh=bpy.data.meshes.new('Lane');w=.46
mesh.from_pydata([(3.048-w,-7.75,0),(3.048+w,-7.75,0),(3.048+w,-2.14,0),(3.048-w,-2.14,0)],[],[(0,1,2,3)])
mat=bpy.data.materials.new('Lane');mat.use_nodes=True;n=mat.node_tree.nodes;n.clear()
e=n.new('ShaderNodeBsdfDiffuse');e.inputs[0].default_value=(.2,.3,.05,1);mat.node_tree.links.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0])
mesh.materials.append(mat);lane=bpy.data.objects.new('Lane',mesh);s.collection.objects.link(lane)
mouth=next(o for m in b.head[0].children if m.name.startswith('Face') for o in m.children if o.name.startswith('Mouth'))
smile=mouth.scale.copy()

def idle(p,t,f,pose='',w=0,amp=1,turn=0):
    # Breath and weight shift run on film time, so slow motion never freezes a body.
    k=players.index(p);q=f/fps*2.7+1.9*k;sway=sin(q)*amp
    hips=V((.034*sway,.01*cos(.7*q)*amp,.82+(-.018+.014*cos(1.6*q))*amp))
    grip=_READY+V((.034*sway,.016*cos(q)*amp,(-.018+.03*sin(1.6*q+.5))*amp))
    free=_OFF+V((.03*sway,-.014*sin(q+.8)*amp,(-.018+.026*sin(1.6*q-.4))*amp));roll=.55+.09*sway
    if pose=='shrug':grip+=V((.2,.03,.1))*w;free+=V((-.25,.02,.2))*w;roll+=.4*w
    if pose=='middle':grip+=V((.27,-.05,-.08))*w;roll+=.75*w
    if pose=='point':grip+=V((.16,-.16,-.16))*w;roll+=.5*w
    if pose=='hail':free+=V((-.2,-.02,.34))*w;grip+=V((.05,0,.03))*w
    return p._bake(f,[V((.27,0,0)),V((-.27,0,0))],hips,.07*sway+.3*turn,.16,grip,Q(Y,roll),free,.05*sway+.24*turn,'ready',t,ball.location)
def angles(p,pt):
    v=p.facing.inverted()@(V(pt)-p.origin)-p.objects['Climber | rig'].pose.bones['head'].head
    return max(-1.12,min(1.12,atan2(v.x,-v.y))),max(-.48,min(.5,atan2(-v.z,hypot(v.x,v.y))))
def gaze(p,f,start,stop,w,nod=0,turn=0):
    (y0,p0),(y1,p1)=angles(p,start),angles(p,stop);swivel,neutral=p.head
    _key(swivel,f,rotation=Q(Z,max(-1,min(1,y0+(y1-y0)*w))-.54*turn)@Q(X,p0+(p1-p0)*w+nod)@neutral)
def shuffle(p,t,f,delta,n,duration):
    # Lead foot out, trail foot closes. One shoe is always planted; the hips travel ahead of the feet.
    lead=0 if delta.x>0 else 1
    def foot(i,at):
        beat=max(0,min(1,at/duration))*2*n-(i!=lead);pair=max(0,min(n-1,int(beat//2)));u=max(0,min(1,beat-2*pair))
        return V(((.27,-.27)[i],0,.062*sin(pi*u)))+delta*((pair+ease(u))/n)
    feet=[foot(i,t) for i in (0,1)];hips=V((0,0,0));gap=duration/n
    for j in range(13):
        at=t+.05+gap*(j-6)/12
        hips+=(foot(0,at)+foot(1,at))/26
    go=ease((t+.12)/.2)*(1-ease((t-duration+.1)/.28));beat=2*pi*t/gap
    hips.z=.82-go*(.095+.018*cos(beat))
    swing=.05*sin(beat)*go;grip=hips+_READY-.82*Z+V((0,swing,.02*go));free=hips+_OFF-.82*Z+V((0,-swing,.03*go))
    return p._bake(f,feet,hips,.1*sin(beat)*go,.16+.07*go,grip,Q(Y,.55),free,-.1*sin(beat)*go,'shuffle',t,ball.location)

HEAD=Z*1.36
def motion(j,t,f,u):
    play=j in ('swing','comes','same','step','hit','cover')
    pair=j=='settle';rt=t-R
    b.origin=HOME;b.facing=Q(Z,pi);d.origin=MATE;d.facing=Q(Z,pi)
    if pair:
        b.origin=V((3.68,-7.3,0));d.origin=V((2.42,-7.3,0));b.facing=Q(Z,pi+.5);d.facing=Q(Z,pi-.5)
    if j=='call':b.origin=HOME
    if t<=.58:m=drv.sample(ball,t,f)
    else:m={'players':{},'ball':ret.outgoing.bake(ball,rt,f) if play and rt>0 else drv.outgoing.bake(ball,t,f)}
    if play and rt>-.58:
        b.origin=HIT
        if rt<=.62:m.update(ball=ret.sample(ball,rt,f)['ball']);m['players'].update([b.stroke('drive',rt,f,watch=ball.location,pace=ret.pace)])
        else:
            m['ball']=ret.outgoing.bake(ball,rt,f);m['players'].update([shuffle(b,rt-.62,f,SWAP,3,1.25)])
    elif play:m['players'].update([b.move(STEP,t,f,watch=ball.location)])
    if play and rt>-.5:m['players'].update([shuffle(d,rt+.12,f,COVER,4,1.72)])
    for p in players:
        if p.paddle.name in m['players']:continue
        w=ease(u*2.6);pose='';turn=0;away=1 if p==b else -1
        if j in ('point','never') and p in (b,d):pose='shrug';w=ease((u-(.05 if p==b else .2))*2.8);turn=.7*away*(1 if j=='point' else w)
        if j=='default' and p==b or j=='hand' and p==b:pose='middle';w=ease((u-.08)*3.4) if j=='default' else .55+.45*sin(2.6*f/fps)
        if j=='settle' and p==b:pose='point';w=ease((u-.05)*4)*(1-ease((u-.62)*4))
        if j=='call' and p==b:pose='hail'
        if j=='youlook' and p==b or j=='matelook' and p==d:turn=away*ease((u-.12)*2.6)
        if j=='matelook' and p==b or j=='both' and p in (b,d):turn=away*(1-(ease((u-.3)*2.6) if j=='both' else 0))
        m['players'].update([idle(p,t,f,pose,w,1,turn)])
        if p in (b,d):
            mate=(d if p==b else b).origin+HEAD
            if j=='youlook' and p==b or j=='matelook' and p==d:gaze(p,f,ball.location,mate,ease((u-.12)*2.6),0,turn)
            elif j=='matelook':gaze(p,f,mate,mate,1,0,turn)
            elif j=='both':gaze(p,f,mate,ball.location,ease((u-(.27 if p==b else .35))*3),0,turn)
            elif j in ('point','never'):gaze(p,f,ball.location,mate,1 if j=='point' else ease((u-(.1 if p==b else .28))*2.8),0,turn)
            elif j=='settle':
                k=(u-.42)/.3 if p==d else (u-.66)/.28
                mate=mate+Y*.95
                gaze(p,f,mate,mate,1,.32*sin(2*pi*k)**2*(0<k<1))
            elif j in ('default','hand'):gaze(p,f,(3.048,-2,1.1),(3.05,-5.2,.2) if p==b else mate,ease((u-.1)*3)*(1-ease((u-.72)*4)))
    talk=j=='call' and .28<u<.93
    mouth.scale=V((.029,.011,.012+.016*abs(sin(f*.62)))) if talk else smile
    mouth.keyframe_insert(data_path='scale',frame=f)
    lane.location.z=.0006 if j in ('default','hand') else -.3
    lane.keyframe_insert(data_path='location',index=2,frame=f)
    return m

M=(HOME+MATE)/2
def camera(j,t,u,f):
    def look(at,eye,lens=44):
        at,eye=V(at),V(eye);cam.location=eye;cam.rotation_quaternion=(at-eye).to_track_quat('-Z','Y');cam.data.lens=lens
    def front(p,at,dist,axis,h,lens=44):
        o=V(at)+Z*h;look(o,o+Q(Z,pi)@V(axis).normalized()*dist,lens)
    if j=='gap':look(M+V((-.04,0,.76)),M+V((.8,4.0,1.05)),28.5)
    elif j=='behind':look(M+V((0,.9,.62)),(M.x-.25,-9.65,2.75),24)
    elif j=='neither':look(HOME+V((-1.0,0,.8)),HOME+V((.2,4.0,1.25)),29.5)
    elif j=='youlook':front(b,HOME+X*-.1,2.35,(.62,-1,.08),1.1)
    elif j=='matelook':front(d,MATE+X*-.12,2.4,(-.62,-1,.08),1.1)
    elif j=='both':look(M+V((-.1,0,.78)),M+V((-.1,3.4,.62)),23)
    elif j=='bounce1':look(P1+V((0,-.7,.42)),P1+V((-.3,1.75,.62)),27)
    elif j=='bounce2':look(P2+V((.02,.5,.38)),P2+V((.1,-2.25,1.2)),21)
    elif j=='point':look(M+V((-.06,0,.74)),M+V((-.7,3.4,1.5)),23.5)
    elif j=='reach':look(M+V((-.03,-.14,0)),M+V((-.03,-.25,7.6)),44)
    elif j=='never':look(M+V((-.06,-.1,.62)),M+V((.1,3.3,2.7)),25.5)
    elif j=='default':look((3.048,-6.3,.35),(3.048,-1.7,3.1),33)
    elif j=='hand':look(HOME+V((-.32,0,.8)),HOME+V((-1.0,3.0,1.5)),39)
    elif j=='swing':front(b,HIT+V((-.1,.1,0)),3.7,(.62,-1,.26),.84,40)
    elif j=='settle':look((3.02,-7.3,.86),(3.2,-3.8,1.32),35)
    elif j=='call':front(b,HOME+X*-.07,2.5,(-.22,-1,.02),1.12)
    elif j=='comes':look((3.0,-4.0,.75),(3.0,-9.7,2.7),24)
    elif j=='same':look(RIVAL+V((.15,-.1,.77)),RIVAL+V((-1.25,-3.4,1.6)),38)
    elif j=='step':look((HOME+HIT)/2+Z*.78,(HOME+HIT)/2+V((.35,4,1.2)),42)
    elif j=='hit':look(HIT+V((-.27,.15,.8)),HIT+V((.35,3.35,1.0)),40)
    elif j=='cover':
        e=ease(u*1.3);at=V((3.02+.14*e,-6.6+.35*e,.45));look(at,at+V((0,-3.05+3.0*e,2.6+4.9*e)),30)
    cam.data.keyframe_insert(data_path='lens',frame=f)
    for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
def screen(pt):
    x,y,z=world_to_camera_view(s,cam,V(pt));return [round(1080*x),round(1920*(1-y)),round(z,3)]
s.frame_start=1;s.frame_end=round(end*fps);rows=[];samples=[]
for (start,j,lo,hi),(stop,*_) in zip(cuts,cuts[1:]):
    i0=round(start*fps);count=round(stop*fps)-i0;knots={0:lo,count-1:hi}
    for h in (0,T1,R,T2):
        if lo<h<hi:knots[round((count-1)*(h-lo)/(hi-lo))]=h
    ids=sorted(set(knots)|{count//2});s.timeline_markers.new(j,frame=i0+1)
    for i in (ids if proof else range(count)):
        low=max(k for k in knots if k<=i);high=min(k for k in knots if k>=i);u=i/(count-1);f=i+i0+1
        t=knots[i] if i in knots else knots[low]+(knots[high]-knots[low])*(i-low)/(high-low)
        m=motion(j,t,f,u);camera(j,t,u,f);s.frame_set(f)
        r=dict(frame=f,cut=f if proof else j,shot=j,u=u,t=t,rt=t-R,motion=m,ball=screen(ball.location),
               heads=[screen(p.objects['Climber | rig'].matrix_world@p.objects['Climber | rig'].pose.bones['head'].head) for p in players])
        _,launch,sec=m['ball']
        if launch:
            flight=ret.outgoing if tuple(launch[1])==tuple(ret.outgoing.launch[1]) else drv.outgoing if t>=0 else None
            if flight:r['trail']=[screen(flight.at(sec-.014*k)[0]) for k in range(11) if sec-.014*k>=0]
        if j=='reach':
            r['arrows']=[[screen(o+(P2-o).normalized()*.42+Z*.02),screen(P2+(o-P2).normalized()*.2+Z*.02)] for o in (HOME,MATE)]
        for tag,at in (('bounce1',T1),('bounce2',T2)):
            if t==at:r['bounce']=tag
        rows.append(r)
        if i in ids:samples.append(f-1)
assert proof or len(rows)==s.frame_end
check_take(s,rows);print('Checked',name,len(rows),flush=True)
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
render_poses()
