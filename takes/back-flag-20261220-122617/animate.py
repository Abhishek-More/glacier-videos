import bpy, sys, math, json
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
assets=out.parents[1]/'blender'
sys.path.insert(0,str(assets))
from character import add_pip,check_reach
bpy.ops.wm.open_mainfile(filepath=str(assets/'bouldering-wall.blend'),use_scripts=False)
s=bpy.data.scenes['Hip Turn'];bpy.context.window.scene=s;s.name='Back Flag'
p=add_pip(s,'bouldering');bones=p['Climber | rig'].pose.bones
cam=s.camera; cam.data.lens=43;cam.data.dof.use_dof=False
s.render.fps=30;s.render.resolution_percentage=100;s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=8;s.render.image_settings.color_mode='RGB'
s.eevee.taa_render_samples=6
s.view_settings.exposure=.38
for light in ('Rim','Top strip','Bounce'):s.objects[light].data.use_shadow=False
holds={int(o.name[5:7]):o for o in s.objects if o.name.startswith('Hold ')}
# Positive X is the climber's left. Preserve Pip's hand and shoe offsets on the original holds.
R=V((-.291,.086,2.027));L=V((.336,.093,1.68));F=V((-.205,.054,.315));target=V((.51,.093,1.875))
for i,name,pos in [(1,'Grip.L',L),(2,'Grip.R',R),(4,'Pivot.R',F)]:
    holds[i].location+=pos-p[name].location;p[name].location=pos
holds[7].location=target-V((.011,.093,.06))
for i in (3,5,6,10,14,16,17,18): holds[i].location.x+=1.9
holds[11].location.x=-.79;holds[12].location.x=-.85;holds[13].location.x=.84
p['Elbow guide.R'].location=(-.63,.49,1.43);p['Elbow guide.L'].location=(.66,.53,1.13)
p['Knee guide.R'].location=(-.68,.04,.6)
# Tilt the studio with the rig for a shallow overhang, keeping IK in wall coordinates.
plane=bpy.data.objects.new('Wall angle',None);s.collection.objects.link(plane)
for o in list(s.objects):
    if not o.parent and (o.type=='MESH' or o.name.startswith(('Hold ','Volume ','Move climber'))):o.parent=plane
plane.rotation_euler.x=-.105
s.view_layers[0].update()
rotation=plane.matrix_world.copy()
shots=json.loads((out/'shots.json').read_text());timing=json.loads((out/'words.json').read_text());words=timing['words']
beats=[words[i]['start'] for i in [0,19,33,56,79,98,111,127]]
N=math.ceil((timing['duration']+.56)*30);s.frame_start=1;s.frame_end=N
for t,shot in zip(beats,shots):s.timeline_markers.new(shot['label'],frame=round(t*30)+1)
# Each phase: sink, flag, release, rotation, catch. Repeat the same movement for the slow analysis.
start=(0,0,0,0,0);lo=(1,0,0,0,0);bad=(0,0,1,1,0);correct=(1,1,0,0,0);hover=(1,1,1,0,0)
keys=[(0,start),(2.53,start),(3.43,(0,0,1,0,0)),(3.85,(0,0,1,0,0)),(5.2,bad),(8.34,bad),(8.37,start),(10.1,start),(11.65,bad),(11.97,bad),(12,start),(12.54,start),(14.58,correct),(14.94,correct),(14.97,start),(20.1,start),(21.36,lo),(23.91,lo),(27.65,correct),(28.2,correct),(28.23,lo),(28.9,lo),(32.43,correct),(36.41,correct),(37.85,hover),(39.87,hover),(39.9,(1,.63,1,0,0)),(40.96,(1,.63,1,.32,0)),(41.91,(1,.63,0,0,0)),(42.36,(1,.63,0,0,0)),(44.42,correct),(45.14,correct),(46.01,hover),(47.2,hover),(48.53,(1,1,1,0,1)),(51,(1,1,1,0,1))]
neck=bones['neck'].rotation_quaternion.copy()
tracks=[];errors={};seen={};frames=[]
def point(x):
    co=world_to_camera_view(s,cam,rotation@x);return (round(co.x*1080),round((1-co.y)*1920))
def key(obj,prop,value,f):
    setattr(obj,prop,value);obj.keyframe_insert(data_path=prop,frame=f)
