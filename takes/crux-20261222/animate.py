from pathlib import Path
import bpy,sys,math,json
from math import sin,cos,pi
from mathutils import Vector as V,Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
batch=Path(__file__).resolve().parent;kind,mode=sys.argv[-2:];out=batch.parent/(batch/(kind+'.id')).read_text().strip()
sys.path.insert(0,str(batch.parents[1]/'blender'));from character import check_reach
s=bpy.context.scene;s.name=kind;cam=s.camera;p=s.objects;b=p['Climber | rig'].pose.bones
for o in list(p)+[cam.data]:o.animation_data_clear()
s.timeline_markers.clear();s.render.fps=30;s.render.resolution_percentage=100;s.eevee.taa_render_samples=5
plane=p['Wall angle'];root=p['Move climber'];bat=kind=='bat';dyno=kind=='dyno';sloper=kind=='sloper'
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));plane.rotation_euler.x=-.49 if bat else 0
s.view_layers[0].update();rot=plane.matrix_world.copy();holds={int(o.name[5:7]):o for o in p if o.name.startswith('Hold ')}
for k in [5,6,8,9,19,20,21]:holds[k].hide_render=True
for k in [1,2,3,4,7]:holds[k].hide_render=bat
for o in plane.children:
    if o.name.startswith('Volume 03'):o.location.x=1.55
    if o.name.startswith('Volume 02'):o.location.x=1.46
    if o.name.startswith('Volume 01'):o.location.x=-1.47
flat={k:b['foot_'+k].bone.matrix_local.to_quaternion()@p['Toe edge.'+k].matrix_basis.to_quaternion().inverted() for k in 'LR'}
neck=Q((.9442,-.1217,-.1088,.2861)).normalized()
F=V((-.35,.054,.34));G=V((.35,.045,.34));L=V((.293,.093,1.72));R=V((-.30,.086,1.81));target=V((0,.126,2.63))
if sloper:R=V((-.478,.086,1.664));target=V((.269,.112,1.987))
if dyno:target.z+=.054
if sloper:holds[2].scale.y=1.86
for i,loc,offset in [(1,L,(.011,.093,.049)),(2,R,(.024,.086,.081)),(4,F,(.002,.054,.047)),(3,G,(.008,.045,.048)),(7,target,(.011,.126,.094))]:holds[i].location=loc-V(offset)
holds[7].scale=(2.65,1.62,1.54)
orange=bpy.data.materials['Tangerine sandstone']
def body(ob,mat,parent,loc):
    ob.parent=parent;ob.location=loc;ob.data.materials.append(mat);return ob
if sloper:
    holds[1].hide_render=holds[7].hide_render=True
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32);dome=body(bpy.context.object,orange,plane,(.146,0,1.803));dome.scale=(.403,.238,.185);bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.017,depth=.009);bolt=body(bpy.context.object,bpy.data.materials['Ink | carbon'],plane,(0,.26,1.739));bolt.rotation_euler.x=pi/2
if bat:
    # Vertical body under a steep wall. Build the lip in the same world frame as the two inverted shoe uppers.
    hook=rot@V((0,.28,2.58));root.location=rot.inverted()@hook;root.rotation_quaternion=Q(X,.49)@Q(Y,pi)
    bpy.ops.mesh.primitive_cube_add();jug=bpy.context.object;jug.dimensions=(.765,.58,.205);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);body(jug,orange,None,hook+V((0,-.175,-.229)));bev=jug.modifiers.new('Rounded lip','BEVEL');bev.width=.062;bev.segments=8;jug.modifiers.new('Sandstone','WEIGHTED_NORMAL')
    for side in [-1,1]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.014,depth=.01);bolt=body(bpy.context.object,bpy.data.materials['Ink | carbon'],None,hook+V((.296*side,.116,-.229)));bolt.rotation_euler.x=pi/2
    p['Top strip'].location.y+=1.4;p['Skylight'].location.y+=1.25
