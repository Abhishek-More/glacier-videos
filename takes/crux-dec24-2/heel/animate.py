from pathlib import Path
import bpy,sys,math,json
from math import sin,cos,pi,sqrt,exp,degrees
from mathutils import Matrix,Quaternion as Q,Vector as V
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
kind,mode=sys.argv[-2:];proof=mode=='proof'
sys.path.insert(0,str(out.parents[2]/'blender'))
from climbing import Climber,FEET,HANDS,ease,knees,X,Y,Z
from frames import render_poses
s=bpy.context.scene;p=s.objects;cam=s.camera
for o in [*p,cam.data]:o.animation_data_clear()
s.frame_set(1);s.timeline_markers.clear();fps=s.render.fps=24
meta=json.loads((out/'words.json').read_text());N=math.ceil((meta['duration']+.65)*fps);s.frame_end=N
wall=p['Wall angle'];wall.rotation_euler.x=-.2  # 11 degrees past vertical
for o in p:
    if o.name in ('Sphere','Cylinder') or o.name.startswith('Hold '):o.hide_render=True
    if o.name.startswith(('Hold 12','Hold 16','Hold 17','Hold 18')):o.hide_render=False
p['Cube'].hide_render=True  # The floor is far below; the wall fills the frame.
for o in list(p):
    if o.name.startswith('Plywood panel'):
        o=o.copy();s.collection.objects.link(o);o.location.x-=6  # Wider wall for the side view.
mat=bpy.data.materials.new('Backdrop');mat.use_nodes=True;n=mat.node_tree.nodes;n.clear()
e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(.006,.013,.028,1);mat.node_tree.links.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0])
bpy.ops.mesh.primitive_plane_add(size=40,location=(-11,0,0),rotation=(0,pi/2,0));bpy.context.object.data.materials.append(mat)
bpy.context.view_layer.update();c=Climber(p);M=wall.matrix_world.copy();rig=p['Climber | rig']
L,R=FEET;A,B=HANDS
def local(v):return c.basis.inverted()@v
def joint(name):return local(rig.matrix_world@c.bones[name].head)

def hold(pt,src,scale=(1,1,1)):
    o=next(o for o in p if o.name.startswith('Hold '+src)).copy();s.collection.objects.link(o)
    o.location=pt;o.scale=V(o.scale)*V(scale);o.hide_render=o.hide_viewport=False
    bpy.context.view_layer.update()
    group=o.instance_collection;pre=M.inverted()@o.matrix_world@Matrix.Translation(-group.instance_offset)
    mesh=next(m for m in group.all_objects if m.name.startswith('Resin'));mat=pre@mesh.matrix_world
    return BVHTree.FromPolygons([mat@v.co for v in mesh.data.vertices],[f.vertices for f in mesh.data.polygons])
def top(tree,x,y):return tree.ray_cast(V((x,y,5)),-Z)[0]

# Contacts in wall space: glove centers just above each hold, heel on the upper outer edge.
glove_r=.052
solids=[]
def jug(x,z,y=.222):
    tree=hold((x,0,z),'02');solids.append(tree);q=top(tree,x,y);return q+Z*glove_r*.8+Y*.012
hook_hold=hold((.615,0,1.43),'02',(1.42,1.06,1.25))
hook=top(hook_hold,.70,.135)+Z*.007
solids.append(hook_hold)
hands={A:jug(.30,1.79),B:jug(-.45,1.86)};goal=jug(-.33,2.24)
foot=V((-.235,.052,.435));hold((foot.x,0,foot.z-.042),'03')

# Hand contacts sit at the glove center, in line with the forearm.
for side in 'LR':
    g=p['Glove.'+side];center=g.matrix_world@(sum(map(V,g.bound_box),V())/8)
    wrist=rig.matrix_world@c.bones['hand_'+side].head
    p['Wrist.'+side].location=p['Grip.'+side].matrix_world.to_quaternion().inverted()@(wrist-center)

