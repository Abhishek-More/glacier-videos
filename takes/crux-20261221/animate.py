import bpy, sys, math, json
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root.parent/'blender'))
from character import check_reach
kind,folder,mode=sys.argv[-3:]
out=root/folder
s=bpy.context.scene;s.name=kind
for o in list(s.objects)+[s.camera.data]:o.animation_data_clear()
s.timeline_markers.clear()
p=s.objects;b=p['Climber | rig'].pose.bones;cam=s.camera
plane=p['Wall angle'];plane.rotation_euler.x={'quiet':0,'rest':-.05,'dead':-.08}[kind]
s.view_layers[0].update();rot=plane.matrix_world.copy()
holds={int(o.name[5:7]):o for o in p if o.name.startswith('Hold ')}
L=V((.38,.093,1.753));R=V((-.252,.086,2.05));F=V((-.42,.054,.283));G=V((.413,.045,.266));target=V((.476,.093,1.99))
if kind=='quiet':
    F=V((-.25,.054,.184));R=V((-.332,.086,1.997));target=V((-.48,.054,.431))
if kind=='dead':
    R.z=1.912;L=V((.31,.093,1.786));G.z=.342;F.z=.342;target=V((.493,.093,2.12))
    p['Volume 02 | Blue granite'].location.x+=.31
for i,loc,offset in [(1,L,(.011,.093,.049)),(2,R,(.024,.086,.081)),(4,F,(.002,.054,.047)),(3,G,(.008,.045,.048)),(7,target,(.011,.093,.06))]:
    holds[i].location=loc-V(offset)
if kind=='quiet':
    holds[7].location.x+=2
    step=holds[4].copy();s.collection.objects.link(step);step.location=target-V((.002,.054,.047))
p['Knee guide.L'].location=(.72,.03,.63);p['Knee guide.R'].location=(-.73,.04,.64)
p['Elbow guide.L'].location=(.69,.39,1.39);p['Elbow guide.R'].location=(-.64,.38,1.44)
flat={side:b['foot_'+side].bone.matrix_local.to_quaternion() @ p['Toe edge.'+side].matrix_basis.to_quaternion().inverted() for side in 'LR'}
neck=Q((.9442,-.1217,-.1088,.2861)).normalized()
timing=json.loads((out/'words.json').read_text());script=json.loads((out/'script.json').read_text());words=timing['words']
N=math.ceil((timing['duration']+.68)*30);s.frame_start=1;s.frame_end=N;s.frame_step=1
beats=[];n=0
for beat in script['beats']:
    at=words[n]['start'];beats.append(at);n+=len(beat['narration'].split());s.timeline_markers.new(beat['shotHint'][:60],frame=round(at*30)+1)
views={'rear':(0,.96,3.94,0,.035),'quarter':(.015,.97,4.03,.4,.08),'toe':(-.369,.356,1.52,-.31,.16),'detail':(-.417,.444,1.125,-.58,.12),'leg':(0,.614,2.8,.04,.11),'sink':(0,.895,2.53,.27,.14),'arm':(-.174,1.672,2.06,-.25,.06),'side':(-.104,1.5,2.69,-.73,.08),'target':(.217,1.797,2.05,.36,.065),'hands':(.035,1.68,2.42,.14,.045),'high':(.12,1.36,3.12,.32,.06),'left':(.22,1.73,2.19,.71,.095)}
if kind=='quiet':
    cuts=[(0,'toe'),(2.97,'detail'),(5.2,'quarter'),(7.03,'toe'),(9.12,'rear'),(12.94,'hands'),(14.96,'toe'),(17.12,'detail'),(19.44,'rear'),(21.49,'leg'),(23.76,'quarter'),(25.27,'toe'),(28.96,'detail'),(33.32,'quarter'),(35.05,'toe'),(36.55,'rear'),(38.56,'leg'),(43.2,'quarter')]
    # Horizontal transfer, rise, step height, toe corrections, looking down.
    start=(0,0,0,0,1);left=(1,0,0,0,1);air=(1,0,.68,0,1);hover=(1,0,.86,0,1);land=(1,0,1,0,1);stand=(0,1,1,0,0)
    keys=[(0,left),(.88,(1,0,.82,1,0)),(1.31,(1,0,1,1,0)),(2.14,(1,0,1,1,0)),(2.39,(1,0,.92,0,1)),(2.66,(1,0,1,-1,1)),(3.76,(1,0,1,-1,1)),(3.99,(1,0,.92,-.4,1)),(4.24,land),(5.19,land),(5.2,left),(5.66,(1,0,.28,0,1)),(6.29,(1,0,.49,0,0)),(7.38,(1,0,.67,0,0)),(8.49,(1,0,.86,0,0)),(9.11,(1,0,.86,0,0)),(9.12,(0,0,0,0,0)),(13.78,(0,0,0,0,0)),(14.95,start),(19.5,start),(21.17,left),(21.97,left),(23.52,(1,0,.3,0,1)),(25.22,(1,0,.3,0,1)),(27.17,hover),(29.11,hover),(30.81,land),(33.32,land),(34.96,(.05,.1,1,0,1)),(36.5,(.05,.1,1,0,1)),(37.95,stand),(38.55,stand),(38.56,start),(39.81,left),(40.86,hover),(41.56,land),(42.86,stand)]
    samples=[.34,1.35,2.66,4.3,6.54,8.13,10.16,13.45,16.12,18,20.99,22.92,24.5,27.9,29.48,31.89,34.74,35.7,37.96,40.6,41.6,42.8,43.64,44.88]
