"""Shared court, bodies and bake loop for the debate takes. Your team is on +Y facing the net; rivals are on -Y."""
from pathlib import Path
from math import pi,sin,cos,atan2,hypot,ceil,floor
import sys,json,bpy
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parent;name,mode=sys.argv[-2:];proof=mode=='proof';out=ROOT/name
sys.path[:0]=[str(ROOT.parents[2]/'blender'),str(ROOT.parent/'jan-rules')]
from pickleball import V,Q,X,Y,Z,DT,_air,RADIUS,Flight,Shot,ease,check_take,_key,_READY,_OFF
from paddle_court import court
from frames import render_poses
key,READY_GRIP,OFF_HAND=_key,_READY,_OFF  # import * skips underscores.
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,ball,_player=court();fps=s.render.fps;assert fps==24
import props
s.world.color=(.013,.028,.058)
for o in s.objects:
    if o.name.startswith('Panel'):o.scale.z=2.2;o.location.z*=2.2
    if o.name.startswith('Bleachers') and abs(o.location.y)>9:o.location.y*=1.46
    if o.name.startswith('Bleachers') and abs(o.location.x)>5:
        o.scale.x=1.36
        for sign in o.children:
            if sign.type=='FONT':sign.scale.x=1/1.36
    if o.name=='Apron':o.scale.y=1.3
cam.data.shift_y=-120/1920  # Captions sit at 1256 to 1378.
players=[]
def add(at,heading=0,rival=False,rgb=None,you=False):
    p=_player(at,heading,rival=rival);players.append(p)
    if rgb:props.shirt(p,rgb)
    if you:props.band(p)
    return p
GREEN=(.018,.63,.44);AMBER=(.97,.49,.055)

def zone(x0,x1,y0,y1,rgb):
    """A tinted patch of court, parked under the floor until shown."""
    mesh=bpy.data.meshes.new('Zone');mesh.from_pydata([(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],[],[(0,1,2,3)])
    mat=bpy.data.materials.new('Zone');mat.use_nodes=True;n=mat.node_tree.nodes;n.clear();e=n.new('ShaderNodeBsdfDiffuse');e.inputs[0].default_value=(*rgb,1)
    mat.node_tree.links.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0]);mesh.materials.append(mat)
    o=bpy.data.objects.new('Zone',mesh);s.collection.objects.link(o);return o
LIME=(.2,.3,.05);RED=(.42,.05,.05)
def show(o,on,f):o.location.z=.0006 if on else -.4;o.keyframe_insert(data_path='location',index=2,frame=f)

def bounce(path):
    k=1
    while not (path.at(k/2400)[1].z>0 and path.at((k-1)/2400)[1].z<0):k+=1
    return k/2400
def aimed(start,target,T,spin=(0,0,0)):
    """The one launch from start that is at target after T seconds. The path itself is never bent."""
    start,target,spin=V(start),V(target),V(spin);v=(target-start)/T+Z*4.905*T;n=int(T/DT);rest=T-n*DT
    def end(v):  # Free air only: the search may try paths that hit the net.
        q,w=start,v
        for dt in [DT]*n+[rest]:q,w=_air(q,w,spin,dt)
        return q
    for _ in range(40):v=v+(target-end(v))/T
    path=Flight(start,v,spin);assert (path.at(T-1e-6)[0]-target).length<5e-4,(tuple(path.at(T)[0]),tuple(target));return path
def hit(p,kind,target,T,spin=(0,0,0),**incoming):
    """A real stroke by p that lands on target T seconds later. spin is in player space."""
    launch=aimed(p.contact(kind),target,T,p.facing@V(spin)).launch
    return Shot(p,kind,p.facing.inverted()@V(launch[1]),spin,**incoming)
def climb(path,z):
    """After the first bounce, when the ball rises back to height z."""
    k=round(bounce(path)*2400)
    while path.at(k/2400)[0].z<z:
        k+=1;assert path.at(k/2400)[1].z>0,('never climbs to',z)
    return k/2400

def world(p,v):return p.origin+p.facing@V(v)
def head(p):
    bpy.context.view_layer.update();r=p.objects['Climber | rig'];return r.matrix_world@r.pose.bones['head'].head+Z*.1
