"""Shared setup for the three takes, plus climbing, falling and mat poses. Each animate.py defines shots and pose(view, t, u, frame)."""
from pathlib import Path
import bpy,sys,math,json
from math import sin,cos,pi
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parent;kind,mode=sys.argv[-2:];proof=mode=='proof';out=ROOT/kind
sys.path.insert(0,str(ROOT.parents[1]/'blender'))
from climbing import Climber,ease,knees,center,FEET,HANDS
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
    """shots: (word index, view, aim, distance, yaw, elevation). move(at,dist,yaw,v) animates the one moving view."""
    shots=[(starts[a[0]],*a[1:]) for a in shots]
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

panels(5,4);slate()
for o in p:
    if o.type=='LIGHT' and o.name in ('Skylight','Rim','Top strip'):o.location.z+=.7
    if o.name.startswith('Hold '):o.hide_render=True
    if o.name.startswith(('Hold 10','Hold 13','Hold 14','Hold 16')):o.hide_render=False
A,B=HANDS;L,R=FEET;FLOOR=.04
def hold(pt,hand,wide=False):
    """Place an orange hold under this contact point. Call before Pip(p)."""
    pt=V(pt);o=next(o for o in p if o.name.startswith('Hold 07' if wide else 'Hold 02' if hand else 'Hold 03')).copy();s.collection.objects.link(o)
    o.location=pt-V((.011,.126,.094) if wide else (.024,.086,.081) if hand else (.005,.05,.047));o.hide_render=o.hide_viewport=False;return pt
span=lambda a,b,u:a+(b-a)*max(0,min(1,u))

class Body(Pip):
    """Pip with the poses these takes share. at/free map limb names to wall points."""
    def out(self,away):
        """Face the room instead of the wall. Points passed to pose() turn with him. Call every frame."""
        r=self.root;r.rotation_mode='XYZ';r.rotation_euler=(0,0,pi if away else 0);r.location=self.base;bpy.context.view_layer.update();self.basis=r.matrix_world.copy()
    def bake(self,frame):
        self.root.keyframe_insert(data_path='rotation_euler',frame=frame);return super().bake(frame)
    def stance(self,at,free=None,look=.2,sway=1,t=0,low=0):
        every={**at,**(free or {})};foot=(every[L]+every[R])/2;hand=(every[A]+every[B])/2
        h=V((.35*foot.x+.35*hand.x,.40,.5*(foot.z+.86)+.5*(hand.z-.66)-low))+V((.010*sin(2.3*t),.008*sin(3.1*t),.007*sin(2.8*t)))*sway
        h.z=max(min(h.z,min(every[L].z,every[R].z)+.95),max(every[A].z,every[B].z)-1.02)
        self.pose(h,at,free or {},lean=.10+.01*sin(3*t)*sway,twist=.02*sin(2.1*t)*sway,gaze=look+.04*sin(2.4*t)*sway,pitch=(.10,.10),yaw=.62,spread=.62);return h
    def move(self,at,limb,to,u,**k):
        """One limb travels to a new hold; the others stay planted."""
        v=ease((u-.12)/.76);at=dict(at)
        if v>=1:at[limb]=to
        if v<=0 or v>=1:return self.stance(at,**k)
        a=at.pop(limb);return self.stance(at,{limb:a.lerp(to,v)+V((0,.13*sin(pi*v),0))},**k)
    def hang(self,at,h,t,swing=1,free=None,look=.3):
        """Feet off: hips under the hands, legs loose with their own lag."""
        legs={k:h+V(((1-2*i)*(.12+.02*sin(2.1*t+i)),.02+swing*(.13*sin(3.1*t+.5*i)+.05*(i==0)),-.93+swing*.05*abs(sin(3.1*t+.5*i)))) for i,k in enumerate(FEET)}
        self.pose(h,at,{**legs,**(free or {})},lean=.02+.03*sin(3.1*t+.6)*swing,twist=.06*sin(1.9*t)*swing,gaze=look+.04*sin(2.4*t),pitch=(.50,.42),yaw=.25,spread=.30)
    def stand(self,y,t,lift=0,slump=0,look=0):
        """On the mat. lift raises both fists, slump lets the arms and head drop."""
        b=sin(2.2*t);h=V((.03*b,y+.01*sin(1.3*t),.95-.05*slump+.006*sin(2.9*t)));free={}
        for i,k in enumerate(HANDS):
            g=1-2*i;down=h+V((g*(.27+.03*slump),-.06-.10*slump+.012*sin(2.2*t+i),-.05-.03*slump));up=h+V((g*(.42+.02*sin(5*t+i)),-.10,.98+.05*sin(6*t+2*i)))
            free[k]=down.lerp(up,lift)+V((g*.12,-.10,0))*sin(pi*lift)
        self.pose(h,{L:V((.17,y,self.sole)),R:V((-.17,y+.03,self.sole))},free,lean=.02+.20*slump,twist=.04*b,gaze=look-.38*slump+.03*sin(2.4*t),pitch=(0,0),yaw=.35,spread=.35)
    def sit(self,y,t,look=.1):
        """Sitting on the mat, knees up, forearms resting on them."""
        b=sin(1.9*t);h=V((.01*b,y,.21+.004*sin(2.6*t)));free={k:h+V(((1-2*i)*.20,-.50+.008*sin(2.6*t+i),.42+.008*sin(2.6*t))) for i,k in enumerate(HANDS)}
        feet={L:V((.20,y-.66,self.sole)),R:V((-.20,y-.63,self.sole))}
        self.pose(h,feet,free,lean=.12+.015*b,twist=.03*sin(1.3*t),gaze=look+.03*sin(2.1*t),pitch=(0,0),yaw=.30,spread=.3)
        for i,k in enumerate('LR'):p['Knee guide.'+k].location=(h+feet[FEET[i]])/2+V(((1-2*i)*.12,-.1,.9))
        bpy.context.view_layer.update()
    sole=.088
    def settle(self):
        """Measure the shoe so planted soles rest on the mat."""
        self.stand(1.2,0);shoe=p['Climbing shoe'].evaluated_get(bpy.context.evaluated_depsgraph_get());low=min((shoe.matrix_world@v.co).z for v in shoe.to_mesh().vertices)
        top=max((p['Cube'].matrix_world@V(v)).z for v in p['Cube'].bound_box);self.sole-=low-top+.006;print('sole',round(self.sole,4))
    def land(self,q,y=1.05,deep=1):
        b=1-math.exp(-q/.085)*(1+q/.085);wob=.02*sin(9*q)*math.exp(-2.4*q)*(q>.2);h=V((0,y+.02+.17*b,.93-(.34+.14*deep)*b+wob));free={}
        for i,k in enumerate(HANDS):
            g=1-2*i;free[k]=(h+V((g*.42,-.18+.05*i,.52-.20*b))).lerp(h+V((g*.17,-.74,.24)),ease(q/.5))+Z*.006*sin(3*q)
        self.pose(h,{L:V((.21,y,self.sole)),R:V((-.21,y+.03,self.sole))},free,lean=.12+.62*b*deep+.006*sin(3*q),twist=.02*sin(2.7*q),gaze=.15,pitch=(0,0),yaw=.45,spread=.40)
