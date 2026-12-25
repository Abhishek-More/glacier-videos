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
arc(0,-.057,.024,-.014,.0055)
openEyes=set(s.objects)-neutral
for sign in (-1,1):arc(.074*sign,-.034,.023,.024,.0068)
shape('Happy smile',[(.036*math.cos(i*.09817477),-.054+(.004 if i<32 else .041)*math.sin(i*.09817477))for i in range(64)],ink,.003)
oval(0,-.081,.021,.01,lip,.005)
smile=set(s.objects)-neutral-openEyes
s.render.resolution_x=1080;s.render.resolution_y=1350;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.eevee.taa_render_samples=20
cam.animation_data_clear();cam.data.lens=53;cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=5.6
swivel=h.parent;swivel.constraints['Copy Rotation'].mute=True
for frame,name,eye,tilt,turn,dist in [(1,'Curious',(-.88,.46,.085),-.115,.22,1.05),(1455,'Happy',(-.89,.45,.21),.135,.09,1.28)]:
    s.frame_set(frame)
    for o in openEyes:o.hide_render=name!='Curious'
    for o in smile:o.hide_render=name!='Happy'
    gaze=V(eye).normalized();gaze=Q((0,0,1),turn)@gaze
    axis=V((0,0,1)).cross(gaze).normalized();top=gaze.cross(axis)
    want=Matrix((axis,-gaze,top)).transposed()@Q((0,1,0),tilt).to_matrix()
    old=h.matrix_world.copy();pos=old@center
    face=Matrix.Translation(pos)@want.to_4x4()@Matrix.Scale(old.to_scale().x,4)
    target=face@base.inverted().to_4x4()@Matrix.Translation(-center)
    swivel.matrix_world=target@old.inverted()@swivel.matrix_world;root.matrix_world=face;s.view_layers[0].update()
    focus=pos+V((0,0,-.072 if name=='Curious' else -.114));offset=V(eye).normalized();cam.location=focus+offset*dist;cam.rotation_quaternion=(-offset).to_track_quat('-Z','Y');cam.data.dof.focus_distance=dist-.135
    s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
