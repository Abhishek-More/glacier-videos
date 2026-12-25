from pathlib import Path
import bpy,sys,math,json
from math import sin,cos,pi,sqrt,exp
from mathutils import Quaternion as Q,Vector as V
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
kind,mode=sys.argv[-2:];out=root/kind;proof=mode=='proof'
sys.path.insert(0,str(root.parents[1]/'blender'))
from climbing import Climber,FEET,HANDS,GRAVITY,ease,knees,X,Y,Z
from frames import render_poses
s=bpy.context.scene;p=s.objects;cam=s.camera
for o in [*p,cam.data]:o.animation_data_clear()
s.frame_set(1);s.timeline_markers.clear();fps=s.render.fps=24
meta=json.loads((out/'words.json').read_text());N=math.ceil((meta['duration']+.65)*fps);s.frame_end=N
swap=kind=='swap';under=kind=='under';smear=kind=='smear'
wall=p['Wall angle'];wall.rotation_euler.x=.32 if smear else 0
for o in p:
    if o.name in ('Sphere','Cylinder') or o.name.startswith('Hold '):o.hide_render=True
    if o.name.startswith(('Hold 10','Hold 12','Hold 14','Hold 16','Hold 17','Hold 18')):o.hide_render=False
bpy.context.view_layer.update();c=Climber(p);M=wall.matrix_world.copy()
L,R=FEET;A,B=HANDS

def hold(pt,hand=True,width=1,invert=False):
    o=p['Hold 0'+('2' if hand else '3')+' | Tangerine sandstone'].copy();s.collection.objects.link(o)
    o.location=pt;o.scale.x*=width;o.hide_render=False;o.hide_viewport=False
    if invert:o.rotation_euler.y=pi
    return o

def step(pt,w=1):
    q=V((pt[0],.052,pt[1]));hold((q.x,0,q.z-.042),False,w);return q

def jug(x,z):
    hold((x,0,z-.083));return V((x,.172,z))

def blend(k,a,b,u,arc):
    if u<=0:locked[k]=a;return
    if u>=1:locked[k]=b;return
    free[k]=a.lerp(b,u)+V(arc)*sin(pi*u)

def ramp(a,b):return ease((t-a)/(b-a))

def body(h,lean=.12,twist=0,look=.16,pitch=(.14,.14),yaw=.45,spread=.56):
    breath=sin(3.42*t);h=h+V((.009*sin(2.7*t),.012*breath,.008*cos(3*t)))
    c.pose(h,locked,free,lean=lean+.012*breath,twist=twist+.018*cos(2.8*t),gaze=look+.042*sin(2.9*t),pitch=pitch,yaw=yaw,spread=spread)

