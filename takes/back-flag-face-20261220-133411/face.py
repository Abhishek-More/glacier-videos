import bpy, math
from mathutils import Matrix, Vector as V, Quaternion as Q
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene; p=s.objects; h=p['Pip | head'];cam=s.camera
center=sum(map(V,h.bound_box),V())/8
for obj in h.parent.children:
    if obj.name.startswith(('Brow','Cheek','Smile','Dimple','Look up','Catchlight')):obj.hide_render=True
ink=bpy.data.materials['Ink | carbon'];white=bpy.data.materials['Ink | paper']
def paint(name,color):
    m=ink.copy();m.name=name;m.node_tree.nodes['Emission'].inputs['Color'].default_value=(*color,1);return m
pink=paint('Guava',(1,.205,.19));peach=paint('Blush',(1,.36,.305));glow=paint('Iris',(.045,.094,.127));lip=paint('Tongue',(1,.175,.14))
# Build curved decals in the plane of the headband. X is screen right, -Y points out.
up=V((.175411,.06382,.982425)).normalized();right=V((.193,.07,.038)).cross(up).normalized();front=up.cross(right)
base=Matrix((right,front,up)).transposed()
# Keep the knot just beyond the temple.
base=base@Q((0,0,1),math.radians(-71)).to_matrix()
root=bpy.data.objects.new('Expression',None);s.collection.objects.link(root)
def surface(x,z,d):return V((x,-math.sqrt(.219**2-x*x-z*z)-d,z))
def shape(name,points,material,depth):
    mx=sum(a for a,b in points)/len(points);mz=sum(b for a,b in points)/len(points);verts=[surface(mx,mz,depth)];faces=[];n=len(points)
    for j in range(1,6):
        for i,(x,z) in enumerate(points):
            verts.append(surface(mx+(x-mx)*j/5,mz+(z-mz)*j/5,depth));a=1+(j-1)*n+i;b=1+(j-1)*n+(i+1)%n
            faces.append((0,a,b) if j==1 else (a-n,a,b,b-n))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o);o.parent=root;mesh.materials.append(material);return o
def oval(x,z,w,r,mat,d=.002):
    return shape('Spot',[(x+w*math.cos(t*.09817477),z+r*math.sin(t*.09817477)) for t in range(64)],mat,d)
def arc(x,z,w,r,thick,mat=ink,d=.004):
    c=bpy.data.curves.new('Stroke','CURVE');c.dimensions='3D';c.bevel_depth=thick;c.bevel_resolution=4;c.use_fill_caps=True
    spl=c.splines.new('POLY');spl.points.add(32)
    for i,pt in enumerate(spl.points):
        u=i/16-1;pt.co=(*surface(x+w*u,z+r*(1-u*u),d),1)
    o=bpy.data.objects.new('Stroke',c);o.parent=root;s.collection.objects.link(o);c.materials.append(mat)
    for sign in (-1,1):oval(x+w*sign,z,thick,thick,mat,d)
for sign in (-1,1):
    x=.107*sign
    oval(x,-.067,.030,.014,peach)
    for dx in (-.008,.007):arc(x+dx,-.068,.002,.003,.002,pink)
neutral=set(s.objects)
for sign in (-1,1):
    x=.076*sign
    oval(x,-.019,.0255,.034,ink,.003)
    oval(x,-.034,.0175,.013,glow,.004)
    oval(x-.008,-.006,.0095,.0105,white,.006)
    oval(x+.009,-.030,.0045,.0046,white,.006)
    arc(x,.029,.014,.0055,.0039)