if kind=='rest':
    cuts=[(0,'arm'),(2.8,'high'),(4.88,'rear'),(7.1,'arm'),(10.16,'quarter'),(12.12,'hands'),(14.24,'leg'),(16.24,'rear'),(18.07,'sink'),(21.04,'arm'),(24.7,'high'),(27.44,'side'),(30.96,'rear'),(36.24,'quarter'),(37.45,'hands'),(39.2,'quarter'),(41.84,'rear')]
    top=(0,0,0);low=(1,0,0);look=(1,1,0)
    keys=[(0,(.34,0,0)),(.7,top),(1.5,top),(2.64,(.05,.33,0)),(3.8,top),(5.54,top),(7.16,(.04,0,0)),(8.19,top),(9.56,(0,1,0)),(12.03,top),(17.95,top),(20.57,low),(21.03,low),(21.04,top),(22.77,low),(29.88,low),(31.98,low),(33.52,(.14,0,0)),(34.5,(.14,0,0)),(35.8,low),(37.27,low),(38.41,look),(39.59,look),(40.32,(.32,1,.15)),(40.98,(.04,1,1)),(41.56,(.16,1,1))]
    samples=[.83,2.35,3.25,5.62,7.8,9.72,11.28,13.08,15.17,16.84,18.58,20.6,21.13,22.95,25.65,28.58,31.76,33.79,35.83,37.72,40.54,41.32,42.53,43.56]
if kind=='dead':
    cuts=[(0,'target'),(1.75,'quarter'),(3.36,'rear'),(7.48,'quarter'),(9.6,'rear'),(13.68,'target'),(16.88,'leg'),(19.22,'sink'),(21.28,'quarter'),(23.05,'high'),(26.08,'target'),(29.62,'rear'),(31.6,'left'),(35.04,'quarter'),(37.36,'rear'),(43.2,'high')]
    base=(.47,0);dip=(0,0);late=(1,.61);miss=(.8,1);catch=(1,1);settle=(.78,1)
    keys=[(0,dip),(.63,late),(.99,miss),(1.31,(.74,.92)),(2.29,base),(3.35,base),(3.36,dip),(4.28,dip),(5.91,late),(6.93,miss),(7.55,(.68,.86)),(8.88,base),(17.98,base),(20.57,dip),(21.36,dip),(22.98,(.77,.32)),(24.65,catch),(26.07,catch),(26.08,dip),(26.44,dip),(27.64,(.56,.38)),(29.13,catch),(35.02,catch),(36.58,settle),(37.35,settle),(37.36,base),(39.18,base),(39.84,dip),(40.03,dip),(40.46,(.63,.39)),(40.84,catch),(41.22,settle)]
    samples=[.17,.98,2.66,3.83,5.82,6.96,8.65,10.85,14.58,17.33,20.34,21.73,22.76,24.87,26.52,27.83,29.23,30.91,33,36.61,39.81,40.58,41.38,44.72]
keys.append((60,keys[-1][1]))
def point(v):
    pt=world_to_camera_view(s,cam,rot@v);return (round(pt.x*1080),round((1-pt.y)*1920))
def key(obj,prop,value):
    setattr(obj,prop,value);obj.keyframe_insert(data_path=prop,frame=f)
