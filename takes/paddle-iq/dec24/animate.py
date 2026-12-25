from pathlib import Path
from math import pi,sin,cos
import sys,json,bpy
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
name,mode=sys.argv[-2:];out=root/name;proof=mode=='proof'
sys.path.insert(0,str(root.parents[2]/'blender'))
from pickleball import V,Q,X,Y,Z,Shot,ease,check_take,_key
from paddle_court import court
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,ball,player=court();fps=s.render.fps;assert fps==24
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):obj.scale.z=2.2;obj.location.z*=2.2
H=V((1.5,7.42,0));O=V((4.7578,-7.9671,0));G=V((4.596,-7.42,0));L=V((1.5,-7.42,0));D=V((4.596,7.42,0))
stack=name=='stack';score=name=='score';paint=name=='paint'
a=player(H,rival=stack);b=player(G if score else O,pi,rival=not stack);players=[a,b]
if not paint:
    c=player(D,rival=stack);d=player((6.78,-2.52,0) if stack else L,pi,rival=not stack);players.extend([c,d])
    for side in (c,d):
        shirt=side.objects['Pip | kit'].data.materials[3].node_tree.nodes['Emission']
        shirt.inputs[0].default_value=(.018,.63,.44,1) if (side==d)==stack else (.97,.49,.055,1)
end=round((json.loads((out/'body.json').read_text())['duration']+.23)*fps)/fps
shots={};marks={};times={}
def service(key,person,v,time,target):
    shot=Shot(person,'serve',v,(20,0,0));shots[key]=shot;times[key]=time;marks[key]=mark=shot.outgoing.at(time)[0]
    assert (mark-V((*target,.037))).length<.001 and shot.outgoing.at(time-.002)[1].z<0<shot.outgoing.at(time+.002)[1].z
    print(key,mark,flush=True)
if paint:
    service('base',a,(2.6745665,-14.292843,8.2),1.463052,(4.54,-6.68))
    service('center',a,(1.074149,-11.706708,7.45),1.393142,(3.048,-4.5))
    service('short',a,(2.807991,-9.436789,6.5),1.278583,(4.68,-2.109))
    assert marks['base'].y<-6.655 and abs(marks['center'].x-3.048)<.025 and -2.134<marks['short'].y<-2.083
    cuts=[(0,'quiz1','base',0,.025),(1.33,'quiz2','center',-.015,.018),(2.66,'quiz3','short',-.018,.022),
          (4.02,'windup','base',-.67,-.13),(5.23,'smoke','base',-.13,.11),(6.27,'deep','base',.11,1.17),(7.4,'call','base',1.18,1.42),(8.39,'back','base',-.046,.074),(9.73,'review','base',.065,-.044),(10.65,'base','base',-.044,.071),
          (13.13,'second','center',-.53,.04),(14.23,'follow','center',.049,1.34),(15.68,'split','center',-.064,.052),(17.74,'point','center',-.018,.029),(18.89,'box','center',.91,1.64),
          (21.29,'third','short',-.55,.057),(22.57,'shallow','short',.063,1.18),(24.11,'edge','short',-.102,.084),(25.74,'fault','short',-.03,.06),(26.69,'kitchen','short',1.023,1.51),(28.59,'target','base',.51,1.61),(30.23,'answer','center',-.03,.055)]
    close={'quiz1','quiz2','quiz3','back','review','base','split','point','edge','fault','answer'}
elif stack:
    R=1.81259283;S=1.4875412
    service('feed',a,(2,-13.45,8.3),S,(3.9567,-6.2626));toss=shots['feed']
    ret=Shot(b,'drive',(2.5,-12.1,10.8),(30,0,0),incoming=toss.outgoing,arrival=R)
    assert (ret.outgoing.at(1.827939)[0]-V((1.301,6.314,.037))).length<.001
    cuts=[(0,'outside',-.54,.23),(1.73,'wide',-.46,.05),(3.04,'shoes',-.27,.15),(4.22,'pointing',-.66,-.2),(5.74,'partner',-.33,.21),(6.62,'empty',-.35,.48),(8.55,'stack',-.21,.65),(10.15,'left',-.32,.26),(11.5,'right',.41,1.53),(13.41,'return',1.54,R+.15),(15.29,'sideline',-.42,.29),(17.03,'end',-.32,.48),(18.01,'signal',-.6,-.1),(19.22,'send',-.42,.24),(20.36,'hit',R-.19,R+.21),(21.29,'depth',R+.21,R+1.87),(22.74,'switch',R+.15,R+1.95),(24.62,'inside',R+.17,R+1.56),(26.42,'pair',R+1.73,R+2.1),(27.72,'cover',R+1.97,R+2.19)]
    cuts=[(start,j,'feed',lo,hi) for start,j,lo,hi in cuts]
