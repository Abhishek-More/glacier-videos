from pathlib import Path
import bpy, sys, json
from mathutils import Vector as V, Quaternion as Q
from math import pi, sin, exp
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent
name,mode=sys.argv[-2:];out=root/name
sys.path.insert(0,str(root.parents[2]/'blender'))
from paddle_court import court
from pickleball import Shot, Flight, X, Y, Z, ease, check_take, RADIUS
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
cam,ball,player=court();fps=s.render.fps
assert fps==24
s.world.color=(.013,.028,.058)
for obj in s.objects:
    if obj.name.startswith('Panel'):
        obj.scale.z=2.2;obj.location.z*=2.2

def look(center,axis,distance,lens=44):
    offset=V(axis).normalized()*distance
    cam.location=V(center)+offset
    cam.rotation_quaternion=(-offset).to_track_quat('-Z','Y');cam.data.lens=lens

def screen(p):
    v=world_to_camera_view(s,cam,V(p));return [round(v.x*1080),round((1-v.y)*1920)]

def head(who,yaw,pitch,f):
    swivel,neutral=who.head
    swivel.rotation_quaternion=Q(Z,yaw)@Q(X,pitch)@neutral
    swivel.keyframe_insert(data_path='rotation_quaternion',frame=f)

def expression(f,open_amount,blink):
    mouth=s.objects['Mouth'];mouth.scale.z=.006+.018*open_amount
    mouth.keyframe_insert(data_path='scale',frame=f)
    for key in ('Eye','Eye.001'):
        eye=s.objects[key];eye.scale.z=1-.94*blink;eye.keyframe_insert(data_path='scale',frame=f)

def feet(who):
    return [screen(who.objects['Pivot.'+s].matrix_world@V((0,-.18,.023))) for s in 'LR']

def fault(j,t,u,f):
    legal=j in ('space','clean','step','legal','timing','finish')
    blue.origin=safe if legal else close
    action=good if legal else bad
    if j=='space':
        a=ease(u*2.2);b=ease(u*2.2-1);shift=ease(u*1.1)
        legs=[V((.27,-.185*(1-a),.066*sin(pi*a))),V((-.27,-.185*(1-b),.062*sin(pi*b)))]
        h=V((-.044*sin(2*pi*shift),-.185*(1-shift),.82-.045*sin(pi*shift)))
        pose=blue._bake(f,legs,h,0,.16,h+V((.17,-.38,.23)),Q(Y,.55),h+V((-.18,-.34,.24)),0,'step',t,None)
        from pickleball import _key
        hand=blue.objects['Grip.R']
        _key(ball,f,safe+hand.location+Z*.093,Q())
        motion={'players':dict([pose]),'ball':[ball.name,None,hand.name]}
    elif j in ('look','after','protest'):
        lean=ease((t-.58)/.36)*(1-ease((t-1.71)/.34))
        hips=V((.036*sin(t*3),0,.82+.014*sin(5*t)))
        grip=hips+V((.37,-.21,.12));free=hips+V((-.33,-.26,.2+.32*ease((t-1.63)/.43)))
        pose=blue._bake(f,[V((a,0,0)) for a in (.27,-.27)],hips,.13*sin(t*3),.13+.24*lean,grip,Q(Y,.95),free,0,'look',t,None)
        head(blue,-.23*lean+.1*sin(7*t),.82*lean+.054*sin(8*t),f)
        motion={'players':dict([pose]),'ball':bad.outgoing.bake(ball,.65,f)}
    elif t>.63:
        lead=ease((t-.63)/.32);gather=ease((t-.95)/.33);stride=ease((t-.63)/.65)
        legs=[V((.27,-.55*gather,.073*sin(pi*gather))),V((-.27,-.61*lead,.087*sin(pi*lead)))]
        h=V((.052*sin(2*pi*stride),-.58*stride,.82-.065*sin(pi*stride)+.01*sin(8*(t-1.28))*gather))
        pose=blue._bake(f,legs,h,.12*sin(2*pi*stride),.16,h+V((.17,-.38,.23)),Q(Y,.55),h+V((-.18,-.34,.24)),0,'step',t,action.outgoing.at(t)[0])
        motion={'players':dict([pose]),'ball':action.outgoing.bake(ball,t,f)}
    else:motion=action.sample(ball,t,f)
    if j=='toe':look((1.195,6.784,.042),(-.23,-1,1.42),.893)
    if j=='look':look((1.5,6.8,1.34),(.28,-1,.22),1.95)
    if j=='after':look((1.5,6.87,.14),(.32,-.76,1.6),2.27)
    if j=='protest':look((1.48,6.81,1.4),(-.22,-1,.1),1.66)
    if j in ('rewind','strike'):look((1.58,6.83,.855),(.49,-1,.28),3.65)
    if j=='reveal':
        # The only moving setup: settle from paddle impact onto the painted line.
        e=ease((u-.17)/.69)
        look(V((1.61,6.77,.62)).lerp(V((1.19,6.776,.048)),e),(-.46,-1,.43+.86*e),3.18-2.2*e)
    if j=='plant':look((1.51,6.95,.23),(.43,-1,.75),2.74)
    if j=='line':look((1.289,6.745,.083),(.76,-1,.75),1.36)
    if j=='space':look((1.5,6.924,.14),(.18,-1,1.94),2.57)
    if j=='clean':look((1.58,6.94,.81),(.62,-1,.32),3.86)
    if j=='legal':look((1.5,6.61,.83),(.55,-1,.32),3.88)
    if j in ('timing','finish'):look((1.58,6.91,.59),(.95,-.52,.56),3.58)
    if j=='step':look((1.54,6.81,.225),(1,-.16,.61),2.89)
    expression(f,(.52+.47*sin(35*t)) if j=='protest' else .23*float(j=='look'),max(0,1-abs(t-1.93)/.074))
    return motion

