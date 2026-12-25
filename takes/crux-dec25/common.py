"""Shared setup for the three takes. Each animate.py defines shots and pose(view, t, u)."""
from pathlib import Path
import bpy,sys,math,json
from math import sin,cos,pi
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parent;kind,mode=sys.argv[-2:];proof=mode=='proof';out=ROOT/kind
sys.path.insert(0,str(ROOT.parents[1]/'blender'))
from climbing import Climber,ease,knees,FEET
from frames import render_poses
s=bpy.context.scene;p=s.objects;cam=s.camera
for o in [*p,cam.data]:o.animation_data_clear()
for o in p:
    if o.name in ('Sphere','Cylinder'):o.hide_render=True  # The sloper from the source scene.
s.frame_set(1);s.timeline_markers.clear();fps=s.render.fps=24
s.render.resolution_percentage=100;s.eevee.taa_render_samples=5
meta=json.loads((out/'words.json').read_text());N=math.ceil((meta['duration']+.65)*fps);s.frame_end=N
starts=[w['start'] for w in meta['words']]
rig=p['Climber | rig'];M=p['Wall angle'].matrix_world
UP=150  # Captions sit at 1256 to 1378, so the picture moves up.
cam.data.shift_y=-UP/1920

def panels(cols=5,rows=3):
    """Extend the studio wall sideways and upward for side and high views."""
    all_=[o for o in p if o.name.startswith('Plywood panel')];edge=min(o.location.x for o in all_)
    for o in all_:
        for a in range(cols if o.location.x==edge else 1):
            for b in range(rows if o.location.z>2.8 else 1):
                if a or b:
                    q=o.copy();s.collection.objects.link(q);q.location+=V((-1.2*a,0,1.22*b))
    light=bpy.data.lights.new('Side wall wash','AREA');light.energy,light.shape,light.size,light.color=105,'DISK',4,(.52,.75,1)
    o=bpy.data.objects.new(light.name,light);s.collection.objects.link(o);o.location=(-3,2,1.4);o.rotation_euler=V((0,-1,0)).to_track_quat('-Z','Y').to_euler()
    w=s.world.node_tree;mix=w.nodes.new('ShaderNodeMixRGB');bg=w.nodes['Background'].inputs[0]
    mix.inputs[1].default_value=bg.default_value;mix.inputs[2].default_value=(.025,.048,.09,1)
    w.links.new(w.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0]);w.links.new(mix.outputs[0],bg)

def slate():
    mat=bpy.data.materials.new('Mat | slate');mat.use_nodes=True;mat.diffuse_color=(.07,.1,.17,1);n=mat.node_tree.nodes['Principled BSDF'].inputs
    n['Base Color'].default_value=(.045,.068,.12,1);n['Roughness'].default_value=.9;n['Emission Color'].default_value=(.008,.014,.028,1);n['Emission Strength'].default_value=1
    p['Cube'].data.materials[0]=mat

class Pip(Climber):
    """Glove centers are the contacts, and each glove continues its forearm."""
    def __init__(self,objects):
        super().__init__(objects)
        for k in 'LR':
            g=p['Glove.'+k];mid=g.matrix_world@(sum(map(V,g.bound_box),V())/8);wrist=rig.matrix_world@self.bones['hand_'+k].head
            p['Wrist.'+k].location=p['Grip.'+k].matrix_world.to_quaternion().inverted()@(wrist-mid)
    def pose(self,*a,**kw):
        super().pose(*a,**kw)
        turn=self.root.matrix_world.to_quaternion().inverted()
        for _ in range(16):
            for k in 'LR':
                grip=p['Grip.'+k];elbow=rig.matrix_world@self.bones['lowerarm_'+k].head
                grip.rotation_quaternion=grip.rotation_quaternion.slerp((-p['Wrist.'+k].location).rotation_difference(turn@(grip.matrix_world.translation-elbow)),.75)
            bpy.context.view_layer.update()
    def bake(self,frame):
        for k in 'LR':p['Grip.'+k].keyframe_insert(data_path='rotation_quaternion',frame=frame)
        return super().bake(frame)

def screen(pt):
    q=world_to_camera_view(s,cam,pt);return [round(1080*q.x),round(1920*(1-q.y))]
def glove(k):
    o=p['Glove.'+k];return screen(o.matrix_world@(sum(map(V,o.bound_box),V())/8))
def joint(n):return screen(rig.matrix_world@rig.pose.bones[n].head)

def shoot(shots,moving,pose,points,move,also=()):
    """shots: (word start, view, aim, distance, yaw, elevation). move(at,dist,yaw,v) animates the one moving view."""
    assert all(min(abs(a[0]-w) for w in starts)<.006 for a in shots),[a[0] for a in shots if min(abs(a[0]-w) for w in starts)>=.006]
    rows=[];samples=[]
    for z,(cut,j,target,d,yaw,el) in enumerate(shots):
        i0=round(cut*fps);i1=round(shots[z+1][0]*fps) if z+1<len(shots) else N
        s.timeline_markers.new(j,frame=i0+1);ids=sorted({i0,(i0+i1)//2,i1-1}|{round(a*fps) for a in also if i0<round(a*fps)<i1});samples.extend(ids)
        for i in ids if proof else range(i0,i1):
            f=i+1;t=max(i/fps,cut);u=(i-i0)/(i1-i0-1);at,dist,a=V(target),d,yaw
            if j==moving:at,dist,a=move(at,dist,a,ease(u))
            s.frame_set(f);axis=V((sin(a)*cos(el),cos(a)*cos(el),sin(el)))
            cam.location=at+dist*axis;cam.rotation_quaternion=(-axis).to_track_quat('-Z','Y')
            for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
            motion=pose(j,t,u,f)
            rows.append(dict(frame=f,view=j,cut=cut,u=u,motion=motion,hips=screen(p['Hips'].matrix_world.translation),hand=glove('L'),right=glove('R'),
                feet=[screen(p[k].matrix_world.translation) for k in FEET],kneepts=[joint('calf_'+k) for k in 'LR'],knees=knees(p),
                points={k:screen(v) for k,v in points.items()}))
            if proof:print(j,f,'knees',[round(k) for k in rows[-1]['knees']])
    assert proof or len(rows)==N
    (out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples));s.frame_set(1)
    bpy.context.preferences.filepaths.save_version=0
    if proof:s.render.resolution_percentage=30;s.eevee.taa_render_samples=2
    bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else kind+'.blend')),compress=True)
    print('Baked',kind,len(rows),flush=True)
    if proof:render_poses()