if swap:
    hands={A:jug(.34,1.838),B:jug(-.34,1.838)};anchor=step((0,.421),2.14);first=anchor+X*.086;second=anchor-X*.086
    start=step((-.415,.243));goal=step((.542,.606));aim=anchor
    def action():
        locked.update(hands);down=V((.255,.161,.26));miss=V((-.156,.056,.434))
        if t<14.62:
            if t<3.76:clock=(t-.32)*.34
            elif t<7.1:clock=-1.54+.77*ramp(3.76,6.94)
            else:clock=-.75+.64*ramp(7.10,10.60)+.12*ramp(10.65,11.42)+max(0,t-11.42)*.41
            shift=ease((clock+.74)/.47);release=ease((clock+.045)/.17);slip=ease((clock-.074)/.26)
            h=V((-.109,.418,1.067)).lerp(V((.012,.409,1.146)),shift)
            if not release:locked[L]=anchor
            else:free[L]=anchor+V((.188,.121,.039))*release+Z*.083*sin(pi*release)
            u=ease((clock+.54)/.50)
            if u==0:locked[R]=start
            else:free[R]=start.lerp(miss,u)+V((-.016,.071,.139))*sin(pi*u)+V((.057,.102,.017))*release
            swing=max(0,clock-.076);arc=sin(sqrt(GRAVITY/.82)*swing)*exp(-1.8*swing)
            if slip:
                for i,k in enumerate((L,R)):
                    end=V(((1-2*i)*.205,.278+.51*arc+.07*i,.058+.073*i+.14*arc))
                    free[k]=free[k].lerp(end,slip)
            h+=V((.017,.066,-.30))*slip+V((0,.086,.045))*arc
            body(h,.138-.115*slip,look=-.27+.28*slip,pitch=(.12+.61*slip,.16+.54*slip),yaw=-.17,spread=.4);return
        if t<16.08:
            u=ramp(14.65,15.68);locked[R]=start;blend(L,down,anchor,u,(.05,.075,.089));body(V((-.08,.409,1.041)),look=-.34,yaw=-.17);return
        put=ramp(19.38,20.73);cross=ramp(21.49,22.83);load=ramp(23.38,25.21);lift=ramp(26.41,27.97)
        if not put:free[L]=down+X*.031*sin(t*3)+Z*.022*cos(t*4)
        elif lift:blend(L,first,goal,lift,(.04,.116,.13))
        else:blend(L,down,first,put,(.012,.125,.103))
        blend(R,start,second,cross,(-.012,.092,.129))
        h=V((-.153,.424,1.028)).lerp(V((.076,.39,1.193)),ramp(20.53,21.91)).lerp(V((-.077,.397,1.194)),load)
        h+=V((.211,-.035,.072))*ramp(27.67,29.67)-Z*.035*sin(pi*load)
        body(h,.14,-.09+.21*load-.16*lift,-.34+.58*ramp(27.8,29.33),(.12+.12*lift,.15),-.19+.09*lift,.43)
    shots=[(0,'kick',(.004,.13,.43),1.54,.24,.39),(1.26,'swing',(0,.37,.97),3.89,.49,.12),(2.39,'air',(0,.37,.37),2.49,1,.15),(3.76,'plan',(.01,.28,1.03),3.81,.18,.13),(5.55,'next',(.278,.13,.58),2.64,.25,.23),(7.1,'blocked',(0,.12,.45),1.74,.03,.39),(8.62,'middle',(0,.123,.451),1.28,-.2,.74),(10.65,'hop',(0,.29,.95),3.75,-.2,.13),(11.88,'miss',(0,.21,.347),2.43,.36,.19),(12.88,'hang',(0,.31,1),3.97,.55,.09),(14.62,'rewind',(0,.166,.408),1.79,.23,.51),(16.08,'space',(0,.103,.396),1.21,.18,.65),(17.16,'two',(0,.116,.422),1.38,-.13,.78),(19.36,'left',(.075,.148,.407),1.59,.21,.47),(21.37,'right',(-.076,.131,.423),1.83,-.21,.43),(23.36,'weight',(0,.22,.642),2.83,.02,.24),(25.34,'loaded',(-.027,.14,.436),1.48,-.21,.41),(26.46,'across',(.178,.24,.672),2.73,.11,.18),(28.75,'end',(.08,.25,1.181),3.8,.29,.16)]
    moving='weight'