openEyes=set(s.objects)-neutral
arc(0,-.057,.024,-.014,.0055)
grin=set(s.objects)-neutral-openEyes
for sign in (-1,1):arc(.074*sign,-.034,.023,.024,.0068)
closedEyes=set(s.objects)-neutral-openEyes-grin
shape('Happy smile',[(.036*math.cos(i*.09817477),-.054+(.004 if i<32 else .041)*math.sin(i*.09817477))for i in range(64)],ink,.003)
oval(0,-.081,.021,.01,lip,.005)
smile=set(s.objects)-neutral-openEyes-closedEyes-grin
import sys,json
tracks=json.loads((out/'tracks.json').read_text())
swivel=h.parent
# Mount the features in head space so they turn with the band, not with the camera.
root.parent=swivel
root.matrix_world=h.matrix_world@Matrix.Translation(center)@base.to_4x4()
s.view_layers[0].update()
mount=(swivel.matrix_world.inverted()@root.matrix_world).to_quaternion()
poses={}
for f in range(1,s.frame_end+1,2):
    s.frame_set(f)
    poses[f]=swivel.matrix_world.to_quaternion()
swivel.constraints['Copy Rotation'].mute=True
swivel.rotation_mode='QUATERNION'
cam.data.dof.use_dof=False
# The rear technique shots stay on the wall. Move around the shoulder only during holds.
shots=[
    (1,43,'curious',(-.88,.46,.085),1.11,-.115),
    (171,225,'swing',(.99,.12,.08),1.32,-.13),
    (1051,1093,'balance',(-.88,.46,.16),1.13,-.10),
    (1461,1489,'happy',(-.89,.45,.21),1.12,.135),
]
def key(obj,prop,value,f):
    setattr(obj,prop,value)
    obj.keyframe_insert(data_path=prop,frame=f)
last=None
for f in poses:
    s.frame_set(f)
    parent=swivel.matrix_world.to_quaternion()@swivel.rotation_quaternion.inverted()
    aim=poses[f]
    shot=next((v for v in shots if v[0]<=f<v[1]),None)
    happy=False
    blink=False
    if shot:
        first,end,name,eye,dist,tilt=shot
        u=(f-first)/(end-first)
        smooth=u*u*(3-2*u)
        happy=name=='happy'
        blink=name in ('swing','balance') and .365<u<.46
        offset=V(eye).normalized()
        turn={'curious':.19+.31*smooth,'swing':-.5+.39*smooth,'balance':.36-.19*smooth,'happy':.12}[name]
        gaze=Q((0,0,1),turn)@offset
        gaze.z+=.04+.08*math.sin(math.pi*u)*(1 if name=='curious' else -1)
        gaze.normalize()
        axis=V((0,0,1)).cross(gaze).normalized()
        want=Matrix((axis,-gaze,gaze.cross(axis))).transposed().to_quaternion()@Q((0,1,0),tilt*math.sin(math.pi*(.22+.59*u)))
        aim=want@mount.inverted()
        focus=swivel.matrix_world.translation+V((0,0,-.093))
        key(cam,'location',focus+offset*(dist-.052*smooth),f)
        key(cam,'rotation_quaternion',(-offset).to_track_quat('-Z','Y'),f)
        for row in tracks[f-1:f+1]:row.update(view=name,frame=f)
    q=parent.inverted()@aim
    if last and q.dot(last)<0:q.negate()
    key(swivel,'rotation_quaternion',q,f);last=q
    for o in openEyes:key(o,'hide_render',happy or blink,f)
    for o in closedEyes:key(o,'hide_render',not (happy or blink),f)
    for o in smile:key(o,'hide_render',not happy,f)
    for o in grin:key(o,'hide_render',happy,f)
# Opening and balance shots previously reused the first frame of the static pose.
for i,row in enumerate(tracks):
    if row['view']=='target' and row['frame']==1:row['frame']=43
    if row['view']=='shoulder' and row['frame']==1051:row['frame']=1093
s.frame_set(1)
s.render.filepath=str(out/'frames'/'shot_')
if 'render' in sys.argv:
    (out/'tracks.json').write_text(json.dumps(tracks))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Back Flag.blend'),compress=True)
    sys.path.insert(0,str(out.parents[1]/'blender'))
    from frames import render_poses
    render_poses()
else:
    s.render.resolution_percentage=34
    for j,f in enumerate((1,39,43,171,215,1059,1087,1473)):
        if j not in (0,3,4):continue
        s.frame_set(f)
        s.render.filepath=str(out/f'check{j}.png')
        bpy.ops.render.render(write_still=True)
