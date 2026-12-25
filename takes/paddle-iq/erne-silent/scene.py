import bpy, math, sys, json
from math import pi, sin, cos, sqrt
from mathutils import Vector as V, Quaternion as Q, Color, Matrix
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parents[2]/'blender'))
from character import add_pip,check_reach
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
r=s.render;r.engine='BLENDER_EEVEE'
s.eevee.taa_render_samples=8
r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=100;r.fps=30
r.image_settings.color_mode='RGB';r.image_settings.compression=10
s.view_settings.view_transform='Standard'
world=bpy.data.worlds.new('Indoor court');world.color=(.2,.25,.34);s.world=world
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def node(name,data=None,parent=None,pos=(0,0,0)):
    o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.parent=parent;o.location=pos;return o
cam=s.camera=node('Portrait',bpy.data.cameras.new('Portrait'));cam.data.lens=44;cam.data.clip_start=.035;cam.rotation_mode='QUATERNION'
def paint(name,hexval,lit=False):
    m=bpy.data.materials.new(name);m.use_nodes=True
    co=(*Color(tuple(c/255 for c in bytes.fromhex(hexval))).from_srgb_to_scene_linear(),1);m.diffuse_color=co
    n=m.node_tree.nodes;n.clear();surf=n.new('ShaderNodeBsdfDiffuse' if lit else 'ShaderNodeEmission');surf.inputs[0].default_value=co
    m.node_tree.links.new(surf.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0]);return m
ink=paint('Graphite','0A1020');paper=paint('Paper','FFFCEF');volt=paint('Lime','DEFF38');mint=paint('Aqua','6AF9DA');orange=paint('Mango','FF8155');rose=paint('Coral','F45350');blue=paint('Cobalt','3664F9');mesh=paint('Net','142137',True)
wall=paint('Arena','263D58',True);border=paint('Wall trim','16263F',True);line=paint('Chalk','E4FAFF',True);outside=paint('Apron','294763',True);court=paint('Deep end','356DB1',True);zone=paint('Kitchen','259A9E',True);gun=paint('Steel','485B85',True)
def geom(name,verts,faces,m,par=None,pos=(0,0,0),bevel=0):
    data=bpy.data.meshes.new(name);data.from_pydata(verts,[],faces);data.materials.append(m);o=node(name,data,par,pos)
    if bevel:
        mod=o.modifiers.new('Radius','BEVEL');mod.width=bevel;mod.segments=3
    return o