else:
    v=(2.670174,-14.456266,8.3);service('blue',a,v,1.474301,(4.54,-6.8584));service('red',b,v,1.474301,(1.556,6.8584))
    shots['gold']=Shot(d,'serve',(-3.8,-14,8),(20,0,0));times['gold']=1.45
    cuts=[(0,'puzzle','blue',-1.52,-.62),(1.67,'puzzled','blue',-1.4,-.52),(4,'count','blue',-1.73,-.68),(5.82,'who','blue',-1.24,-.55),(7.56,'nobody','blue',-1.5,-.68),
          (9.44,'four','blue',-.62,.31),(11.53,'ours','blue',-.97,-.48),(12.78,'theirs','blue',-.51,-.07),(13.68,'number','blue',-.76,-.26),(15.09,'two','blue',-1.26,-.34),(17.87,'start','blue',-1.33,-.57),(19.31,'only','blue',-.48,-.22),(21.49,'onTwo','blue',-.83,-.27),
          (23.09,'first','blue',-.43,.14),(23.86,'long','blue',.14,1.396),(24.66,'miss','blue',-.091,.151),(25.6,'grab','blue',1.18,1.707),(27.33,'no','blue',1.38,1.77),(28,'change','red',-1.65,-.53),(29.2,'new','red',-1.02,-.48),(30.66,'still','red',-.61,-.32),(31.91,'one','red',-.41,.047),(33.66,'lost','red',.05,1.51),(34.57,'wideMiss','red',-.045,.052),(35.03,'next','gold',-1.6,-.62),(36.56,'last','gold',-.63,-.16)]
    close={'miss','wideMiss'}
cuts.append((end,'','','',''))
def ready(p,t,f,pose='',u=0):
    sway=sin(4*t);shift=.04*sway;lift=.5-.5*cos(2*pi*u);hips=V((shift,0,.811+.022*cos(5*t)))
    grip=hips+V((.21,-.38,.26+.05*sway));free=hips+V((-.19,-.33,.21-.052*sway))
    if pose=='point':grip+=V((.44*lift,.13*lift,.28*lift))
    if pose=='reach':free+=V((-.43*lift,.08*lift,.26*lift))
    if pose=='shrug':free+=V((-.27*lift,.14*lift,.37*lift));grip+=V((.23*lift,.07*lift,.18*lift))
    return p._bake(f,[V((.27,0,0)),V((-.27,0,0))],hips,.09*sway,.14,grip,Q(Y,.62+.16*sway),free,.07*sway,'ready',t,ball.location)
def run(p,t,f,delta,n,duration):
    # Alternating plants. During stance each shoe stays fixed in court space.
    stride=V(delta)/(n-1);phase=min(n,max(0,t*n/duration));feet=[]
    for i,sign in enumerate((1,-1)):
        step=2*int((phase+2-i)/2)+i-2
        if step<0:dist=0;lift=0
        else:
            u=min(1,phase-step);lo=max(0,step-1);hi=min(n-1,step+1)
            dist=lo+(hi-lo)*ease(u);lift=.143*sin(pi*u)
        if p==d:
            beat=max(0,phase-i);pair=min(3,int(beat/2));u=min(1,beat-2*pair)
            dist=(pair+ease(u))*(n-1)/4;lift=.064*sin(pi*u)
        # Preserve the drive's forward plant until the right shoe lifts.
        offset=-.12*(1-ease(phase-1)) if p==b and i==1 else 0
        feet.append(V((sign*.27,offset,lift))+stride*dist)
    hips=(feet[0]+feet[1])*.5;hips.z=.664+.068*sin(pi*phase)**2+.14*(1-ease(phase)+ease(phase-n+1))
    swing=sin(pi*phase);grip=hips+V((.23,-.36+.11*swing,.31));free=hips+V((-.23,-.31-.13*swing,.3))
    return p._bake(f,feet,hips,.21*swing,.29,grip,Q(Y,.62),free,-.19*swing,'advance',t,ball.location)
