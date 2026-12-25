from pathlib import Path
import bpy,sys,math,json
from math import sin,cos,pi,sqrt
from mathutils import Quaternion as Q,Vector as V
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parents[1]/'blender'))
from climbing import Climber,FEET,HANDS,GRAVITY,ease,center,knees,X,Y,Z
from frames import render_poses
s=bpy.context.scene;p=s.objects;cam=s.camera
for o in [*p,cam.data]:o.animation_data_clear()
s.frame_set(1);s.timeline_markers.clear();c=Climber(p)
N=math.ceil((json.loads((out/'words.json').read_text())['duration']+.65)*30);s.frame_end=N
# A low move over a padded floor. Surface at z=.04.
bpy.ops.mesh.primitive_cube_add(location=(0,2,-.05));mat=bpy.context.object;mat.dimensions=(9,4,.18)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);mat.data.materials.append(bpy.data.materials['Ink | carbon'])
bevel=mat.modifiers.new('Mat edge','BEVEL');bevel.width=.038;bevel.segments=4
start={FEET[0]:V((.35,.045,.34)),FEET[1]:V((-.35,.054,.34))}
land={FEET[0]:V((.277,.585,.04)),FEET[1]:V((-.251,.534,.04))}
low=V((-.478,.172,1.664));dome=V((.146,0,1.803));top=V((.293,.108,1.924));match=V((.016,.105,1.928))
neutral=[p[k].rotation_quaternion.copy() for k in HANDS]
def wrists(left,right):
    for k,rest,angle in zip(HANDS,neutral,(left,right)):
        p[k].rotation_quaternion=Q(X,angle)@rest
ready=V((-.029,.495,1.111));weighted=V((.105,.395,1.004));away=V((.015,.661,1.132))

def climb(reach,drift,slip,press=0,place=1):
    contacts=start.copy();free={}
    hips=ready.lerp(away,drift).lerp(weighted,press)
    hips.x+=.028*sin(reach*pi);hips.z+=.022*sin(reach*pi)-.021*slip
    phase=min(1,slip/.81)
    wrists(.8*(1-phase),.8*reach*(1-phase))
    if slip:
        # Follow the curved surface with the palm, rolling the wrist clear of the hold.
        a=.78+.965*phase
        free[HANDS[0]]=top+V((.025*slip,.269*(sin(a)-sin(.78)),.223*(cos(a)-cos(.78))+.062*phase))+V((.039,.167,-.14))*ease((slip-.81)/.19)
    elif place<1:
        free[HANDS[0]]=top+V((.067,.142,.071))*(1-place)
    else:contacts[HANDS[0]]=top
    if reach==0:contacts[HANDS[1]]=low
    elif reach==1 and not slip:contacts[HANDS[1]]=match
    else:free[HANDS[1]]=low.lerp(match,reach)+V((-.055,.162,.048))*sin(pi*reach)+V((-.146,.206,-.187))*slip
    c.pose(hips,contacts,free,lean=.064+.166*drift-.082*press,twist=-.076+.095*reach,gaze=.28-.26*slip,
           pitch=(.12+.075*drift,.16+.056*drift),yaw=.83,spread=.66)

def fall(u,impact=0):
    # Reach for the mat with both feet. The root correction keeps COM ballistic.
    wrists(0,0)
    drift=ease(u);squash=ease(impact/.135)-.8*ease((impact-.135)/.34)
    hips=V((.015,.661,1.111)).lerp(V((.009,.805,.978)),drift)-Z*.191*squash
    free={HANDS[0]:V((.357,.351,1.65)).lerp(V((.463,.576,1.53)),drift)-Z*.24*squash,
          HANDS[1]:V((-.13,.311,1.741)).lerp(V((-.476,.604,1.37)),drift)-Z*.26*squash}
    contacts=land if u>=1 else {}
    if u<1:
        for k in FEET:free[k]=start[k].lerp(land[k],drift)
    c.pose(hips,contacts,free,lean=.23-.16*drift+.26*squash,twist=.019*(1-drift),gaze=.02,
           yaw=.83-.59*drift,pitch=(.195*(1-drift),.216*(1-drift)),spread=.66-.31*drift)

climb(1,1,1);origin=center(p);fall(1);delta=center(p)-origin
flight=sqrt(-2*delta.z/GRAVITY);velocity=delta/flight;velocity.z=0
print('Drop',flight,tuple(velocity),flush=True)