s.view_layers[0].update();basis=root.matrix_world.copy()
meta=json.loads((out/'words.json').read_text());script=json.loads((out/'script.json').read_text());N=math.ceil((meta['duration']+.65)*30);s.frame_start=1;s.frame_end=N;s.frame_step=1
n=0
for beat in script['beats']:
    t=meta['words'][n]['start'];s.timeline_markers.new(beat['shotHint'][:60],frame=1+round(t*30));n+=len(beat['narration'].split())
# Camera positions are relative to the center of each action. The wall faces +Y.
if dyno:
    cuts=[(0,'gap'),(2.18,'away'),(5.07,'launch'),(6.76,'hard'),(10.06,'freeze'),(11.96,'drift'),(13.36,'base'),(16.52,'bend'),(17.55,'push'),(18.85,'guide'),(20.08,'hips'),(22.43,'rise'),(24.02,'jug'),(25.73,'elbows'),(27.22,'replay'),(29.12,'swing'),(31.76,'held')]
    views={'gap':(0,.65,2.23,3.14,1.17,.06),'away':(0,.79,1.72,4.62,1.21,.09),'launch':(0,.4,1.39,5.09,.46,.09),'hard':(0,.85,1.74,5.1,1.25,.1),'freeze':(0,.65,2.29,3.18,1.28,.12),'drift':(0,.72,1.53,4.65,1.16,.05),'base':(0,.3,1.35,5.11,.14,.04),'bend':(0,.28,.78,2.94,.31,.12),'push':(0,.15,.58,2.52,.16,.19),'guide':(0,.24,1.61,2.68,.22,.08),'hips':(0,.42,1.2,3.72,1.05,.14),'rise':(0,.24,1.84,4.19,.34,.06),'jug':(0,.22,2.46,2.34,-.35,.04),'elbows':(0,.26,2.25,2.84,.18,.1),'replay':(0,.29,1.46,5.04,-.16,.05),'swing':(0,.48,1.65,4.25,.76,.16),'held':(0,.21,1.63,4.36,-.12,.04)}
    # motion phase: 0 poised, 1 dip, 2 release, 3 contact, 4 bent elbows, 5 settle
    keys=[(0,2.94),(1.84,3),(2.18,3),(4.8,3.72),(5.06,3.77),(5.07,0),(5.54,1),(6.17,2),(6.78,2.75),(7.63,3),(9.94,3.94),(10.05,3.95),(10.06,3),(11.94,3),(11.96,1.3),(13.32,3),(13.36,0),(16.42,0),(17.54,1),(18.84,1.64),(20.03,1.8),(22.35,2),(24.04,2.91),(24.63,3),(25.73,3),(26.84,4),(27.2,4),(27.22,0),(27.67,1),(28.01,2),(28.37,3),(28.62,4),(29.14,5),(30.45,5.9),(32,6.6),(35,7)]
elif bat:
    cuts=[(0,'inverted'),(1.75,'free'),(2.9,'twin'),(5.4,'bat'),(7.27,'shoes'),(8.95,'lip'),(10.45,'front'),(12.4,'edge'),(13.76,'flex'),(15.78,'legs'),(17.28,'tight'),(19.58,'hooks'),(20.8,'head'),(22.4,'coach'),(24.47,'steady'),(25.86,'wave'),(28.8,'bag'),(30.57,'end')]
    views={'inverted':(0,.161,.98,4.24,.19,.04),'free':(0,.2,1.62,3.06,-.28,.07),'twin':(0,.092,.19,1.95,.25,.24),'bat':(0,.155,1,4.41,-.52,.05),'shoes':(0,.09,.24,2.28,-.35,.34),'lip':(0,.095,.155,1.84,1.18,.05),'front':(0,.08,.161,2.13,.04,.23),'edge':(-.165,.084,.138,1.15,-1.15,.06),'flex':(0,.12,.19,1.77,.91,.12),'legs':(0,.16,.56,2.94,-.15,.09),'tight':(0,.19,.95,4.25,.37,.08),'hooks':(0,.15,.16,2.17,.07,.07),'head':(0,.18,1.57,2.65,-.39,.14),'coach':(0,.16,.99,4.3,.24,.07),'steady':(0,.21,1.19,3.83,-.59,.02),'wave':(0,.19,1.48,3.11,.21,.08),'bag':(0,.28,1.23,2.51,-.33,.04),'end':(0,.15,.99,4.35,-.18,.04)}