elif under:
    main=jug(.376,1.695);goal=jug(.413,2.272);aim=V((-.322,.146,1.473));hold((aim.x,0,aim.z),True,1.42,True)
    lower=[step((.34,.203)),step((-.338,.203))];higher=[step((.475,.573)),step((-.361,.62))]
    main.y=goal.y=.244
    underneath=V((-.322,.176,1.347));top=V((-.34,.201,1.588))
    rig=p['Climber | rig']
    # Use the glove center as the contact, not the old offset grip control.
    for side in 'LR':
        g=p['Glove.'+side]
        center=g.matrix_world@(sum(map(V,g.bound_box),V())/8)
        wrist=rig.matrix_world@c.bones['hand_'+side].head
        p['Wrist.'+side].location=p['Grip.'+side].matrix_world.to_quaternion().inverted()@(wrist-center)

    def align_arm(side,pole):
        grip=p['Grip.'+side];hand=-p['Wrist.'+side].location
        upper=c.bones['upperarm_'+side];fore=c.bones['lowerarm_'+side]
        shoulder=rig.matrix_world@upper.head
        delta=grip.location-shoulder;axis=delta.normalized()
        # Solve to the palm with the cuff in line with the forearm.
        along=(delta.length_squared+upper.length**2-(fore.length+hand.length)**2)/(2*delta.length)
        bend=(pole-axis*pole.dot(axis)).normalized()
        elbow=shoulder+axis*along+bend*sqrt(upper.length**2-along**2)
        p['Elbow guide.'+side].location=elbow
        grip.rotation_quaternion=hand.rotation_difference(grip.location-elbow)

    def action():
        roll=ramp(8.45,10.25)
        if t<8.45:
            a=.18+.82*ramp(0,1.36) if t<1.41 else ramp(1.54,2.9) if t<3.31 else 1-ramp(3.31,3.97)+ramp(4.12,5.14)
            free[B]=top.lerp(V((-.457,.407,1.186)),a)+V((-.032,.063,.024))*sin(pi*a)+V((.017*sin(5*t),0,.013*cos(4*t)))*a
        elif roll<1:free[B]=V((-.474,.407,1.177)).lerp(underneath,roll)-Z*.083*sin(pi*roll)
        else:locked[B]=underneath
        high1=ramp(19.71,20.52);high2=ramp(20.83,21.72);up=ramp(20.15,22.39);pull=ramp(23.22,25.35);reach=ramp(26.92,28.06)
        blend(L,lower[0],higher[0],high1,(.075,.121,.081));blend(R,lower[1],higher[1],high2,(-.084,.131,.071));blend(A,main,goal,reach,(.079,.161,.034))
        h=V((.019,.481,.926)).lerp(V((-.046,.432,1.282)),up)+V((.026,-.041,.077))*pull
        h.x+=-.108*ramp(19.09,19.97)+.239*ramp(20.28,20.98)-.131*ramp(21.59,22.51)+.062*reach
        h.z+=.051*sin(4.15*t)*(1-ramp(4.8,5.8))+.035*sin(3.62*t)*ramp(13,14)*(1-ramp(17,18))
        body(h,.157-.08*up,.085-.142*pull,.09-.38*ramp(18.21,19.6)+.61*ramp(21.33,23.3),(.13+.115*high1,.19),.61,.61)
        align_arm('R',V((-.36,.55,-.52)))
        align_arm('L',V((.55,.41,-.31)))
        bpy.context.view_layer.update()
    shots=[(0,'slip',(-.397,.225,1.375),1.56,-.69,.16),(1.41,'off',(-.115,.278,1.317),2.83,-.36,.21),(3.31,'again',(-.364,.243,1.373),1.86,-.48,.28),(4.51,'miss',(-.031,.29,1.037),3.62,-.39,.14),(5.57,'bolt',(-.392,.127,1.322),1.79,.16,.08),(7.33,'flip',(-.351,.161,1.353),1.44,-.75,.09),(8.45,'lip',(-.38,.17,1.301),1.75,-.79,.27),(10.64,'under',(-.365,.18,1.25),1.33,-.57,-.42),(12.1,'up',(-.323,.192,1.273),1.83,-.84,-.19),(13.31,'elbow',(-.28,.34,1.205),2.12,-1.07,.14),
           (14.58,'low',(0,.29,.995),3.65,-.55,.08),(16.1,'curl',(-.21,.309,1.236),2.53,-.78,.17),
           (18.25,'other',(.37,.25,1.63),1.72,.34,.1),(19.7,'step',(0,.25,.493),2.67,-.81,.34),
           (21.3,'waist',(-.121,.31,1.205),3.21,-1,.12),(23.07,'press',(0,.238,.84),3.12,.73,.14),
           (24.41,'pull',(-.251,.246,1.316),2.33,-.76,.08),(26.2,'reach',(0,.274,1.395),3.93,.84,.12),
           (28.78,'end',(0,.29,1.433),3.92,-.41,.12)]
    moving='lip'
else:
    main=jug(.379,1.7);fixed=jug(-.337,1.713);goal=jug(.385,2.137);start=step((-.348,.258));aim=V((.32,.012,.53))
    def action():
        locked[B]=fixed;slip=0;stepup=0;get=0
        if t<10.02:
            rise=ramp(5.77,7.25);slip=ramp(7.82,8.58);high=rise;load=1;stepup=1;get=0
        elif t<21.08:
            high=1-ramp(16.63,18.47);load=ramp(17.33,20.82);stepup=0
        else:
            high=ramp(21.55,22.95)-ramp(25.47,26.61);load=ramp(28.75,30.54);stepup=ramp(31.21,32.38);get=ramp(32.29,33.42)
        blend(A,main,goal,get,(.092,.11,.012))
        if 10.02<=t<16.81:
            a=ramp(14.81,16.81);free[L]=V((.438,.152,.4+.051*sin(t*4))).lerp(aim,a)+Z*.099*sin(pi*a)
        elif slip:free[L]=aim+V((.046,.094,-.329))*slip+Y*.036*sin(pi*slip)
        else:locked[L]=aim
        if not stepup:locked[R]=start
        else:free[R]=start.lerp(V((-.219,.143,.493+.056*sin(3*t))),stepup)+Y*.11*sin(stepup*pi)+V((-.035,.044,-.186))*slip
        h=V((-.091,.437,1.034)).lerp(V((.127,.384,1.105)),load).lerp(V((.207,.322,1.298)),stepup)
        h+=V((-.156,.182,-.405))*slip;h.z+=.038*sin(12*(t-8.58))*exp(-3*(t-8.58)) if t>8.58 else 0
        pitch=-.417+.213*high+.485*slip+.022*sin(3.45*t)+.012*cos(t*5.12)
        body(h,.182-.13*stepup+.11*slip,.059-.164*load,-.29+.55*get,(pitch,.08+.14*stepup),.124,.48)
        return pitch
    shots=[(0,'nothing',(.236,.11,.57),1.78,1.02,.09),(1.53,'balance',(.043,.272,1.08),3.77,.54,.16),(2.37,'zoom',(.303,.074,.558),1.97,.75,.14),(3.92,'blank',(.315,.105,.498),1.26,1.32,-.105),(5.57,'rise',(.327,.157,.534),1.41,1.15,.058),(7.5,'skate',(.297,.105,.428),1.98,.83,.11),(8.51,'catch',(.009,.316,.954),3.86,.85,.13),(10.02,'slab',(.007,.276,1.026),4.1,1.19,.06),(11.76,'angle',(.012,.257,1.059),3.99,1.32,.07),(13.07,'empty',(.012,.124,.508),2.61,.14,.22),(15.5,'plant',(.334,.099,.481),1.87,.67,.17),(17.1,'smear',(.252,.132,.578),2.02,1.12,.07),(18.36,'rubber',(.314,.075,.522),1.31,1.24,.04),(20.06,'friction',(.314,.089,.55),1.74,.83,.14),(21.07,'heel',(.317,.151,.539),1.64,1.15,.02),(23.47,'tip',(.319,.081,.572),1.17,1.28,-.09),(25.5,'lower',(.32,.137,.512),1.51,1.22,.039),(26.63,'press',(.322,.095,.522),1.48,.82,.16),(28.79,'shift',(.024,.273,1.009),3.45,.31,.16),(30.68,'stand',(.132,.224,.988),3.72,.86,.09),(32.37,'reach',(.088,.235,1.324),3.86,.24,.15),(33.87,'end',(.092,.264,1.32),3.86,.55,.13)]
    moving='zoom'