# Move the left pivot from the toe rubber to the back of the heel, measured on the shoe mesh.
c.pose(V((0,.42,1.05)),{},{A:hands[A],B:hands[B],L:V((.2,.06,.4)),R:foot},yaw=0)
dg=bpy.context.evaluated_depsgraph_get()
ankle=rig.matrix_world@c.bones['foot_L'].head;up=c.basis.to_quaternion().inverted()
shoe=p['Climbing shoe'].evaluated_get(dg);verts=[up@(shoe.matrix_world@v.co-ankle) for v in shoe.to_mesh().vertices]
heel=min(verts,key=lambda v:(v-V((.012,.075,-.03))).length)  # Rearmost rubber, where the cup bears on the hold.
print('Heel point from ankle',tuple(round(v,4) for v in heel))
p['Toe edge.L'].location=c.flat[0].inverted()@-heel
rest_foot=c.bones['foot_L'].bone.matrix_local.to_quaternion()
def heel_now():
    b=rig.matrix_world@c.bones['foot_L'].matrix
    return local(b.translation+c.basis.to_quaternion()@(local_rot(b)@heel))
def local_rot(b):return c.basis.to_quaternion().inverted()@b.to_quaternion()@rest_foot.inverted()

def two_bone(root,end,a,b,pole):
    delta=end-root;d=delta.length;axis=delta/d
    assert abs(a-b)<d<a+b,('reach',tuple(root),tuple(end),round(d,3),round(a+b,3),t)
    along=(d*d+a*a-b*b)/(2*d);bend=(pole-axis*pole.dot(axis)).normalized()
    return root+axis*along+bend*sqrt(a*a-along*along),bend

def set_leg(at,pole,flex):
    """Hinge the knee toward pole, keep the shoe square on the shin and the heel point at `at`."""
    root=joint('thigh_L');a=c.bones['thigh_L'].length;b=(c.bones['calf_L'].bone.head_local-c.bones['foot_L'].bone.head_local).length
    rot=Q()
    for _ in range(24):
        ank=at-rot@heel;knee,bend=two_bone(root,ank,a,b,pole)
        shin=(ank-knee).normalized();front=(bend-shin*bend.dot(shin)).normalized()
        toe=front*cos(flex)+shin*sin(flex);sole=shin*cos(flex)-front*sin(flex)
        new=Matrix((toe.cross(sole),-toe,-sole)).transposed().to_quaternion();rot=rot.slerp(new,.7)
    p['Knee guide.L'].location=knee+bend*.3
    p[L].location=at;p[L].rotation_quaternion=new@c.flat[0]
    return knee

def set_arm(side,pole):
    grip=p['Grip.'+side];hand=-p['Wrist.'+side].location
    upper=c.bones['upperarm_'+side];fore=c.bones['lowerarm_'+side];root=joint('upperarm_'+side)
    elbow,_=two_bone(root,grip.location,upper.length,fore.length+hand.length,pole)
    p['Elbow guide.'+side].location=elbow
    grip.rotation_quaternion=hand.rotation_difference(grip.location-elbow)

def clearance():
    # Smallest gap between a hold and the bare forearms and shin, up to the edge of glove and shoe.
    gap=9
    for n,m,trim in (('lowerarm_L','hand_L',.0),('lowerarm_R','hand_R',.0),('calf_L','foot_L',.02)):
        a,b=joint(n),joint(m);b=b-(b-a).normalized()*trim
        for i in range(13):
            q=a.lerp(b,i/12)
            for tree in solids:
                h,nrm,_,d=tree.find_nearest(q);gap=min(gap,d if (q-h).dot(nrm)>0 else -d)
    return gap

def ramp(a,b):return ease((t-a)/(b-a))
def mix(a,b,u):return V(a).lerp(V(b),u)
hang=V((.215,.30,.32));low_pole=V((.75,-.62,.2));high_pole=V((0,.5,.86))

def swing(since,start,rate=0.,length=.85,loss=2.4):
    # A straight leg falling about the hip: rod pendulum, integrated from the pop.
    a,w=start,rate;dt=1/480
    for _ in range(round(since/dt)):
        w-=(1.5*9.81/length*sin(a)+loss*w)*dt;a+=w*dt
    return a