def nelson(j,t,u,f):
    evade=j in ('focus','send','clear','land','wrong','theirs','receiver','past')
    if t>=impact and not evade:
        path=rebound.bake(ball,t-impact,f)
        motion={'players':dict([red.stroke('serve',t,f,watch=ball.location)]),'ball':path}
    else:motion=delivery.sample(ball,t,f)
    players=motion['players']
    for p in (partner,other):
        key,pose=p.move((0,0),t,f,watch=ball.location);players[key]=pose
    since=max(0,t-impact);shock=sin(min(1,since/.29)*pi)*exp(-since*3)
    talk=ease((t+.64)/.34)*(1-ease((t-.2)/.49))
    if evade:
        key,pose=blue.move((.63,0),t,f,dodge=True,watch=ball.location)
    else:
        hips=V((.028*talk,.115*shock,.82-.049*shock+.011*talk*sin(11*t)))
        grip=hips+V((.17+.215*shock,-.38+.24*shock,.23+.058*shock))
        free=hips+V((-.18-.23*shock+.035*talk,-.34+.24*shock,.24+.146*shock+.25*talk))
        key,pose=blue._bake(f,[V((a,0,0)) for a in (.27,-.27)],hips,.58*talk,.16-.31*shock,grip,Q(Y,.55+.6*shock),free,.29*talk,'recoil',t,None)
        head(blue,1.63*talk-.12*shock,.035*sin(10*t)*talk+.42*ease((since-.05)/.21),f)
    players[key]=pose
    expression(f,0 if evade else max(talk*(.5+.48*sin(40*t)),ease((t-impact+.095)/.075)),0 if evade else max(0,1-abs(t-impact-.06)/.067))
    if j in ('sting','name'):look((1.56,2.43,1.22),(-.36,-1,.085),1.98 if j=='sting' else 2.46)
    if j in ('boxes','court','wrong'):look((3.048,3.43,.22),(0,-.42,1),12.85,36)
    if j=='kitchen':look((1.51,2.48,.81),(1,-.36,.34),3.85)
    if j=='coach':look((1.54,2.42,1.3),(1,.32,.04),1.92)
    if j in ('load','send','theirs'):look((1.93,-7.06,.862),(-.48,1,.22),3.67)
    if j=='flight':
        # Track on one fixed bearing. Stop short of the player, above the tape.
        look(ball.location+Z*.065,(.29,-1,.26),2.57,36)
    if j=='side':look((1.52,2.03,.99),(-.83,-1,.23),3.62)
    if j=='focus':look((1.52,2.39,1.39),(.24,-1,.07),1.64)
    if j=='clear':look((1.83,2.42,.83),(-.24,-1,.32),4.25)
    if j=='land':look((1.57,4.12,.29),(1,-.19,.56),3.76)
    if j=='receiver':look((3.22,3.91,.87),(-.32,-1,.34),8.66,35)
    if j=='past':look((1.77,2.66,.87),(.85,-1,.27),4.68,37)
    return motion

if name=='one-toe':
    close=V((1.5,7.005,0));safe=V((1.5,7.19,0));blue=player(close)
    bad=Shot(blue,'serve',(2,-13.45,8.3),(20,0,0));blue.origin=safe
    blue.toss=blue.flight('serve',(1.9,-.6,-2.8));good=Shot(blue,'serve',(2,-13.45,8.3),(20,0,0))
    blue.origin=close
    # Same release in player space, different world-space tosses.
    setup=fault
    cuts=[(0,'toe',0,.5),(2.04,'look',.53,1.06),(3.06,'after',1.06,1.65),(4.66,'protest',1.65,2.89),
          (6.47,'rewind',.59,0),(7.65,'strike',0,.047),(8.63,'reveal',0,.046),(12.9,'plant',-.23,-.001),
          (16.83,'line',0,.24),(19.27,'space',-.6,-.28),(20.52,'clean',-.28,0),(20.92,'clean',0,.63),(21.55,'step',.63,1.23),
          (22.64,'legal',1.23,1.56),(23.75,'timing',-.45,0),(25.62,'timing',0,.19),(26.94,'finish',.19,1.3),(28.33,'end',0,0)]