def motion(j,key,t,f,u):
    source=shots[key];server=source.player
    if score:
        a.origin=H if key=='blue' else V((.84,7.86,0))
        b.origin=G if key!='blue' else V((5.37,-7.86,0))
        c.origin=D if key=='blue' else V((4.596,2.52,0))
        d.origin=L if key!='blue' else V((1.5,-2.52,0))
    if stack and t>R-.6:
        rt=t-R
        if rt<=.24:m=ret.sample(ball,rt,f)
        else:m={'ball':ret.outgoing.bake(ball,rt,f),'players':dict([run(b,rt-.24,f,(3.07,-5.47,0),11,1.72)])}
    elif t<-.67:
        v=ease((-.67-t)/.32);w=sin(5*t)*v;lift=sin(pi*u)*v if j in ('puzzled','nobody') else 0
        hips=V((.046*w,0,.82+.024*w))
        pose=server._bake(f,[V((.27,0,0)),V((-.27,0,0))],hips,.08*w,.16,V((.17+.29*lift,-.38,1.05+.076*w+.28*lift)),Q(Y,.55+.13*w),V((-.18-.13*lift,-.34,1.06+.087*w+.08*lift)),.1*w,'ready',t,server.origin+server.facing@V((.1,-1,1.12+1.14*v)))
        hand=server.objects['Grip.R']
        _key(ball,f,server.origin+server.facing@hand.location+Z*.093,Q());m={'players':dict([pose]),'ball':[ball.name,None,hand.name]}
    else:m=source.sample(ball,t,f)
    for p in players:
        if p.paddle.name in m['players']:continue
        if stack and p==d and t>R:pose=run(p,t-R-.18,f,(2.18,0,0),8,1.32)
        elif stack and p==b and j in ('pointing','signal'):pose=ready(p,t,f,'point',u)
        elif stack and p==d and j in ('outside','partner','signal'):pose=ready(p,t,f,'shrug',u)
        elif score and p==c and j in ('grab','no','who','two'):pose=ready(p,t,f,'reach' if j=='grab' else 'shrug',u)
        elif stack and p==a and t>R:pose=p.move((.58,0),t-R-1.19,f,watch=ball.location)
        elif p==b and paint:pose=p.move((.43,0),t-1.04,f,watch=ball.location)
        else:pose=ready(p,t,f)
        m['players'][pose[0]]=pose[1]
    return m

def camera(j,key,t,u,f):
    def look(at,axis,dist,lens=44):
        offset=V(axis).normalized()*dist;cam.location=V(at)+offset;cam.rotation_quaternion=(-offset).to_track_quat('-Z','Y');cam.data.lens=lens
    def board(y=0,x=3.048,dist=20):look((x,y,0),(0,-.014,1),dist)
    def front(p,dist=3.55,axis=(.42,-1,.21),h=.91):look(p.origin+p.facing@V((.1,-.21,h)),p.facing@V(axis),dist)
    if paint:
        pt=marks[key]
        if j in close:
            axis=(.27,-1,.71) if key=='center' else (1,.22,.6)
            if j in ('review','point','fault'):axis=(.001,-.018,1)
            look(pt+Z*.055,axis,1.46 if j in ('quiz1','quiz2','quiz3','point','answer') else 2.12)
        elif j=='windup':front(a,3.94,(-.73,-1,.21))
        elif j=='smoke':front(a,3.27,(.93,-.76,.3))
        elif j in ('deep','shallow'):board(.39,3.048,20.8)
        elif j=='call':front(b,2.72,(-.39,-1,.12),1.25)
        elif j=='second':front(a,3.84,(-.3,-1,.24))
        elif j=='third':front(a,4.26,(1,-.57,.47))
        elif j=='follow':look(ball.location+Z*.13,(.32,1,.55),2.71+.6*ease(u),36)
        else:board(-3.49,3.048,14.95)
    elif stack:
        if j=='outside':look((6.41,-2.52,.88),(.26,1,.37),4.89)
        elif j=='shoes':look((6.46,-2.54,.21),(.18,1,.76),2.87)
        elif j in ('wide','empty','stack','end'):board(-4.75,3.49,18.65)
        elif j in ('pointing','signal'):front(b,4.34,(-.12,-1,.21))
        elif j=='partner':front(d,3.67,(-.37,-1,.24))
        elif j in ('left','right'):board(-4.99,3.49,18.65)
        elif j in ('hit','return'):front(b,4.77,(.97,-.46,.43))
        elif j=='sideline':look((6.33,-2.56,.86),(-.11,1,.49),4.84)
        elif j=='send':front(a,3.88)
        elif j=='depth':board(0,3.048,22.39)
        elif j=='switch':
            e=ease(u);look((3.61,-4.65,.43),(0,-.345+.321*e,1),18.65-1.16*e)
        elif j=='inside':look((5.64,-2.49,.86),(.02,1,.4),7.56)
        elif j=='pair':look((3.05,-2.53,.92),(.09,1,.26),10.62)
        else:board(-3.43,3.048,15.5)
    else:
        p=shots[key].player
        if j in ('puzzle','puzzled','count','nobody','number','only','onTwo','first','new','one','next','last'):
            front(p,4.51 if j in ('puzzle','onTwo','new','next') else 3.73,(-.35 if j in ('puzzled','number','one','last') else .57,-1,.22),1.14)
        elif j in ('who','grab','no'):front(c,3.78,(-.32,-1,.38),1.01)
        elif j in ('ours','two','start'):look((3.048,7.21,.77),(.015,-1,.56),10.66)
        elif j=='still':look((3.048,-7.23,.81),(.01,1,.47),10.66)
        elif j=='theirs':look((3.14,-4.62,.81),(-.29,1,.92),12.55)
        elif j in ('miss','wideMiss'):look(marks[key]+Z*.13,(1,.09,.72),2.16)
        elif j=='change':look((3.048,5.83-11.66*ease(u),.61),(.001,-.012,1),15.66)
        else:board(0,3.048,23.42)
    cam.data.clip_start=8 if j=='switch' else .035
    cam.data.keyframe_insert(data_path='clip_start',frame=f)
    for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
    cam.data.keyframe_insert(data_path='lens',frame=f)
