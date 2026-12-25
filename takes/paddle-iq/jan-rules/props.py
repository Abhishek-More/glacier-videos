"""Shared by the January rules takes: headband colour, a cap and mouth shapes. Import after paddle_court.court()."""
from math import cos,pi,sin
import bpy
from mathutils import Quaternion as Q,Vector as V

def band(p,color='Lime'):
    """The library recolours the band by exact material name, which misses later players. Call for `you`."""
    found=[(o,k) for o in p.head[0].children if hasattr(o.data,'materials') for k,m in enumerate(o.data.materials) if m and (m.name.startswith('Ink | tangerine') or m.name=='Lime')]
    assert found
    for o,k in found:o.data.materials[k]=bpy.data.materials[color]

def shirt(p,rgb=(.018,.63,.44)):
    """Partner green by default, as in the middle and stack videos."""
    p.objects['Pip | kit'].data.materials[3].node_tree.nodes['Emission'].inputs[0].default_value=(*rgb,1)

def _mesh(name,verts,faces,material,parent):
    data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.materials.append(bpy.data.materials[material])
    for f in data.polygons:f.use_smooth=True
    o=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(o);o.parent=parent
    return o

def cap(color='Cobalt',trim='Lime'):
    """A free cap: origin at the centre of the head, brim along local -Y. Key it with wear() or your own flight."""
    root=bpy.data.objects.new('Cap',None);bpy.context.scene.collection.objects.link(root);root.rotation_mode='QUATERNION'
    def dome(name,r,low,material):
        n=40;m=12;verts=[];faces=[]
        for i in range(m):
            a=low+(pi/2-low)*i/m
            verts+=[(r*cos(a)*cos(2*pi*k/n),r*cos(a)*sin(2*pi*k/n),r*sin(a)*1.03) for k in range(n)]
        verts.append((0,0,r*1.03));top=len(verts)-1
        for i in range(m-1):faces+=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for k in range(n)]
        faces+=[((m-1)*n+k,(m-1)*n+(k+1)%n,top) for k in range(n)]
        return _mesh(name,verts,faces,material,root)
    def brim(name,grow,z,thick,material):
        # A curved bill that starts inside the crown and reaches forward.
        rows=[];n=24
        for j in range(8):
            u=j/7
            for k in range(n+1):
                a=-1.06+2.12*k/n;reach=R*.93+(.118+grow)*u*(cos(a*1.12)**.6 if cos(a*1.12)>0 else 0)
                x=sin(a)*(reach+grow*u);y=-cos(a)*(reach+grow*u);rows.append((x,y,z-.035*u-.55*x*x))
        top=[(x,y,q+thick) for x,y,q in rows];w=n+1;c=len(rows);faces=[]
        for j in range(7):
            for k in range(n):
                a=j*w+k;faces+=[(a,a+1,a+w+1,a+w),(c+a+w,c+a+w+1,c+a+1,c+a)]
        edge=[7*w+k for k in range(w)]
        faces+=[(edge[k],edge[k+1],c+edge[k+1],c+edge[k]) for k in range(n)]
        return _mesh(name,rows+top,faces,material,root)
    dome('Cap outline',R+.009,.20,'Graphite');dome('Cap crown',R+.0135,.235,color)
    brim('Bill outline',.008,.041,.004,'Graphite');brim('Bill',0,.0475,.006,trim)
    knob=_mesh('Button',[(.016*sin(b)*cos(a),.016*sin(b)*sin(a),(R+.0135)*1.03+.012*cos(b)) for b in (.01,.8,1.6) for a in [2*pi*k/12 for k in range(12)]],
        [(i*12+k,(i+1)*12+k,(i+1)*12+(k+1)%12,i*12+(k+1)%12) for i in range(2) for k in range(12)],trim,root)
    # Open crown: show the inside when it tumbles.
    for o in root.children:
        for m in o.data.materials:m.use_backface_culling=False
    return root

R=.190

def worn(p,lift=0,tilt=.34):
    """World matrix of a cap on p's head. Call after the pose is baked; lift metres up, tilt radians back."""
    bpy.context.view_layer.update()
    face=next(o for o in p.head[0].children if o.name.startswith('Face'))
    at=face.matrix_world.translation;q=face.matrix_world.to_quaternion()
    return at+q@V((0,0,lift)),q@Q((1,0,0),-tilt)

def wear(c,p,frame,lift=0,tilt=.34):
    c.location,c.rotation_quaternion=worn(p,lift,tilt)
    for prop in ('location','rotation_quaternion'):c.keyframe_insert(data_path=prop,frame=frame)

def bare(p,frame,hidden):
    """Hide the headband while a cap is worn (or show it again)."""
    for o in p.head[0].children:
        if hasattr(o.data,'materials') and any(m and (m.name=='Lime' or m.name.startswith('Ink | tangerine')) for m in o.data.materials):
            o.hide_render=o.hide_viewport=hidden;o.keyframe_insert(data_path='hide_render',frame=frame)

def mouth(p,frame,kind='neutral',amount=1):
    """neutral, open (shouting) or blow (small round lips, cheeks out). Key it on every frame of a take that uses it."""
    face=next(o for o in p.head[0].children if o.name.startswith('Face'))
    lips=next(o for o in face.children if o.name.startswith('Mouth'))
    want={'neutral':(.025,.009,.006),'open':(.021,.010,.024),'blow':(.012,.016,.013)}[kind]
    lips.scale=V((.025,.009,.006)).lerp(V(want),amount);lips.keyframe_insert(data_path='scale',frame=frame)
    for o in face.children:
        if o.name.startswith('Blush'):
            o.scale=V((.02,.007,.009)).lerp(V((.031,.022,.026)),amount if kind=='blow' else 0);o.keyframe_insert(data_path='scale',frame=frame)
