from pathlib import Path
import bpy,json,sys
from mathutils import Vector as V, Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
from math import pi,sin,cos
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parents[2]/'blender'))
from paddle_court import court
from pickleball import Flight,Shot,RADIUS,netheight,ease,check_take,Z
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,ball,player=court();fps=s.render.fps
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):obj.scale.z=2.2;obj.location.z=2.2
blue=player((5.31,2.42,0));straight=blue.origin.copy();P=blue.contact('dink')
red=player((1.94,-2.58,0),pi,rival=True)
feed=Flight((5.336612,.761495,RADIUS),(1.55,3.6,3.53645),(18,0,0))
bad=Shot(blue,'dink',(0,-4.8,2.64),(-9,0,0),incoming=feed,arrival=.31)
clip=.391854
point,v,w,q=bad.outgoing.at(clip)
assert abs(point.y-RADIUS-.011)<.0001 and netheight(point.x)-.047<point.z<netheight(point.x)
fall=Flight(point,(0,-.24*v.y,v.z*.81),w*.6,q)
angle=-.985;blue.facing=Q(Z,angle);blue.origin+=P-blue.contact('dink');cross=blue.origin.copy()
good=Shot(blue,'dink',(0,-8.15,3.29),(-9,0,0),incoming=feed,arrival=.31)
land=good.outgoing.at(.808)[0];center=good.outgoing.at(.4476)[0]
assert 0<land.x<3.048 and -2.134<land.y<0 and land.z<.04
assert abs(center.y)<.003 and abs(center.x-3.048)<.02 and center.z>netheight(center.x)+RADIUS
print('Tape',point,'center',center,'bounce',land,flush=True)
def look(at,offset,d):
    axis=V(offset).normalized();cam.location=V(at)+d*axis;cam.rotation_quaternion=(-axis).to_track_quat('-Z','Y')
def camera(j,u):
    if j=='snag':look((5.77,.06,.852),(.37,-1,.19),1.29)
    if j=='drop':look((5.69,.27,.48),(-1,.53,.32),2.62)
    if j=='lane':look((5.53,1.08,.79),(.37,-1,.68),4.65)
    if j=='feed':look((5.46,1.75,.68),(.28,-1,.65),4.42)
    if j=='strike':look((5.64,1.78,.79),(1,-.54,.35),2.18)
    if j=='straight':look((5.66,.97,.88),(1,-.51,.44),4.83)
    if j=='tape':look((5.8,.08,.887),(-1,.52,.22),1.25)
    if j=='net':look((4.31,.35,.66),(1,-.28,.41),5.54)
    if j=='edge':look((5.87,0,.54),(.11,-1,.19),2.63)
    if j=='middle':look((3.048,0,.54),(.11,-1,.19),3.42)
    if j=='extra':look((3.048,0,.91),(.15,-1,.14),1.89)
    if j=='rise':
        e=ease(u);a=.86-.827*e
        look((3.67,.18,.32-.27*e),(sin(a),.23*sin(a),cos(a)),10.85+1.44*e)
    if j=='lift':look((5.83,1.82,.76),(-.8,-1,.32),4.03)
    if j=='clear':look((3.04,.06,.93),(.49,-1,.18),4.52)
    if j=='land':look((1.33,-1.24,.39),(-1,.16,.53),3.94)
    if j=='replay':look((3.67,.15,.51),(1,.52,1.24),11.37)
    if j=='room':look((3.67,.2,.3),(.28,.07,1),12.12)
    if j=='low':look((3.03,0,.95),(-.33,1,.18),3.67)
    if j=='finish':look((1.2,-1.2,.53),(-1,-.03,.46),3.66)
    if j=='again':look((3.48,.17,.7),(-1,-.31,1.36),11.86)
def screen(p):
    x,y,_=world_to_camera_view(s,cam,V(p));return [round(1080*x),round(1920*(1-y))]
# Each cut samples physical seconds on the same two dinks. The tape starts a separate rebound.
cuts=[(0,'snag',clip,clip+.095),(.76,'drop',clip+.096,clip+.377),(2.08,'lane',.03,clip),
      (4.16,'feed',-.31,-.056),(5.15,'strike',-.055,.085),(5.95,'straight',.09,.352),
      (6.9,'tape',.354,clip),(7.44,'tape',clip+.002,clip+.121),(8.25,'net',.067,.379),
      (9.5,'edge',.214,clip),(12,'middle',.329,.493),(13.83,'extra',.393,.497),
      (16.08,'rise',-.23,.8),(19.2,'lift',-.25,.173),(20.09,'clear',.328,.566),
      (20.92,'land',.655,.998),(22.54,'replay',-.29,1.01),(23.88,'room',.012,.76),
      (25.25,'low',.357,.547),(25.96,'finish',.737,.983),(26.75,'again',-7/24,1),(28.083333,'end',0,0)]
proof='proof' in sys.argv;rows=[];samples=[];s.frame_start=1;s.frame_end=round(cuts[-1][0]*fps)
for (start,j,lo,hi),(stop,*_) in zip(cuts,cuts[1:]):
    a,b=round(start*fps),round(stop*fps);hit=round(-lo*(b-a-1)/(hi-lo)) if lo<0<hi else None
    s.timeline_markers.new(j,frame=a+1)
    use=sorted({0,(b-a)//2,b-a-1}|({hit} if hit is not None else set()))
    for k in (use if proof else range(b-a)):
        u=k/(b-a-1);t=lo+(hi-lo)*u;f=a+k+1
        if hit is not None:t=lo*(1-k/hit) if k<hit else hi*(k-hit)/(b-a-1-hit)
        ok=start>=12;blue.facing=Q(Z,angle if ok else 0);blue.origin=cross if ok else straight
        if not ok and lo>=clip:
            path=fall.bake(ball,t-clip,f);pose=blue.stroke('dink',t,f,watch=ball.location,pace=bad.pace)
            motion={'players':dict([pose]),'ball':path}
        else:motion=(good if ok else bad).sample(ball,t,f)
        name,pose=red.move((.39,0) if ok else (-.25,0),t,f,watch=ball.location);motion['players'][name]=pose
        camera(j,u)
        cam.data.clip_start=5 if j in ('rise','replay','room','again') else .035
        cam.data.keyframe_insert(data_path='clip_start',frame=f)
        for prop in ['location','rotation_quaternion']:cam.keyframe_insert(data_path=prop,frame=f)
        s.frame_set(f);row=dict(frame=f,cut=f if proof else a,shot=j,t=t,u=u,ball=screen(ball.location),motion=motion)
        if j in ('edge','middle','extra'):
            x=6.096 if j=='edge' else 3.048
            row['ruler']=[screen((x,0,z)) for z in [0,netheight(x),netheight(x)+.0508]]
        if j in ('rise','replay','room','again'):
            row['route']=[screen(good.outgoing.at(i*.808/40)[0]) for i in range(41)]
            row['line']=[screen(P),screen((P.x,-1.25,.04))]
        if j in ('land','finish'):row['target']=screen(land)
        if k in use:samples.append(f-1)
        rows.append(row)
check_take(s,rows);print('Checked',len(rows),'frames',flush=True)
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else 'crosscourt.blend')),compress=True)
render_poses()