def look(p,f,at,to=None,w=0,nod=0,turn=0):
    """Eyes on at, moving to `to`. turn is a body twist to cancel."""
    bpy.context.view_layer.update()
    def angles(pt):
        v=p.facing.inverted()@(V(pt)-p.origin)-p.objects['Climber | rig'].pose.bones['head'].head
        return max(-1.1,min(1.1,atan2(v.x,-v.y))),max(-.5,min(.5,atan2(-v.z,hypot(v.x,v.y))))
    y0,p0=angles(at);y1,p1=angles(to) if to is not None else (y0,p0);swivel,neutral=p.head
    _key(swivel,f,rotation=Q(Z,max(-1.05,min(1.05,y0+(y1-y0)*w))-.54*turn)@Q(X,p0+(p1-p0)*w+nod)@neutral)
def hand(p,f,goal,side='R'):
    """Raise a hand with the glove in line with the forearm."""
    o=p.objects;b=o['Climber | rig'].pose.bones;grip=o['Grip.'+side];base=o['Wrist.'+side].location.copy();goal=V(goal);rot=Q()
    for _ in range(5):
        bpy.context.view_layer.update();reach=goal+rot@base-b['upperarm_'+side].head;at=goal
        if reach.length>p.arm:at=goal+reach*(p.arm/reach.length-1)
        _key(grip,f,at,rot);bpy.context.view_layer.update();rot=Z.rotation_difference(b['lowerarm_'+side].head-(at+rot@base))
    reach=goal+rot@base-b['upperarm_'+side].head;at=goal+reach*(p.arm/reach.length-1) if reach.length>p.arm else goal
    _key(grip,f,at,rot)

STAND=[V((.27,0,0)),V((-.27,0,0))]
def stand(p,f,t,pose='',w=0,turn=0,eyes=None):
    """Breathing and weight shift run on film time, so slow motion never freezes a body."""
    k=players.index(p);q=f/fps*2.7+1.9*k;b=sin(q);c=cos(1.6*q)
    hips=V((.034*b,.01*cos(.7*q),.80+.014*c));lean=.16
    grip=_READY+V((.034*b,.016*cos(q),-.02+.03*sin(1.6*q+.5)));free=_OFF+V((.03*b,-.014*sin(q+.8),-.02+.026*sin(1.6*q-.4)));roll=.55+.09*b
    if pose=='slack':  # Tall, paddle hanging.
        hips.z+=.10*w;lean-=.12*w;grip=grip.lerp(hips+V((.33,-.08,.02+.012*b)),w);free=free.lerp(hips+V((-.32,-.08,.0-.012*b)),w);roll+=1.75*w
    if pose=='shrug':hips.z+=.07*w;lean-=.09*w;grip+=V((.27,.06,.10))*w;free+=V((-.30,.06,.12))*w;roll+=.6*w
    if pose=='sulk':hips.z+=.07*w;lean+=.10*w;grip=grip.lerp(hips+V((.28,-.20,.0)),w);free=free.lerp(hips+V((-.27,-.20,-.02)),w);roll+=1.9*w
    if pose=='lean':hips+=V((0,-.20,-.09))*w;lean+=.46*w;grip=grip.lerp(V((.24+.02*b,-.92,.72+.02*c)),w);free=free.lerp(V((-.28,-.66,.80)),w);roll+=.95*w
    if pose=='protest':hips.z+=.08*w;lean-=.18*w;grip=grip.lerp(V((.50,-.30,1.42+.05*sin(3.2*q))),w);roll-=.25*w
    r=p._bake(f,STAND,hips,.06*b+.3*turn,lean,grip,Q(Y,roll),free,.05*b+.24*turn,'ready',t,eyes if eyes is not None else ball.location)
    if pose=='protest' and w>.3:hand(p,f,V((-.50,-.30,1.44+.05*sin(3.2*q+.6))))
    return r
