import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from paths import dots,put
import bmesh,pickleball
# Your left is +X, and it is screen left whenever the camera is behind you. Your partner plays on your left.
# Your partner's wide reach is a drop met far outside the front shoe. Nobody else plays a drop in this take.
pickleball._STROKES['drop']=((.80,-.36,.80),2.02,.26,.19,.55,.20,.26)
from pickleball import _swing
HOME=V((1.9,3.0,0));WIDE=V((5.2,3.0,0));FOE=V((4.3,-5.6,0));FOE2=V((1.7,-5.6,0));ROPE=2.6
you=add(HOME,you=True);mate=add(WIDE,rgb=GREEN);foe=add(FOE,pi,True);foe2=add(FOE2,pi,True,AMBER)
# Rally one: a ball out wide, your partner's reach, then the drive through the middle. The clock is time since that drive.
TI=.95;wide=aimed(foe2.contact('drive'),mate.contact('drop'),TI);TR=1.05;reach=hit(mate,'drop',foe.contact('drive'),TR,incoming=wide,arrival=TI)
TH=.80;thru=aimed(foe.contact('drive'),(3.4,5.15,RADIUS),TH);TP=next(k/480 for k in range(1,600) if thru.at(k/480)[0].y>3.0)
# Rally two: you both shuffle left for one ball, then back for a lob. The clock is time since their shot.
SET=[V((1.45,2.75,0)),V((1.45+ROPE,2.75,0))];LEFT=V((1.1,0,0));BACK=V((0,1.1,0));NEAR=[p+LEFT for p in SET]
TB=1.15;sent=aimed((4.0,2.3,1.0),foe.contact('drive'),TB)
mate.origin=NEAR[1].copy();TS=1.25;pull=aimed(foe.contact('drive'),mate.contact('volley'),TS);TL=2.0;lob=aimed(foe.contact('drive'),(3.9,6.2,RADIUS),TL)
# Rally three: they try the sharp angle and miss wide. The clock is time since that try.
OFF=V((4.95,-4.4,0));foe.origin=OFF.copy();TO=1.0;away=aimed(mate.contact('volley'),foe.contact('drive'),TO)
TA=.86;sharp=aimed(foe.contact('drive'),(-.42,4.2,RADIUS),TA);inside=aimed(foe.contact('drive'),(.52,4.0,RADIUS),TA)
foe.origin=FOE.copy()
# Rally four: your own shot, a look, then the slide. The clock is time since your shot.
APART=V((1.65,3.0,0));FAR=V((5.2,3.0,0));GAIN=V((FAR.x-ROPE-APART.x,0,0));you.origin=APART.copy();TF=.9;feed=aimed(foe.contact('drive'),you.contact('drive'),TF);TD=1.5;mine=hit(you,'drive',foe2.contact('drive'),TD,incoming=feed,arrival=TF)
print('info arm',mate.arm,'pace',reach.pace,mine.pace,'middle',TP,tuple(thru.at(TP)[0]),'wide contact',tuple(mate.contact('drop')),flush=True)
SUN=(1,.80,.20)
gap=zone(2.32,4.86,2.16,6.65,RED);strip=zone(.06,1.02,.06,6.65,(.62,.33,.02));held=zone(1.22,6.04,2.16,6.65,LIME)
angle=dots(inside,.05,TA-.02,SUN,.075,.36)

def paint(name,rgb):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*rgb,1)
    m.node_tree.links.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0]);return m
CORD=[paint('Rope light',(.95,.66,.27)),paint('Rope dark',(.45,.22,.05))]
def tube(name,centre,n,r,closed=False,parent=None):
    """A twisted two-tone cord along centre(0..1)."""
    bm=bmesh.new();rings=[]
    for i in range(n if closed else n+1):
        a,b=(V(centre((i+d)/n)) for d in (-.01,.01));x=(b-a).normalized();y=Z.cross(x).normalized();z=x.cross(y);c=V(centre(i/n))
        rings.append([bm.verts.new(c+r*(cos(k*pi/4)*y+sin(k*pi/4)*z)) for k in range(8)])
    for i in range(n):
        for k in range(8):
            q=bm.faces.new([rings[i][k],rings[(i+1)%len(rings)][k],rings[(i+1)%len(rings)][(k+1)%8],rings[i][(k+1)%8]]);q.material_index=((i+k)%8)//5
    mesh=bpy.data.meshes.new(name);bm.to_mesh(mesh);bm.free()
    for m in CORD:mesh.materials.append(m)
    o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o);o.parent=parent;o.rotation_mode='QUATERNION';return o
rope=tube('Rope',lambda a:(a,0,-.26*4*a*(1-a)),96,.021)
BELT=.115;belts=[tube('Belt',lambda a:(.158*cos(2*pi*a),.118*sin(2*pi*a),0),64,.019,True,p.objects['Hips']) for p in (you,mate)]
def tie(on,f):
    """Waist to waist: from your left hip to your partner's right hip."""
    for o in belts:o.location.z=BELT if on else -9;o.keyframe_insert(data_path='location',index=2,frame=f)
    bpy.context.view_layer.update();a=you.objects['Hips'].matrix_world@V((.17,0,BELT));b=mate.objects['Hips'].matrix_world@V((-.17,0,BELT));d=b-a
    key(rope,f,a if on else V((0,0,-9)),d.to_track_quat('X','Z'));rope.scale=(d.length,1,1);rope.keyframe_insert(data_path='scale',frame=f);return a,b