else:
    cuts=[(0,'dust'),(1.55,'slide'),(3.18,'miss'),(4.56,'more'),(6,'cloud'),(8.54,'side'),(9.79,'out'),(11.37,'peel'),(13.19,'dome'),(15.45,'patch'),(16.74,'palm'),(18.54,'feet'),(20.04,'sink'),(22.04,'under'),(23.45,'down'),(25.06,'stick'),(26.84,'pair'),(27.91,'clear'),(29.94,'end')]
    views={'dust':(.105,.19,1.799,1.97,-.56,.16),'slide':(.05,.26,1.64,2.84,-.45,.2),'miss':(0,.3,1,4.2,.41,.19),'more':(.045,.22,1.79,2.16,.53,.25),'cloud':(0,.27,1.544,3.13,-.38,.16),'side':(.02,.37,1.39,3.38,-1.02,.12),'out':(0,.37,1.1,3.89,-1.16,.04),'peel':(.093,.29,1.77,2.26,-.9,.17),'dome':(.02,.14,1.77,2.09,.14,.36),'patch':(.093,.13,1.87,1.68,-.35,.55),'palm':(.14,.15,1.83,1.52,-.84,.25),'feet':(0,.1,.49,2.53,.04,.21),'sink':(.02,.34,1.11,3.95,-.66,.08),'under':(0,.3,1.21,3.52,.34,.1),'down':(0,.31,1.43,3.01,-.91,.19),'stick':(0,.26,1.06,4.04,.09,.05),'pair':(0,.25,1.77,2.45,-.14,.36),'clear':(.05,.27,1.42,3.68,.54,.04),'end':(0,.23,1.04,4.13,-.28,.04)}
    # hips-out, slide distance, raised hand, match
    setp=(0,0,0,0);bad=(1,1,0,0);high=(0,0,1,0);wait=(.83,0,0,0);match=(0,0,0,1)
    keys=[(0,(.8,.28,0,0)),(.66,(.94,.56,0,0)),(2.9,(1,.72,0,0)),(3.98,bad),(4.45,bad),(4.56,high),(5.27,setp),(5.64,wait),(6.85,(1,.59,0,0)),(7.94,bad),(8.53,bad),(8.54,setp),(9.64,setp),(11.12,wait),(12.69,bad),(13.14,bad),(13.19,high),(16.54,high),(17.81,setp),(18.55,setp),(19.96,wait),(21.96,setp),(25.72,setp),(27.64,match),(34,match)]
if dyno:
    views.update(gap=(0,.67,1.84,4.15,1.05,.05),freeze=(0,.71,2.29,3.63,1.08,.1),hard=(0,.925,1.76,5.27,1.11,.07),jug=(0,.18,2.56,2.28,.18,.35),elbows=(0,.23,2.34,2.97,.52,.12),push=(0,.15,.47,2.64,.16,.19),rise=(0,.27,1.72,4.37,.34,.12))
if sloper:
    views.update(dust=(.123,.28,1.73,2.35,.55,.24),slide=(.067,.29,1.6,2.96,.81,.26),cloud=(0,.31,1.53,3.26,.32,.26),side=(.03,.3,1.39,3.42,1.03,.13),out=(0,.37,1.1,3.89,1.19,.04),peel=(.18,.27,1.746,2.36,.98,.17),dome=(.15,.17,1.8,2.19,.69,.38),patch=(.227,.15,1.915,1.78,.52,.57),palm=(.21,.14,1.836,1.97,.91,.29),sink=(.02,.34,1.11,3.95,.69,.08),down=(0,.32,1.431,3.22,.89,.19),pair=(.122,.19,1.79,2.54,.56,.43))