def screen(pt):
    x,y,z=world_to_camera_view(s,cam,V(pt));return [round(1080*x),round(1920*(1-y))]
def rect(x0,y0,x1,y1):return [screen((x,y,.011)) for x,y in [(x0,y0),(x0,y1),(x1,y1),(x1,y0),(x0,y0)]]
s.frame_start=1;s.frame_end=round(end*fps);rows=[];samples=[]
for (start,j,key,lo,hi),(stop,*_) in zip(cuts,cuts[1:]):
    i0=round(start*fps);count=round(stop*fps)-i0
    if not stack and j in close:lo+=times[key];hi+=times[key]
    hits=[0,R] if stack else [0,times[key]]
    knots={0:lo,count-1:hi}
    for h in hits:
        if min(lo,hi)<h<max(lo,hi):knots[round((count-1)*(h-lo)/(hi-lo))]=h
    ids=sorted(set(knots)|{count//2});s.timeline_markers.new(j,frame=i0+1)
    for i in (ids if proof else range(count)):
        low=max(k for k in knots if k<=i);high=min(k for k in knots if k>=i);u=i/(count-1);f=i+i0+1
        t=knots[i] if i in knots else knots[low]+(knots[high]-knots[low])*(i-low)/(high-low)
        m=motion(j,key,t,f,u);camera(j,key,t,u,f);s.frame_set(f)
        r=dict(frame=f,cut=f if proof else j,shot=j,key=key,u=u,t=t,motion=m,ball=screen(ball.location),hips=[screen(p.objects['Hips'].matrix_world.translation) for p in players])
        if paint or score:
            r['dt']=t-times[key]
            if key in marks:r['land']=screen(marks[key])
            if j in ('deep','shallow','box','kitchen','target','long','lost'):
                r['route']=[screen(shots[key].outgoing.at(t*k/36)[0]) for k in range(37)]
                r['box']=rect(3.048,-6.706,6.096,-2.134);r['kitchen']=rect(0,-2.134,6.096,0)
        if stack:
            r['rt']=t-R
            if j in ('wide','empty','stack','left','right','end','switch','cover'):
                r['left']=rect(0,-6.706,3.048,-2.134);r['right']=rect(3.048,-6.706,6.096,-2.134)
                r['arrows']=[[screen(O+Z*.14),screen((1.688,-2.497,.14))],[screen(d.origin+Z*.14),screen((4.60,-2.52,.14))]]
            if j=='depth':r['route']=[screen(ret.outgoing.at((t-R)*k/36)[0]) for k in range(37)]
        rows.append(r)
        if i in ids:samples.append(f-1)
assert proof or len(rows)==s.frame_end
check_take(s,rows);print('Checked',name,len(rows),flush=True)
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
render_poses()