FACES=[next(o for o in p.head[0].children if o.name.startswith('Face')) for p in (you,mate)]
SMILES=[tube('Smile',lambda a:(-.036+.072*a,-.177+.006*(2*a-1)**2,-.052-.018*4*a*(1-a)),16,.0042,False,o) for o in FACES]
for o in SMILES:
    o.data.materials.clear();o.data.materials.append(bpy.data.materials['Graphite'])
    for q in o.data.polygons:q.material_index=0
def mood(f,kind):
    """worried tips the brows up in the middle, pleased lifts them and smiles."""
    for face,smile in zip(FACES,SMILES):
        for o in face.children:
            if o.name.startswith('Brow'):
                o.rotation_euler.y=(.45 if o.location.x>0 else -.45)*(kind=='worried');o.location.z=.018+dict(worried=.014,pleased=.010).get(kind,0)
                o.keyframe_insert(data_path='rotation_euler',frame=f);o.keyframe_insert(data_path='location',frame=f)
            if o.name.startswith('Mouth'):o.scale=(.025,.009,.006) if kind!='pleased' else (1e-4,)*3;o.keyframe_insert(data_path='scale',frame=f)
        smile.location.z=0 if kind=='pleased' else -9;smile.keyframe_insert(data_path='location',index=2,frame=f)
def lunge(f,t,done=False):
    """One long step out to the left, paddle at full stretch. done holds the wide stance after the shot."""
    q=f/fps*2.7+1.9;b=sin(q);c=cos(1.6*q);on=1 if done else ease((t+.52)/.40);step=1 if done else ease((t+.50)/.30)
    foot=STAND[0].lerp(V((.64,-.12,0)),step)+Z*(.08*sin(pi*step) if 0<step<1 else 0);hips=V((.27*on+.03*b*done,-.02*on+.012*c*done,.80-(.10 if done else .15)*on+.012*c))
    free=hips+V((-.42+.02*b,-.06,.36+.02*c))
    if done:grip,rot=hips+V((.30,-.36,.18+.02*c)),Q(Y,.95+.06*b)
    else:grip,rot=_swing('drop',t,reach.pace);free=OFF_HAND.lerp(free,on)
    return mate._bake(f,[foot,STAND[1]],hips,.10*on,.16+(.10 if done else .20)*on,grip,rot,free,.06*b,'ready' if done else 'drop',t,ball.location)
def both(f,t,delta,t0,n,duration):
    return [shuffle(p,t-t0,f,delta,n,duration) for p in (you,mate)]
RALLY1={'wide','reach','stayed','gap','next','through'};TIED={'rope','tied','left','youleft','back','youback','end'};SIDE={'leaves','open','harder','team'}
def motion(j,t,f,u,q):
    m={};foe.origin=(OFF if j in SIDE else FOE).copy();foe2.origin=(V((2.3,-4.9,0)) if j in SIDE else FOE2).copy()
    a,b=(HOME,WIDE) if j in RALLY1 else SET if j in('rope','tied','left','youleft') else NEAR if j in SIDE|{'back','youback'} else (APART+GAIN,FAR) if j=='end' else (APART,FAR)
    you.origin,mate.origin=a.copy(),b.copy()
    mood(f,'worried' if j=='stayed' else 'pleased' if j in('tied','end') else '')
    show(gap,j in('wide','gap','next','through'),f);show(strip,j in('leaves','open','harder','team'),f);show(held,j=='harder',f);put(angle,j=='harder',f)
    if j=='reach':flight=(wide,TI+t) if t<0 else (reach.outgoing,t)
    elif j in('stayed','gap'):flight=(reach.outgoing,t)
    elif j in('wide','next','through'):flight=(reach.outgoing,TR+t) if t<0 else (thru,t)
    elif j in('rope','tied','end'):flight=(sent,t)
    elif j in('left','youleft'):flight=(pull,t)
    elif j in('back','youback'):flight=(lob,t)
    elif j in SIDE:flight=(away,TO+t) if t<0 else (sharp,t)
    else:flight=(feed,TF+t) if t<0 else (mine.outgoing,t)
    path=flight[0].bake(ball,flight[1],f)
    if j in RALLY1:m.update([lunge(f,t,j!='reach')])
    if j in('next','team','wide','through') and t<.6:m.update([foe.stroke('drive',t,f,watch=ball.location,pace=1.5)])
    if j=='stayed':m.update([stand(you,f,t)]);look(you,f,(1.5,-2.5,1.1),head(mate),.75*ease((u-.55)*3))
    elif j in('left','youleft'):m.update(both(f,t,LEFT,.06,2,1.04))
    elif j in('back','youback'):m.update(both(f,t,BACK,.10,2,1.15))
    elif j=='tied':
        for p,o in ((you,mate),(mate,you)):m.update([stand(p,f,t)]);look(p,f,ball.location,head(o),ease((u-.15)*4)*(1-ease((u-.72)*4)))
    elif j=='after':m.update([you.stroke('drive',t,f,watch=ball.location,pace=mine.pace)])
    elif j=='check':m.update([stand(you,f,t)]);look(you,f,ball.location,head(mate),ease((u-.10)*2.2))
    elif j=='partner':m.update([stand(you,f,t)]);look(you,f,head(mate))
    elif j=='close':m.update([shuffle(you,t-.62,f,GAIN,2,.78)]);look(you,f,head(mate),ball.location,ease((u-.5)*4))
    elif j=='end':
        eye=V(camera(j,t,u)[0])
        for p,o in ((you,mate),(mate,you)):m.update([stand(p,f,t)]);look(p,f,head(o),ball.location,ease((u-.45)*4))
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    tie(j in TIED,f)
    if flight[1]<=0:flight=(None,0)
    return m,path,*flight