def box(name,pos,dim,m,par=None,b=0):
    a,d,h=[v*.5 for v in dim];return geom(name,[(x,y,z) for z in (-h,h)for x,y in [(-a,-d),(a,-d),(a,d),(-a,d)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,par,pos,b)
def orb(name,pos,rad,m,par=None):
    import bmesh
    data=bpy.data.meshes.new(name);bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=18,radius=1);bm.to_mesh(data);bm.free();data.materials.append(m)
    for f0 in data.polygons:f0.use_smooth=True
    o=node(name,data,par,pos);o.scale=rad if isinstance(rad,tuple) else (rad,)*3;return o
def letters(txt,pos,size,mat,parent=None):
    a=bpy.data.curves.new(txt,'FONT');a.body=txt;a.size=size;a.align_x='CENTER';a.align_y='CENTER';a.materials.append(mat);o=node(txt,a,parent,pos);o.rotation_euler.x=pi/2;return o
for loc,power,c,diam in [((-2,-2,7),925,(.87,.94,1),4),((3,4,6),640,(.68,.83,1),3),((3,-5,5),520,(1,.78,.6),2.6)]:
    l=bpy.data.lights.new('Softbox','AREA');l.energy=power;l.shape='DISK';l.size=diam;l.color=c;o=node('Overhead',l,None,loc);o.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler()
box('Apron',(2,0,-.061),(21,26,.1),outside)
box('Court',(3.048,0,-.028),(6.096,13.412,.05),court)
box('Kitchen',(3.048,0,-.011),(6.096,4.268,.022),zone)
for a in (-1,1):
    box('Kitchen line',(3.048,a*2.109,.001),(6.096,.051,.002),line)
    box('Baseline',(3.048,a*6.68,.001),(6.096,.05,.002),line)
    box('Centerline',(3.048,a*4.42,.001),(.051,4.57,.002),line)
for x in (.025,6.071):box('Sideline',(x,0,.002),( .051,13.41,.003),line)
for i,(xx,yy,rz) in enumerate([(2,10,0),(-6,0,pi/2),(2,-10,pi),(10,0,-pi/2)]):
    a=node('Bleachers',pos=(xx,yy,0));a.rotation_euler.z=rz
    box('Wall',(0,.18,4),(22,.25,10),border,a)
    for j in range(-5,6):
        box('Panel',(j*2,0,2.9),(1.981,.1,5.8),wall,a,.027)
        box('Uplight',(j*2,-.07,3.4),(1.6,.04,.036),paper,a)
        box('Kickboard',(j*2,-.06,.42),(1.97,.12,.84),border,a,.035)
        for k in range(2):box('Speed stripe',(j*2-.85+.14*k,-.061,2.1),(.088,.01,.34),gun,a).rotation_euler.y=.45
    box('Trim',(0,-.13,.86),(21,.06,.025),mint,a)
    for x in (-4,1,6):letters('P A D D L E    I Q',(x,-.065,1.47),.16,line,a)
for x in (-.305,6.401):
    box('Post',(x,0,.474),(.074,.074,.948),mesh,None,.011);box('Top cap',(x,0,.94),(.078,.078,.024),gun,None,.008)
    box('Anchor',(x,0,.028),(.174,.18,.056),mesh,None,.018)
def netheight(x):return .864+.05*((x-3.048)/3.35)**2
v=[];faces=[]
def quad(a,b,c,d):
    k=len(v);faces.append((k,k+1,k+2,k+3));v.extend((a,b,c,d))
for i in range(153):
    x=-.27+i*6.636/152;h=netheight(x);quad((x,0,.03),(x+.003,0,.03),(x+.003,0,h),(x,0,h))
for i in range(20):
    for k in range(12):
        x=-.27+6.636*k/12;xx=x+6.636/12;z=.03+i*.041;quad((x,0,z),(xx,0,z),(xx,0,z+.003),(x,0,z+.003))
geom('Woven net',v,faces,mesh)
for k in range(24):
    x=-.27+(k+.5)*6.636/24
    box('Tape',(x,0,netheight(x)-.023),(.278,.022,.047),line).rotation_euler.y=-.1*(x-3.048)/3.35**2
box('Binding',(3.048,0,.036),(6.64,.009,.022),mesh)
ball=node('Pickleball');orb('Shell',(0,0,0),.061,volt,ball)
for k in range(32):
    z=1-(2*k+1)/32;u=V((sqrt(1-z*z)*cos(k*2.4),sqrt(1-z*z)*sin(k*2.4),z));hole=orb('Port',u*.060,(.010,.010,.0018),ink,ball);hole.rotation_euler=u.to_track_quat('Z','Y').to_euler()
hero=add_pip(s,'pickleball',shirt='#427BFF');rival=add_pip(s,'pickleball',shirt='#FF764D')
def paddle(p,base,accent):
    handle=node('Paddle',None,p['Grip.L']);box('Grip',(0,0,.015),(.04,.036,.204),ink,handle,.012)
    for z in [-.075,-.065,.082,.092]:box('Tape',(0,0,z),(.041,.037,.005),accent,handle,.002)
    for layer,m in enumerate((ink,base)):
        w=.124-.009*layer;h=.318-.008*layer;d=.013+.001*layer
        ring=[(-w,.167),(-.033,.094),(.033,.094),(w,.167),(w,h),(.095,h+.038),(-.095,h+.038),(-w,h)]
        geom('Blade',[(x,y,z)for y in (-d,d)for x,z in ring],[tuple(range(8)),tuple(reversed(range(8,16)))]+[(i,i+8,(i+1)%8+8,(i+1)%8)for i in range(8)],m,handle,bevel=.009)
    for j in range(2):box('Slash',(0,0,.207+j*.042),(.236,.029,.018),accent,handle).rotation_euler.y=-.32
    return handle
bat=paddle(hero,blue,volt);other=paddle(rival,rose,paper)
def expression(p,angry):
    sw=p['Head | swivel'];stand=sw.matrix_world.copy();sw.constraints['Copy Rotation'].mute=True;sw.rotation_mode='QUATERNION'
    s.view_layers[0].update();sw.matrix_world=stand;s.view_layers[0].update()
    neutral=sw.rotation_quaternion.copy()
    for o in sw.children:
        if o.name.startswith(('Look up','Catchlight','Brow','Cheek','Smile','Dimple')):o.hide_render=True
    mount=node('Face',None,sw);mount.rotation_mode='QUATERNION';mount.rotation_quaternion=sw.matrix_world.to_quaternion().inverted()
    if not angry:
        old=bpy.data.materials['Ink | tangerine']
        for ob in sw.children:
            if not ob.data or not hasattr(ob.data,'materials'):continue
            for k,m in enumerate(ob.data.materials):
                if m==old:ob.data.materials[k]=volt
    eyes=[];brows=[]
    for side in (-1,1):
        eye=node('Eye',None,mount,(side*.058,-.174,-.018));eyes.append(eye)
        orb('Pupil',(0,0,0),(.019,.011,.028),ink,eye);orb('Glint',(-.005,-.010,.01),.006,paper,eye)
        brow=orb('Brow',(side*.061,-.175,.018),(.034,.005,.007),ink,mount);brow.rotation_euler.z=side*.33;brows.append(brow)
        orb('Blush',(side*.092,-.149,-.052),(.02,.007,.009),orange,mount).rotation_euler.z=side*.51
    mouth=orb('Mouth',(0,-.172,-.06),(.025,.009,.006),ink,mount)
    return sw,neutral,eyes,brows,mouth
facesA=expression(hero,False);facesB=expression(rival,True)
book=node('Rulebook',None,rival['Move climber']);book.rotation_euler.x=-.37
for sign in (-1,1):
    half=node('Cover',None,book);half.rotation_euler.z=sign*.34
    box('Binding',(sign*.162,0,0),(.331,.052,.421),ink,half,.009)
    box('Pages',(sign*.16,.025,0),(.31,.041,.403),paper,half,.006)
    box('Cover',(sign*.16,-.027,0),(.304,.008,.39),blue,half)
    for z in (-.16,.16):box('Trim',(sign*.16,-.033,z),(.27,.004,.008),volt,half)
    for j in range(9):box('Text block',(sign*.16,.048,.036-.018*j),(.218,.004,.006),gun,half)
    for text,size,z in [('KITCHEN',.044,.135),('RULE 11',.029,.081),(str(30 if sign>0 else 31),.069,-.156)]:
        o=letters(text,(sign*.16,.053,z),size,ink,half);o.rotation_euler.z=pi
    if sign>0:
        letters('PICKLEBALL',(.16,-.036,.09),.04,paper,half);letters('RULES',(.16,-.036,.018),.077,volt,half)
        for x in (.14,.177):box('Mark',(x,-.036,-.088),(.021,.004,.058),paper,half).rotation_euler.y=.45
    else:
        for j in range(8):box('Index',(-.16,-.033,.095-.022*j),(.21,.004,.007),paper,half)
sheet=node('Page',None,book);box('Leaf',(.15,0,0),(.30,.005,.39),paper,sheet)
for j in range(11):box('Print',(.15,0,.13-.023*j),(.218,.006,.005),gun,sheet)
exec((out/'take.py').read_text())