seen={};tracks=[];errors={};angles=[];reach=[]
for i in range(0,N,2):
    f=i+1;t=i/30
    a,c=next((a,c) for a,c in zip(keys,keys[1:]) if a[0]<=t<c[0]);u=(t-a[0])/(c[0]-a[0]);u=u*u*(3-2*u)
    vals=tuple(x+(y-x)*u for x,y in zip(a[1],c[1]));cut,view=max(v for v in cuts if v[0]<=t)
    idx=seen.setdefault((view,*(round(x,5) for x in vals)),f)
    if idx!=f:
        tracks.extend([dict(tracks[idx-1],cut=cut)]*2);continue
    hand=L.copy();foot=F.copy();look=.38;down=0
    if kind=='quiet':
        shift,rise,step,adjust,down=vals;look=-.24
        hips=V((.015+.124*shift-.123*rise,.363-.061*rise,.976-.021*shift+.167*rise))
        d=min(1,step/.86);foot=F.lerp(target,d)+V((.055*adjust,.131*math.sin(math.pi*d),.083*min(d,(1-step)/.14)))
    if kind=='rest':
        drop,scan,move=vals;look=.23+.55*scan
        hips=V((.008,.306+.054*drop,1.125-.263*drop));hand=hand.lerp(target,move)+V((.03,.084,.05))*math.sin(math.pi*move)
    if kind=='dead':
        rise,move=vals;look=.67
        hips=V((.006+.057*rise,.401-.093*rise,.871+.306*rise));hand=hand.lerp(target,move)+V((.051,.094,.02))*math.sin(math.pi*move)
    key(p['Hips'],'location',hips);key(p['Hips'],'rotation_quaternion',Q((0,0,1),-.69));key(p['Grip.L'],'location',hand);key(p['Grip.R'],'location',R)
    key(b['neck'],'rotation_quaternion',neck@Q((0,1,0),look)@Q((1,0,0),-.74*down))
    for side,loc,sign in [('L',G,1),('R',foot,-1)]:
        key(p['Pivot.'+side],'location',loc)
        pitch=.08+max(0,.87-(hips.z-loc.z))*.94
        yaw=.98
        if kind=='quiet' and side=='R':
            yaw-=.41*min(1,step/.8)*(1-rise)
            pitch-=.31*min(1,step/.8)*(1-rise)
        if kind=='quiet' and side=='L':pitch+=.196*shift
        roll=.105*sign if kind!='rest' else 0
        key(p['Pivot.'+side],'rotation_quaternion',Q((0,0,1),sign*yaw)@Q((1,0,0),pitch)@Q((0,1,0),roll)@flat[side])
    x,z,r,yaw,pitch=views[view];offset=V((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
    key(cam,'location',rot@(V((x,.257,z))+r*offset));key(cam,'rotation_quaternion',rot.to_quaternion()@(-offset).to_track_quat('-Z','Y'))
    s.frame_set(f)
    try:check_reach(p,f)
    except ValueError as err:errors.setdefault(str(err).split(': ')[1],[]).append(t)
    for side in 'LR':
        shoe=b['foot_'+side];orientation=(shoe.matrix@shoe.bone.matrix_local.inverted()).to_3x3();angles.append((round(math.degrees((-b['calf_'+side].vector).angle(orientation@V((0,0,1)))),2),side,t))
    arm=b['upperarm_R'];elbow=arm.tail;wrist=b['hand_R'].head;reach.append((round((wrist-arm.head).length,4),t))
    tracks.extend([dict(frame=f,cut=cut,view=view,foot=point(foot),left=point(G),hand=point(hand),goal=point(target),right=point(R),hips=point(hips),elbow=point(elbow),wrist=point(wrist),shoulder=point(arm.head))]*2)
print(kind,len(seen),'poses; max tilt',*[max(x for x in angles if x[1]==k) for k in 'LR'],'right arm extension',min(reach),max(reach),'IK',[(k,len(v),min(v),max(v)) for k,v in errors.items()],flush=True)
(out/'tracks.json').write_text(json.dumps(tracks[:N]));(out/'samples.json').write_text(json.dumps(samples))
s.frame_set(1);s.render.filepath=str(out/'frames'/'shot_');bpy.context.preferences.filepaths.save_version=0
if mode=='preview':
    s.render.resolution_percentage=25;s.eevee.taa_render_samples=3
    for j,t in enumerate(samples):
        s.frame_set(tracks[round(t*30)]['frame']);s.render.filepath=str(out/f'look{j:02}.png');bpy.ops.render.render(write_still=True)
if mode=='render':
    assert not errors and max(angles)[0]<31
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(kind+'.blend')),compress=True)
    from frames import render_poses
    render_poses()