if bat:
    views.update(inverted=(0,.161,1.084,4.24,.19,.04),edge=(.165,.084,.138,1.38,-1.06,.06),bag=(0,.28,1.179,2.81,-.33,.04),wave=(0,.19,1.48,3.62,.21,.08))
def sat(x):return min(1,max(0,x))
def ease(x):return sat(x)**2*(3-2*sat(x))
def sample(t):
    (t0,v),(t1,w)=next((a,b)for a,b in zip(keys,keys[1:])if a[0]<=t<b[0]);r=ease((t-t0)/(t1-t0));return tuple(a+(b-a)*r for a,b in zip(v,w)) if isinstance(v,tuple) else v+(w-v)*r
def key(o,k,v):setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
def project(a):
    v=world_to_camera_view(s,cam,a);return [round(v.x*1080),round((1-v.y)*1920)]
def pt(a):return project(basis@a)
tracks=[];errors={};samples=[];cache={};tilts={}
for i in range(0,N,2):
    t=i/30;f=i+1;cut,j=max(k for k in cuts if k[0]<=t);end=next((x for x,_ in cuts if x>t),N/30);u=(t-cut)/(end-cut)
    if not tracks or tracks[-1]['view']!=j:samples.append(i)
    lh=L.copy();rh=R.copy();lf=G.copy();rf=F.copy();look=.23;pitch=.18;yaw=.89;torsion=-.69;flight=0
    if dyno:
        a=sample(t);fail=t<13.36;dip=ease(a);rise=ease(a-1);flight=sat(a-2);catch=ease(a-3);hang=ease(a-4);arc=sin(pi*flight/2);lift=.54*arc;drop=.48*catch if fail else -.075*catch+.16*hang
        dist=(1.1 if 5.07<=t<10 else .84) if fail else .022
        drift=dist*flight+(.32*catch if fail else .115*catch+.095*math.sin((a-4)*pi)*hang)
        hips=V((.01,.362+.074*dip-.126*rise+drift,.995-.144*dip+.316*rise+lift-drop));look=.35;pitch=.2+.12*dip-.19*rise
        for sign,foot in [(1,lf),(-1,rf)]:
            foot+=V((-sign*.091*arc,drift+.065*arc+.11*sin(arc*pi),lift-drop+.044*arc))
        for sign,grip in [(1,lh),(-1,rh)]:
            final=target+X*sign*.143
            if fail:final+=V((sign*.058,.79*drift,.016-drop-.16*catch))
            grip[:]=grip.lerp(final,arc)+Y*.07*sin(pi*arc)
        if not fail:look+=.14*sin(a*3)*hang
    elif bat:
        sway=.022*sin(2.13*t);look=.14+.27*sin(t*1.56);yaw=.04;pitch=-.045;torsion=-.19
        lf=V((.165,0,0));rf=V((-.165,0,0));hips=V((sway,.20+.013*sin(t*2.1),.944))
        wave=ease((t-25.85)/.55)*(1-ease((t-28.01)/.6));spread=.46+.045*cos(t*2.9)
        lh=V((spread+sway,.24+.05*sin(2.25*t),1.926+.048*sin(t*2.9)-.45*wave));rh=V((-spread+sway,.19,1.93+.06*cos(t*2.71)-.41*wave));lh.x+=.13*wave;rh.x-=.14*wave
    else:
        outwards,slip,up,match=sample(t);hips=V((.06-.071*outwards,.314+.215*outwards,.971+.102*outwards-.136*slip));look=.36-.42*slip;pitch=.18-.12*outwards
        phase=sat(slip*1.26)*1.37;lh=target+V((0,.154*sin(phase)+.23*max(0,slip-.72)*3.57+.13*up,-.235*(1-cos(phase))-.292*max(0,slip-.72)*3.57+.092*up));rh=R.lerp(V((-.014,.115,1.977)),match)+V((0,.14,.17))*sin(match*pi)
        hips.y+=.062;hips.z+=.034;rh.y+=.086*(1-match)
    state=(j,*[round(z,4) for vec in [hips,lh,rh,lf,rf] for z in vec],round(look,4),round(pitch,4))
    if state in cache:tracks.extend([dict(cache[state],cut=cut)]*2);continue
    key(p['Hips'],'location',hips);key(p['Hips'],'rotation_quaternion',Q(Z,torsion));key(b['neck'],'rotation_quaternion',neck@Q(Y,look))
    for side,sign,grip,foot in [('L',1,lh,lf),('R',-1,rh,rf)]:
        key(p['Grip.'+side],'location',grip);key(p['Pivot.'+side],'location',foot);key(p['Pivot.'+side],'rotation_quaternion',Q(Z,sign*yaw)@Q(X,pitch)@Q(Y,.075*sign*(not bat))@flat[side]);key(p['Knee guide.'+side],'location',(sign*(.23 if bat else .72),hips.y-.32,hips.z-.36));key(p['Elbow guide.'+side],'location',(sign*.72,hips.y+.09,hips.z+.4))
    x,y,z,d,angle,el=views[j];center=basis@V((x,y,z));axis=V((sin(angle)*cos(el),cos(angle)*cos(el),sin(el)))
    key(cam,'location',center+d*axis);key(cam,'rotation_quaternion',(-axis).to_track_quat('-Z','Y'));s.frame_set(f)
    def center_of(name):
        obj=p[name]
        return project(obj.matrix_world@(sum((V(v) for v in obj.bound_box),V())/8))
    for side in 'LR':
        for joint,ctrl in [('hand','Wrist'),('foot','Toe edge')]:
            bone=b[joint+'_'+side];err=(p['Climber | rig'].matrix_world@bone.head-p[ctrl+'.'+side].matrix_world.translation).length
            if err>.001:errors.setdefault((joint,side,j),[]).append((round(err,3),round(t,2)))
        shoe=b['foot_'+side];ori=(shoe.matrix@shoe.bone.matrix_local.inverted()).to_3x3();ang=math.degrees((-b['calf_'+side].vector).angle(ori@Z));tilts[j]=max(tilts.get(j,0),round(ang,1))
    row=dict(frame=f,view=j,cut=cut,hips=pt(hips),hand=pt(lh),right=pt(rh),feet=[pt(lf),pt(rf)],target=pt(target),bag=project(p['Chalk bag'].matrix_world.translation),lip=pt(V((0,.073,.126))),hook=[pt(q+V((0,.064,.104))) for q in [lf,rf]],head=pt(hips+Z*.78),aim=pt(V((0,.23,1.75))),elbows=[pt(b['upperarm_'+side].tail) for side in 'LR']);cache[state]=row;tracks.extend([row]*2)
    row.update(hand=center_of('Glove.L'),right=center_of('Glove.R'),bag=center_of('Chalk'))
print(kind,len(cache),'poses','IK',[(k,max(v))for k,v in errors.items()],'tilt',tilts,flush=True)
tracks=tracks[:N];samples=sorted(set(samples+[round(v*30)//2*2 for v in {'dyno':[3.46,8.1,21.4,24.8,28.42,30.6,32.3],'bat':[4.2,12,16.7,21.45,27.15,29.96],'sloper':[.87,4,6.88,12.45,17.9,21.77,27.64]}[kind]]));(out/'samples.json').write_text(json.dumps([k/30 for k in samples]));(out/'tracks.json').write_text(json.dumps(tracks));s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
if mode=='rig':
    assert not errors
    sys.exit(0)
if mode=='preview':
    s.render.resolution_percentage=30;s.eevee.taa_render_samples=2;(out/'tracks.json').write_text(json.dumps([tracks[k] for k in samples]))
else:assert not errors
bpy.ops.wm.save_as_mainfile(filepath=str(out/('preview.blend' if mode=='preview' else kind+'.blend')),compress=True)
from frames import render_poses
render_poses()