def shuffle(p,t,f,delta,n,duration,eyes=None):
    """Lead foot out, trail foot closes, from p.origin to p.origin+delta (player space). One shoe is always planted."""
    delta=V(delta);lead=0 if delta.x>0 or (delta.x==0) else 1
    def foot(i,at):
        beat=max(0,min(1,at/duration))*2*n-(i!=lead);pair=max(0,min(n-1,int(beat//2)));u=max(0,min(1,beat-2*pair))
        return STAND[i]+delta*((pair+ease(u))/n)+Z*(.062*sin(pi*u))
    gap=duration/n;hips=V((0,0,0))
    for j in range(13):
        at=t+.05+gap*(j-6)/12;hips+=(foot(0,at)+foot(1,at))/26
    go=ease((t+.12)/.2)*(1-ease((t-duration+.1)/.28));beat=2*pi*t/gap;q=f/fps*2.7+1.9*players.index(p);b=sin(q)*(1-go)
    hips.x+=.034*b;hips.z=.80+.014*cos(1.6*q)*(1-go)-go*(.085+.018*cos(beat));swing=.05*sin(beat)*go
    grip=hips+_READY-.82*Z+V((0,swing,.02*go));free=hips+_OFF-.82*Z+V((0,-swing,.03*go))
    return p._bake(f,[foot(i,t) for i in (0,1)],hips,.1*sin(beat)*go,.16+.07*go,grip,Q(Y,.55),free,-.1*sin(beat)*go,'shuffle',t,eyes if eyes is not None else ball.location)
def run(p,t,f,stride=1.15,period=.44,eyes=None):
    """A forward run along local -Y at stride/period metres a second. Shoes alternate; each is planted half the time."""
    phase=t/period
    def foot(i):
        a=phase+.5*i;k=floor(a);w=(a-k)/.62;u=ease(w) if w<1 else 1
        return V(((.13,-.13)[i],-stride*(k+u-.5*i),.17*sin(pi*min(1,w))))
    a=2*pi*phase;hips=V((.02*sin(a),-stride*(phase+.32),.775+.022*cos(2*a)));pump=.24*sin(a)
    grip=hips+V((.30,-.24+pump,.20));free=hips+V((-.30,-.24-pump,.20))
    return p._bake(f,[foot(0),foot(1)],hips,-.18*sin(a),.36,grip,Q(Y,1.1)@Q(X,-.3),free,.2*sin(a),'run',t,eyes if eyes is not None else ball.location)

def screen(pt):
    x,y,w=world_to_camera_view(s,cam,V(pt));return [round(1080*x),round(1920*(1-y)),round(w,3)]
def shoot(shots,motion,camera,marks=lambda j,t,u:{}):
    """shots: (word index, name, clock start, clock end, [exact clock times to hit]). motion returns (poses, ball path, flight, its clock)."""
    words=json.loads((out/'words.json').read_text());W=words['words'];s.frame_start=1;s.frame_end=ceil((words['duration']+.65)*fps)
    rows=[];samples=[];begin=[round(W[a[0]]['start']*fps) for a in shots]+[s.frame_end]
    for (_,j,lo,hi,*hits),i0,i1 in zip(shots,begin,begin[1:]):
        count=i1-i0;knots={0:lo,count-1:hi}
        for h in (hits[0] if hits else []):
            assert lo<h<hi,(j,h);knots[round((count-1)*(h-lo)/(hi-lo))]=h
        ids=sorted(set(knots)|{count//2});s.timeline_markers.new(j,frame=i0+1)
        for i in ids if proof else range(count):
            a=max(k for k in knots if k<=i);b=min(k for k in knots if k>=i);u=i/(count-1);f=i0+i+1
            t=knots[i] if i in knots else knots[a]+(knots[b]-knots[a])*(i-a)/(b-a)
            for p in players:_key(p.objects['Grip.R'],f,rotation=Q())
            poses,path,flight,clock=motion(j,t,f,u,i/fps)
            assert len(poses)==len(players)
            for p in players:
                h=max(0,1-abs((f/fps+.7*players.index(p))%2.9-1.45)/.08)
                for e in next(o for o in p.head[0].children if o.name.startswith('Face')).children:
                    if e.name.startswith('Eye'):e.scale.z=1-.92*h;e.keyframe_insert(data_path='scale',frame=f)
            eye,at,lens=camera(j,t,u);cam.location=V(eye);cam.rotation_quaternion=(V(at)-V(eye)).to_track_quat('-Z','Y');cam.data.lens=lens
            cam.data.keyframe_insert(data_path='lens',frame=f)
            for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
            s.frame_set(f)
            r=dict(frame=f,cut=f if proof else j,shot=j,u=u,t=t,motion=dict(players=poses,ball=path),ball=screen(ball.location),heads=[screen(head(p)) for p in players],
                   hit=bool(hits) and t in hits[0],marks={k:[screen(q) for q in v] for k,v in marks(j,t,u).items()})
            if flight:r['trail']=[screen(flight.at(clock-.014*k)[0]) for k in range(12) if clock-.014*k>=0]
            rows.append(r)
            if i in ids:samples.append(f-1)
    assert proof or len(rows)==s.frame_end
    check_take(s,rows);print('Checked',name,len(rows),flush=True)
    (out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
    s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
    if proof:render_poses()