Z=V((0,0,1))
class Fall:
    """Every hold lets go at t=0: ballistic centre of mass, limbs drifting to a landing shape. t<0 is the held pose."""
    def __init__(self,c,at,push=(0,.95,.25),look=.35):
        self.c,self.at,self.v,self.look=c,at,V(push),look;self.hips=c.stance(at,look=look,sway=0);bpy.context.view_layer.update();self.com=center(p).copy()
        t=.05
        while self.lowest(t)>FLOOR+.05:t+=.004
        self.down=t
    def lowest(self,t):self.pose(t);return min(p[k].matrix_world.translation.z for k in FEET)
    def pose(self,t,flail=1):
        if t<=0:self.c.stance(self.at,look=self.look,t=4*t);return
        w=ease(t/.30);a=ease(t/.16);free={}
        for i,g in enumerate((1,-1)):
            hand=V((g*(.56+.04*sin(9*t+i)),.10+.10*sin(7*t+2*i),.74-.20*i*flail+.07*sin(8*t+i)));foot=V((g*(.19+.05*i),-.10+.16*i*flail,-.80+.13*i*flail))
            for name,rel in ((HANDS[i],hand),(FEET[i],foot)):
                rest=self.at[name]-self.hips;free[name]=self.hips+rest.lerp(rel,a if name in HANDS else w)+V((0,.06*sin(pi*min(1,t/.16)),0))
        self.c.pose(self.hips,{},free,lean=.10-.16*w,twist=.10*w*flail,gaze=self.look*(1-w)-.35*w,pitch=(.10-.25*w,.10-.1*w),yaw=.55,spread=.45);self.c.fly(self.com,self.v,t)