def action():
    attempt=j in ("before","throw","grab","pop")
    locked={R:foot,A:hands[A]};free={}
    engaged=1.;inward=1.;relax=1.;reach=0.;on=1.;flex=.12;fall=None;approach=V()
    if j in ("heel","wall"):relax=.6
    elif attempt:
        engaged=inward=relax=0;on=ramp(4.32,5.80);reach=.68*ramp(6.32,7.86)
        fall=t-7.93 if t>=7.93 else None
        flex=.34+.4*ramp(7.45,7.95)
    elif j in ("rest","floppy","tug"):engaged=ramp(12.42,13.2);inward=relax=.35*engaged;flex=.55-.43*engaged
    elif j in ("find","catch","set","toes"):
        engaged=.2+.1*ramp(16.3,17.1);inward=relax=0;w=1-ramp(13.55,15.45)
        approach=V((-.04,.12,.13))*w;flex=.5-.3*ramp(16.3,17.6)
    else:
        engaged=.85*ramp(19.05,20.75) if j=='drag' else .5+.5*ramp(20.95,21.95) if j=='curl' else .7+.3*ramp(22.45,23.4);inward=.15*engaged+.85*ramp(23.95,25.15)
        relax=ramp(25.15,26.65);reach=ramp(28.1,29.2);flex=.2-.1*engaged
    rise=ramp(27.4,28.9) if t>18.92 else 0
    hips=mix((.0,.56,1.10),(.075,.51,1.14),engaged)+V((.02,-.17,.0))*inward+V((-.04,.03,-.05))*relax+V((-.01,-.07,.2))*rise
    lean=.27*(1-relax)-.20*relax-.12*inward+.26*rise;twist=.10*engaged-.04*rise;roll=-.05-.08*engaged*(1-relax)-.2*relax+.12*rise;look=-.1-.25*reach
    if attempt:
        hips+=V((.02,-.02,.12))*reach/.68;look=-.25*(1-ramp(6,6.5))-.3*reach
    drop=0
    if fall is not None:
        drop=1-swing(fall,2.2)/2.2
        hips+=V((-.035,.10,-.13))*drop;twist+=.42*drop;roll-=.10*drop;reach=.68*(1-ease((fall+.05)/.45));look+=.25*drop
    breath=sin(3.42*t);loose=1-engaged;hips+=V(((.007+.012*loose)*sin(2.7*t),.009*breath,.006*cos(3*t)))
    # Right hand: planted, travelling, or on the next hold.
    if reach<=0:locked[B]=hands[B]
    elif reach>=1:locked[B]=goal
    else:free[B]=hands[B].lerp(goal,reach)+V((-.03,.11,-.02-.12*drop))*sin(pi*reach)
    hooked=on>=1 and fall is None and approach.length==0
    if hooked:locked[L]=hook
    else:free[L]=hook
    c.pose(hips,locked,free,lean=lean+.012*breath,twist=twist+.014*cos(2.8*t),gaze=look+.03*sin(2.9*t),pitch=(0,.16),yaw=.5,spread=.5)
    p['Hips'].rotation_quaternion=Q(Z,twist+.014*cos(2.8*t))@Q(Y,roll+.01*sin(2.1*t))@Q(X,lean+.012*breath)
    bpy.context.view_layer.update()
    at=hook+approach;pole=high_pole+V((.05,0,-.16))*(1-engaged)
    if on<1:
        over=hook+V((.05,.40,.38))  # Up and around the front of the hold, then down onto it.
        low=hang+V((.02*sin(3.1*t),.02*cos(2.7*t),0));at=low*(1-on)**2+over*2*on*(1-on)+hook*on*on
        k=1-on;pole=low_pole*k*k+V((1.1,.1,.25))*2*k*on+pole*on*on
    if fall is not None:
        root=joint('thigh_L');arm=hook-root;side=V((arm.x,arm.y,0)).normalized();theta=math.atan2(V((arm.x,arm.y)).length,-arm.z)
        ang=theta*(1-drop);rad=arm.length+(.80-arm.length)*ease(fall/.4)
        at=root+rad*(side*sin(ang)-Z*cos(ang))+Y*(.26*ease(fall/.13)-.14*drop)+Z*.05*sin(pi*min(1,fall/.3))
        k=min(1,max(0,drop));pole=pole*(1-k)**2+V((1.1,.1,.25))*2*k*(1-k)+low_pole*k*k;flex=.74-.1*k
    flex+=(.03+.05*loose*(on>=1))*sin(2.3*t+.4)
    knee=set_leg(at,pole,flex)
    set_arm('L',V((.6,.7,-.05)));set_arm('R',V((-.7,.75,-.3)))
    bpy.context.view_layer.update()
    return hooked