def camera(j,t,u):
    if j=='wide':return (3.62,8.7,1.75),(3.62,3.0,.62),24
    if j=='reach':return (4.3,-.7,1.35),(5.62,3.0,.82),31
    if j=='stayed':return (-1.1,.6,1.65),(3.0,3.15,.72),27
    if j=='gap':return (3.6,9.6,5.4),(3.6,2.5,.0),27
    if j=='next':return (3.75,-9.9,2.3),(4.15,0,.75),28
    if j=='through':return (3.6,9.7,3.1),(3.6,3.3,.10),26
    if j=='rope':return V((1.45,2.75,0))+V((.55,-3.1,1.25)),V((1.45,2.75,0))+V((.46,0,.86)),32
    if j=='tied':  # The only moving camera: it eases in along the rope.
        e=ease(u);return V((2.86,-2.9,1.65)).lerp(V((2.86,-2.45,1.5)),e),V((2.86,2.75,.80)),28
    if j=='left':return (3.4,8.9,2.5),(3.4,2.75,.62),26
    if j=='youleft':return (3.4,3.6,8.6),(3.4,3.55,0),36
    if j=='back':return (3.85,9.8,2.9),(3.85,3.0,.50),29
    if j=='youback':return (3.85,3.7,8.6),(3.85,3.65,0),34
    if j=='leaves':return (3.0,10.6,6.2),(3.0,2.5,0),28
    if j=='open':return (1.5,9.2,2.0),(1.72,2.0,.45),28
    if j=='harder':return (3.05,12.0,9.6),(3.05,.1,0),30
    if j=='team':return (1.0,9.4,2.7),(.8,2.2,.25),26
    if j=='after':return APART+V((.9,-3.2,1.3)),APART+V((.12,0,.95)),32
    if j=='check':return APART+V((.75,-2.5,1.4)),APART+V((.10,0,1.14)),36
    if j=='partner':return (.05,5.5,1.85),(3.8,2.2,.80),24
    if j=='close':return (3.5,9.0,2.7),(3.5,3.0,.58),27
    return (4.0,-2.45,1.5),(4.0,3.0,.80),29
def marks(j,t,u):
    hip=lambda p,x:(lambda o:V((o.x+x,o.y,0)))(p.objects['Hips'].matrix_world.translation)
    if j=='gap':return dict(gap=[(4.86,3.0,0),(2.32,3.0,0)])
    if j in('left','youleft'):return dict(mate=[SET[1]+V((.1,.62,0)),SET[1]+LEFT+V((.1,.62,0))],you=[SET[0]+V((.1,.62,0)),SET[0]+LEFT+V((.1,.62,0))])
    if j in('back','youback'):return dict(mate=[NEAR[1]+V((.62,0,0)),NEAR[1]+BACK+V((.62,0,0))],you=[NEAR[0]+V((-.74,0,0)),NEAR[0]+BACK+V((-.74,0,0))])
    if j=='harder':return dict(strip=[(.20,1.35,0)],held=[(3.75,4.25,0)])
    if j=='team':return dict(out=[(-.42,4.2,0)])
    if j=='close':return dict(space=[hip(mate,-.36)+V((0,.35,0)),hip(you,.36)+V((0,.35,0))])
    return {}
shots=[(0,'wide',TP+.11,TP+.20),(4,'reach',-.36,.10,[0]),(8,'stayed',.25,.60),(14,'gap',.62,.95),(21,'next',-.10,.10,[0]),(25,'through',TP-.12,TH+.16,[TH]),
 (29,'rope',.05,.25),(33,'tied',.30,.75),(39,'left',.02,.58),(43,'youleft',.58,1.16),(46,'back',.05,.70),(50,'youback',.70,1.32),
 (53,'leaves',-.95,-.70),(57,'open',-.66,-.42),(59,'harder',-.40,-.16),(65,'team',-.10,TA+.14,[0,TA]),
 (69,'after',-.30,.16,[0]),(72,'check',.18,.40),(75,'partner',.42,.60),(77,'close',.60,1.48),(81,'end',.30,.62)]
shoot(shots,motion,camera,marks)