def pose(t):
    def ramp(a,b):return ease((t-a)/(b-a))
    if t<.83:climb(1,1,.46+.48*ramp(0,.83));return
    if t<3.12:climb(ramp(1.76,2.55),ramp(1.9,2.78),ramp(2.69,3.12));return
    if t<4.73:
        elapsed=(t-3.12)*flight/.86
        fall(min(1,elapsed/flight),max(0,elapsed-flight))
        if elapsed<flight:c.fly(origin,velocity,elapsed)
        return
    if t<13.04:climb(0,0,0);return
    if t<19.9:climb(ramp(14,16.56),ramp(14.27,16.74),ramp(16.77,19.55));return
    climb(ramp(26.24,27.48),0,0,ramp(23.24,25.88),ramp(20.79,22.31))

shots=[(0,'peel',(.22,.285,1.807),2.53,1.02,.13),(.83,'one',(.025,.26,1.235),3.73,.38,.1),
       (1.81,'miss',(.019,.35,1.22),3.67,.6,.16),(3.03,'floor',(0,.53,.923),4.13,.72,.09),
       (4.73,'round',(.17,.188,1.881),2.38,.38,.31),(6.38,'dome',(.18,.165,1.883),2.09,.84,.25),
       (7.56,'edge',(.243,.177,1.949),1.67,1.09,.15),(9.7,'patch',(.234,.191,1.891),1.84,.92,.24),
       (11.47,'skin',(.246,.164,1.96),1.55,1.22,.19),(13.03,'watch',(.012,.324,1.047),3.52,.62,.13),
       (14.12,'out',(.06,.366,1.141),3.68,1.06,.097),(16.77,'pull',(.09,.35,1.586),2.91,1.08,.18),
       (17.83,'slide',(.202,.294,1.818),2.04,.9,.22),(19.9,'again',(.006,.31,1.254),3.89,.36,.12),
       (20.9,'palm',(.217,.194,1.867),2.18,.95,.24),(22.95,'feet',(0,.23,.58),2.72,.13,.14),
       (24.25,'sink',(.027,.34,1.136),3.58,.93,.1),(26.27,'pair',(.095,.195,1.815),2.69,.12,.31),
       (27.95,'down',(.104,.321,1.23),3.7,.96,.12),(30.8,'end',(.09,.23,1.15),3.86,.17,.21)]
for cut,view,*_ in shots:s.timeline_markers.new(view,frame=round(cut*30)+1)
def screen(pt):
    q=world_to_camera_view(s,cam,pt);return [round(1080*q.x),round(1920*(1-q.y))]
def glove(k):
    o=p['Glove.'+k];return screen(o.matrix_world@(sum(map(V,o.bound_box),V())/8))
proof='proof' in sys.argv
samples=sorted(set(round(t*30) for t in [0,.75,1.34,2.23,2.68,2.95,3.25,3.62,4.04,4.49,5,6.91,8.25,10.2,11.84,13.56,14.54,16.17,17.34,18.33,19.48,20.57,21.82,22.69,23.58,24.5,25.7,26.83,27.6,28.53,30.38,31.47]))
tracks=[];cache={}
for i in samples if proof else range(N):
    t=i/30;f=i+1;cut,j,aim,d,yaw,el=max(row for row in shots if round(row[0]*30)<=i)
    if not proof and tracks and tracks[-1]['view']==j and i%2 and not (1.75<t<4.73 or 26.25<t<27.6):tracks.append(tracks[-1]);continue
    s.frame_set(f);axis=V((sin(yaw)*cos(el),cos(yaw)*cos(el),sin(el)))
    cam.location=V(aim)+d*axis;cam.rotation_quaternion=(-axis).to_track_quat('-Z','Y')
    for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
    pose(t);motion=c.bake(f)
    for k in HANDS:p[k].keyframe_insert(data_path='rotation_quaternion',frame=f)
    key=(j,*(tuple(p[n].location) for n in ['Hips',*HANDS,*FEET,'Move climber']))
    if key not in cache:
        cache[key]=dict(frame=f,view=j,cut=cut,motion=motion,hips=screen(p['Hips'].matrix_world.translation),hand=glove('L'),right=glove('R'),
                        feet=[screen(p[n].matrix_world.translation) for n in FEET],target=screen(dome+V((.1,.13,.16))),
                        curve=[screen(dome+V((.12,.233*sin(a/20),.182*cos(a/20)))) for a in range(2,33)],knees=knees(p))
    tracks.append(cache[key])
(out/'tracks.json').write_text(json.dumps(tracks));(out/'samples.json').write_text(json.dumps([k/30 for k in samples]));s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
if proof:s.render.resolution_percentage=30;s.eevee.taa_render_samples=2
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else 'sloper.blend')),compress=True)
render_poses()