shots=[(0,'heel',(.55,.17,1.62),1.9,.66,.08),(1.67,'wall',(.08,.25,1.2),3.7,.42,.08),(3.69,'before',(.12,.28,1.12),3.75,.3,.1),
 (4.94,'throw',(.50,.25,1.33),2.5,.6,.1),(6.26,'grab',(.08,.25,1.75),2.95,-.2,.1),(7.37,'pop',(.17,.3,1.12),3.65,.5,.06),
 (9.18,'rest',(.68,.18,1.6),1.25,.78,.1),(10.85,'floppy',(.18,.3,1.3),3.1,.8,.05),(12.24,'tug',(.52,.2,1.56),1.75,.5,-.28),
 (13.5,'find',(.62,.15,1.58),1.4,.5,.35),(14.61,'catch',(.70,.15,1.6),1.1,.85,.03),(16.21,'set',(.62,.15,1.58),1.3,.55,-.25),
 (17.25,'toes',(.40,.22,1.5),2.2,.62,.08),(18.92,'drag',(.36,.3,1.38),2.8,.4,.06),(20.87,'curl',(.51,.27,1.5),1.75,.75,.1),
 (22.26,'hamstring',(.53,.35,1.33),1.8,.3,-.15),(23.86,'hips',(.15,.3,1.28),3.1,1.3,.05),(25.22,'arms',(.14,.28,1.55),3.45,.25,.08),
 (26.99,'keep',(.56,.17,1.58),1.5,.6,-.12),(28.17,'reach',(.05,.25,1.62),3.7,-.12,.06),(29.84,'end',(.05,.25,1.5),3.75,.08,.1)]
moving='drag'

def screen(pt):
    q=world_to_camera_view(s,cam,pt);return [round(1080*q.x),round(1920*(1-q.y))]
def glove(k):
    o=p['Glove.'+k];return screen(o.matrix_world@(sum(map(V,o.bound_box),V())/8))
rows=[];samples=[];worst=0
for z,(cut,j,target,d,yaw,el) in enumerate(shots):
    i0=round(cut*fps);i1=round(shots[z+1][0]*fps) if z+1<len(shots) else N
    s.timeline_markers.new(j,frame=i0+1);ids=sorted({i0,(i0+i1)//2,i1-1});samples.extend(ids)
    for i in ids if proof else range(i0,i1):
        f=i+1;t=i/fps;u=(i-i0)/(i1-i0-1);a=yaw;dist=d;at=V(target);v=ease(u)
        if j==moving:a+=.4*v;dist-=.35*v
        s.frame_set(f);axis=V((sin(a)*cos(el),cos(a)*cos(el),sin(el)))
        cam.location=M@at+dist*axis;cam.rotation_quaternion=(-axis).to_track_quat('-Z','Y')
        for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
        hooked=action();motion=c.bake(f);assert clearance()>.02,('limb through a hold',f)
        if hooked:
            slip=(heel_now()-hook).length;worst=max(worst,slip);assert slip<.005,('heel left the hold',f,slip)
        for side in 'LR':
            grip=p['Grip.'+side];g=p['Glove.'+side];center=g.matrix_world@(sum(map(V,g.bound_box),V())/8)
            wrist=rig.matrix_world@c.bones['lowerarm_'+side].tail
            assert (center-grip.matrix_world.translation).length<.002,(f,side)
            assert (center-wrist).normalized().dot((wrist-rig.matrix_world@c.bones['lowerarm_'+side].head).normalized())>.99,(f,side)
            grip.keyframe_insert(data_path='rotation_quaternion',frame=f)
        rows.append(dict(frame=f,view=j,cut=cut,u=u,motion=motion,hooked=hooked,hips=screen(p['Hips'].matrix_world.translation),
            hand=glove('L'),right=glove('R'),heel=screen(c.basis@heel_now()),hook=screen(M@hook),goal=screen(M@goal),
            toe=screen(c.basis@(joint('foot_L')+local_rot(rig.matrix_world@c.bones['foot_L'].matrix)@V((0,-.235,-.07)))),
            hip=screen(rig.matrix_world@c.bones['thigh_L'].head),knee=screen(rig.matrix_world@c.bones['calf_L'].head),knees=knees(p)))
        if proof:print(j,f,'knees',[round(k) for k in knees(p)],'elbows',[round(180-degrees(c.bones['upperarm_'+k].vector.angle(c.bones['lowerarm_'+k].vector))) for k in 'LR'],'hooked',hooked)
assert proof or len(rows)==N
print('Heel contact drift, worst mm',round(worst*1000,3))
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples));s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
if proof:s.render.resolution_percentage=30;s.eevee.taa_render_samples=2
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else kind+'.blend')),compress=True)
print('Baked',kind,len(rows),flush=True);render_poses()