for i in range(0,N,2):
    t=i/30;f=i+1
    a,b=next((a,b) for a,b in zip(keys,keys[1:]) if a[0]<=t<=b[0]);u=(t-a[0])/(b[0]-a[0]);u=u*u*(3-2*u)
    sink,flag,release,swing,catch=vals=tuple(x+(y-x)*u for x,y in zip(a[1],b[1]))
    beat=max(j for j,at in enumerate(beats) if t>=at-.001)
    view=shots[beat]['camera']
    if t<2.5:view='target'
    if 15<=t<17:view='wide'
    if 18.3<=t<20.14:view='plant'
    if 20.14<=t<21.9:view='sink'
    if 22<=t<23.88:view='hands'
    if 28.23<=t<30.6:view='shoe'
    if 42.4<=t<45.2:view='shoe'
    if 48.1<=t:view='target'
    hips=V((.12-.258*flag-.105*swing,.385+.192*swing-.038*flag,1.04-.101*sink+.024*catch-.028*swing))
    leg=V((.379,.204,.11)).lerp(V((-.727,.332,.233)),flag)+V((-.12*swing+.023*catch,.225*math.sin(math.pi*flag)+.52*swing,.146*swing+.065*math.sin(math.pi*flag)))
    hand=L+V((.047*release+.08*swing,.113*release+.39*swing,.078*release-.07*swing))
    hand=hand.lerp(target,catch)+V((0,.035,.045))*math.sin(math.pi*catch)
    key(p['Hips'],'location',hips,f);key(p['Hips'],'rotation_quaternion',Q((0,0,1),-.69+.94*swing+.39*flag),f)
    key(p['Pivot.L'],'location',leg,f);key(p['Pivot.L'],'rotation_quaternion',Q((0,1,0),.52+.23*flag),f)
    key(p['Knee guide.L'],'location',(.78-.33*flag,.04+.37*flag+.43*swing,.66),f)
    key(p['Grip.L'],'location',hand,f)
    key(bones['neck'],'rotation_quaternion',neck@Q((0,1,0),.62-.45*flag-.32*swing),f)
    x,z,r,yaw,pitch={'rear':(-.074,1.015,3.82,0,.015),'wide':(0,1.01,4.05,.12,.065),'quarter':(.012,1.02,3.87,.48,.07),'shoulder':(.163,1.43,2.19,.82,.13),'target':(.157,1.68,2.31,.35,.095),'plant':(-.12,.539,1.89,-.18,.17),'sink':(.026,1.03,2.11,.38,.15),'hands':(.085,1.59,2.28,.15,.09),'shoe':(-.138,.604,3,.045,.08)}[view]
    if view=='quarter' and t>45:x=-.082
    if view=='shoe':x=-.18;r=3.32
    offset=V((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
    key(cam,'location',rotation@(V((x,.257,z))+r*offset),f);key(cam,'rotation_quaternion',rotation.to_quaternion()@(-offset).to_track_quat('-Z','Y'),f)
    s.frame_set(f)
    try:check_reach(p,f)
    except ValueError as e:
        k=str(e).split(': ')[1];errors.setdefault(k,[]).append((t,vals))
    ident=(view,*(round(v,5) for v in vals));idx=seen.setdefault(ident,f)
    item=dict(frame=idx,view=view,beat=beat,hand=point(hand),right=point(R),foot=point(F),shoe=point(leg),hips=point(hips),goal=point(target),flag=flag)
    tracks.extend([item,item]);frames.append(idx)
print('RENDER',len(seen),flush=True)
for k,v in errors.items():print('IK',k,len(v),v[0],v[-1],flush=True)
(out/'tracks.json').write_text(json.dumps(tracks[:N]))
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
s.render.filepath=str(out/'frames'/'shot_');s.frame_step=2
if 'render' in sys.argv:
    assert not errors
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Back Flag.blend'),compress=True)
    import itertools
    for _,span in itertools.groupby(enumerate(sorted(set(frames))),lambda x:x[1]-2*x[0]):
        ids=[x[1] for x in span]
        s.frame_start,s.frame_end=ids[0],ids[-1]
        bpy.ops.render.render(animation=True)
else:
    s.render.resolution_percentage=32;s.eevee.taa_render_samples=3
    for j,t in enumerate([.4,3.5,5.3,9.7,16.1,18.7,20.9,22.6,25.6,27.7,30.5,32.97,38.4,40.94,47.4,49]):
        if j not in (0,1,2,9,10,14,15):continue
        s.frame_set(tracks[round(t*30)]['frame']);s.render.filepath=str(out/f'look{j:02}.png');bpy.ops.render.render(write_still=True)