else:
    blue=player((1.52569,2.55,0));red=player((2.03,-7.2,0),pi,rival=True)
    partner=player((4.4,7.13,0));other=player((4.67,-7.17,0),pi,rival=True)
    partner.objects['Pip | kit'].data.materials[3].node_tree.nodes['Emission'].inputs[0].default_value=(.014,.69,.415,1)
    delivery=Shot(red,'serve',(0,-14,5.56),(25,0,0));impact=.8416;bounce=1.09952316
    pos,vel,spin,rot=delivery.outgoing.at(impact)
    rebound=Flight(pos,(.38,-.28*vel.y,vel.z*.69),spin*.32,rot)
    land=delivery.outgoing.at(bounce)[0]
    assert 0<land.x<3.048 and 2.134<land.y<6.706 and land.z<.038 and impact<bounce
    setup=nelson
    cuts=[(0,'sting',impact,impact+.134),(1.39,'boxes',-.54,-.12),(3.55,'kitchen',-.62,-.28),(4.9,'coach',-.28,-.02),
          (6.74,'load',-.52,0),(7.72,'flight',.415,impact),(9.12,'name',impact,impact+.31),
          (11.41,'side',impact-.105,impact),(13.36,'side',impact,impact+.32),(14.82,'court',.50,impact),
          (17.18,'focus',-.36,-.078),(18.78,'send',-.46,0),(19.59,'clear',0,1.004),(21.75,'land',1.004,bounce),
          (22.1,'land',bounce,bounce+.151),(22.96,'wrong',.81,bounce),(23.93,'theirs',.48,1.13),
          (24.83,'receiver',-.51,0),(26.71,'past',0,1.17),(29.42,'end',0,0)]

proof=mode=='proof';rows=[];samples=[];moves=set();s.frame_start=1;s.frame_end=round(cuts[-1][0]*fps)
for (start,j,begin,end),(stop,*_) in zip(cuts,cuts[1:]):
    a,b=round(start*fps),round(stop*fps);s.timeline_markers.new(j,frame=a+1)
    ids=sorted({a,(a+b)//2,b-1}) if proof else range(a,b)
    prior=None
    for i in ids:
        u=(i-a)/(b-a);t=begin+(end-begin)*u;f=i+1
        motion=setup(j,t,u,f)
        for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=f)
        cam.data.keyframe_insert(data_path='lens',frame=f)
        s.frame_set(f)
        state=tuple(cam.location)+tuple(cam.rotation_quaternion)+(cam.data.lens,)
        if prior and prior!=state:moves.add(j)
        prior=state
        row=dict(frame=f,cut=f if proof else a,shot=j,u=u,t=t,ball=screen(ball.location),feet=feet(blue),motion=motion)
        if name=='one-toe' and t==0:
            shoe=blue.objects['Climbing shoe.001'].evaluated_get(bpy.context.evaluated_depsgraph_get())
            sole=min(p.y for v in shoe.data.vertices if (p:=shoe.matrix_world@v.co).z<.003)
            assert (sole>6.705 if j in ('clean','timing') else 6.655<sole<6.705),(j,sole)
            print('Sole',j,sole,flush=True)
        if name=='nelson':
            if j=='sting' and i==0:
                kit=blue.objects['Pip | kit'].evaluated_get(bpy.context.evaluated_depsgraph_get())
                inv=kit.matrix_world.inverted()
                hit,p,_,_=kit.ray_cast(inv@pos,inv.to_3x3()@Y)
                assert hit and abs((kit.matrix_world@p-pos).length-RADIUS)<.004,(p,pos)
                print('Shirt',pos,'landing',land,flush=True)
            if j in ('boxes','court','wrong'):
                row['zones']=[[screen((x,y,.02)) for x,y in [(l,2.19),(r,2.19),(r,6.64),(l,6.64),(l,2.19)]] for l,r in [(.06,3),(3.096,6.036)]]
                row['target']=screen(land)
                if j=='court':row['route']=[screen(delivery.outgoing.at(.5+(t-.5)*k/24)[0]) for k in range(25)]
            if j=='flight':assert abs(row['ball'][0]-540)<48 and abs(row['ball'][1]-960)<92
        rows.append(row)
        if i==a:samples.append(i)
assert moves==({'reveal'} if name=='one-toe' else {'flight'}),moves
assert proof or len(rows)==s.frame_end
check_take(s,rows);print('Checked',len(rows),'frames; moving shot:',moves,flush=True)
s.frame_set(1);s.eevee.taa_render_samples=2 if proof else 5;s.render.resolution_percentage=30 if proof else 100
(out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
render_poses()