def screen(pt):
    q=world_to_camera_view(s,cam,pt);return [round(1080*q.x),round(1920*(1-q.y))]
def glove(k):
    o=p['Glove.'+k];return screen(o.matrix_world@(sum(map(V,o.bound_box),V())/8))
rows=[];samples=[]
for z,(cut,j,target,d,yaw,el) in enumerate(shots):
    i0=round(cut*fps);i1=round(shots[z+1][0]*fps) if z+1<len(shots) else N
    s.timeline_markers.new(j,frame=i0+1);ids=sorted({i0,(i0+i1)//2,i1-1});samples.extend(ids)
    for i in ids if proof else range(i0,i1):
        f=i+1;t=i/fps;u=(i-i0)/(i1-i0-1);a=yaw;e=el;dist=d;at=V(target);v=ease(u)
        if swap and j=='two':e=.45
        if under and j in ('slip','again','bolt','flip','lip','under','up','elbow','curl','pull'):at.z+=.126;at.x+=.035
        if j==moving:
            if swap:at.z+=.509*v;dist+=.61*v;a+=.33*v
            if under:e-=.72*v;at.z-=.051*v
            if smear:dist-=.831*v;a+=.47*v
        s.frame_set(f);axis=V((sin(a)*cos(e),cos(a)*cos(e),sin(e)))
        cam.location=M@at+dist*axis;cam.rotation_quaternion=(-axis).to_track_quat('-Z','Y')
        for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
        locked={};free={};pitch=action();motion=c.bake(f)
        if under:
            for side in 'LR':
                grip=p['Grip.'+side];g=p['Glove.'+side]
                center=g.matrix_world@(sum(map(V,g.bound_box),V())/8)
                bone=c.bones['lowerarm_'+side]
                wrist=rig.matrix_world@bone.tail
                assert (center-grip.matrix_world.translation).length<.001,(f,side,center,grip.location)
                assert (center-wrist).normalized().dot((wrist-rig.matrix_world@bone.head).normalized())>.999,(f,side)
                grip.keyframe_insert(data_path='rotation_quaternion',frame=f)
        elbow=p['Climber | rig'].matrix_world@c.bones['lowerarm_R'].head
        row=dict(frame=f,view=j,cut=cut,u=u,motion=motion,hips=screen(p['Hips'].matrix_world.translation),hand=glove('L'),right=glove('R'),elbow=screen(elbow),feet=[screen(p[k].matrix_world.translation) for k in FEET],target=screen(M@aim),goal=screen(M@goal),knees=knees(p))
        if smear:
            row['heel']=screen(M@(p[L].location+Q(Z,.124)@Q(X,pitch)@V((0,.24,.047))))
            row['wall']=[screen(M@V((.631,.003,h))) for h in (.35,1.76)]
        rows.append(row)
assert proof or len(rows)==N
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples));s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
if proof:s.render.resolution_percentage=30;s.eevee.taa_render_samples=2
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else kind+'.blend')),compress=True)
print('Baked',kind,len(rows),flush=True);render_poses()
