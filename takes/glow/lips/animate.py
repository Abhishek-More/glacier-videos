import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
INK=paint('Face ink','0B0714');WHITE=paint('Face white','FFFFFF');PAPER=paint('Label','FFF6E8');GOLD=paint('Gold','F3C27A',.3,.16);LETTER=paint('Aubergine ink','2A1838')
face=pip.mount;said=lambda k,q:q-starts[k]  # Seconds since a word began.

# ---- Big lips laid on the head. Every part is drawn from (side, u, v): 1 or -1 for upper or lower, along the mouth, then inner to outer edge.
MID,WIDE,UP,LOW,PUFF=-.085,.076,.031,.038,.017
MOODS=dict(flat=(1,0,0,0),sad=(.95,-.021,0,0),smile=(1.06,.021,0,0),grin=(1.06,.024,.018,0),oh=(.66,0,.018,0),wobble=(1,-.007,0,.0042))  # width, corners up, open, wave
def on_lip(side,u,v,mood='flat',lift=0):
    w,c,g,wave=MOODS[mood];e=max(.012,1-abs(u)**2.6);z=MID+c*(u*u-.35)+wave*sin(10*u)-(side<0)*(g*(1-u*u)+.0016)
    z+=side*v*(UP*e**.75*(1-.24*exp(-(u/.15)**2)) if side>0 else LOW*e**.8);p=on_head(WIDE*w*u,z);return p*(1+(.0015+PUFF*e**.5*max(0,sin(pi*(.10+.80*v)))**.8+lift)/HEAD)
mouth=node('Lips',None,face,on_head(0,MID))
def laid(name,make,mat,ink=0,sink=.012,body=0):
    """One shape key per mood, and Gone sinks it out of sight. make(at) returns verts and faces."""
    at=lambda m,down=0:lambda s,u,v,l=0:on_lip(s,u,v,m,l-down)-mouth.location
    verts,faces=make(at('flat'));o=geom(name,verts,faces,mat,mouth,smooth=True);o.shape_key_add(name='Basis')
    for n,v in [(m,make(at(m))[0]) for m in MOODS if m!='flat']+[('Gone',make(at('flat',sink))[0])]:
        k=o.shape_key_add(name=n)
        for a,b in zip(k.data,v):a.co=b
    if body:mod=o.modifiers.new('Body','SOLIDIFY');mod.thickness=body
    return inked(o,ink) if ink else o
def lip(side):
    n,m=36,9
    def make(at):
        verts=[at(side,2*i/n-1,min(1,j/m) if j<=m else float(j==m+1),0 if j<=m else -.012) for i in range(n+1) for j in range(m+3)];c=m+3
        return verts,[(i*c+j,i*c+(j+1)%c,(i+1)*c+(j+1)%c,(i+1)*c+j) for i in range(n) for j in range(c)]+[tuple(range(c)),tuple(range(n*c,n*c+c))]
    return make
def strip(side0,v0,side1,share,lift):
    """Fills the open mouth from the upper lip down, share of the way to the lower one."""
    def make(at):
        verts=[]
        for i in range(25):u=1.9*i/24-.95;a,b=at(1,u,v0),at(-1,u,0);verts+=[a,a+(b-a)*share]
        out=(on_head(0,MID)).normalized()*lift;return [v+out for v in verts],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(24)]
    return make
def ribbons(lines,r,lift=.0004,flat=False):
    def make(at):
        verts,faces=[],[]
        for line in lines:
            c=[at(*p,lift) for p in line];k0=len(verts)
            for i,p in enumerate(c):
                run=(c[min(len(c)-1,i+1)]-c[max(0,i-1)]).normalized();out=V((0,-1,0)) if flat else (p+mouth.location).normalized();w=r*(.35+.65*sin(pi*(i+.5)/len(c)));s=run.cross(out).normalized()*w;verts+=[p+s,p+out*w*.5,p-s]
            faces+=[(k0+3*i+j,k0+3*i+j+1,k0+3*i+j+4,k0+3*i+j+3) for i in range(len(c)-1) for j in (0,1)]
        return verts,faces
    return make
def blots(spots,grow,lift):
    def make(at):
        verts,faces=[],[]
        for s,u,v,ru,rv,seed in spots:
            r=random.Random(seed);k=len(verts);n=11;rim=[(2*pi*j/n,r.uniform(.68,1.15)*grow) for j in range(n)];verts.append(at(s,u,v,lift))
            for ring in (.5,1):verts+=[at(s,max(-.97,min(.97,u+ru*w*ring*cos(a))),v+rv*w*ring*sin(a),lift) for a,w in rim]
            faces+=[(k,k+1+j,k+1+(j+1)%n) for j in range(n)]+[(k+1+j,k+1+n+j,k+1+n+(j+1)%n,k+1+(j+1)%n) for j in range(n)]
        return verts,faces
    return make
def curls(spots,high):
    """Paint chips held on by one edge."""
    def make(at):
        verts,faces=[],[]
        for s,u,v,ru,rv,seed in spots:
            r=random.Random(seed);k=len(verts);edge=[r.uniform(.75,1.2) for _ in range(5)];way=r.choice((-1,1))
            verts+=[at(s,u+ru*(i/2-1)*(1-.12*j),v+way*rv*edge[i]*(j/3-.2),.0006+high*(j/3)**2) for i in range(5) for j in range(4)]
            faces+=[(k+4*i+j,k+4*i+j+1,k+4*i+j+5,k+4*i+j+4) for i in range(4) for j in range(3)]
        return verts,faces
    return make
LIP=paint('Lip','D9828C',.42,.22);BARE=paint('Bare patch','F8E3D3');EDGE=paint('Crack line','8C3B4A');CHIP=paint('Lip chip','F3B7B2')
skin_parts=[laid('Upper lip',lip(1),LIP,.0042),laid('Lower lip',lip(-1),LIP,.0042),laid('Mouth line',strip(1,0,-1,1,.0022),INK),laid('Teeth',strip(1,0,-1,.46,.0030),WHITE)]
rng=random.Random(7);stages=[]
for k in range(3):  # The third set heals first.
    lines=[];spots=[];chips=[]
    for s in (1,-1):
        for u in [(-.80+.32*i+.107*k+rng.uniform(-.03,.03)) for i in range(5)]:
            a,b=rng.uniform(.03,.2),rng.uniform(.62,.95);lines.append([(s,u*(1+.10*j/4)+rng.uniform(-.022,.022),a+(b-a)*j/4) for j in range(5)])
            j=lines[-1][2];lines.append([j,(s,j[1]+.045,j[2]+.10),(s,j[1]+.085,j[2]+.08)])
        for u in ((-.52,.38),(-.12,.66),(-.74,.10))[k]:spots.append((s,u+rng.uniform(-.05,.05),rng.uniform(.42,.62),rng.uniform(.11,.16),rng.uniform(.20,.28),rng.random()))
    for s,u,v,ru,rv,seed in spots:chips.append((s,u+.10*(1 if seed>.5 else -1),v+.12,.085,.42,seed))
    stages.append([laid('Lip cracks',ribbons(lines,.0014),EDGE),laid('Patch edge',blots(spots,1.16,.0004),EDGE),laid('Bare patch',blots(spots,1,.0009),BARE),laid('Lip chips',curls(chips,.0095),CHIP,.0016,.016,.0007)])
shine=laid('Lip shine',blots([(-1,-.36,.44,.20,.13,.1),(-1,-.04,.42,.055,.10,.2),(1,.30,.52,.13,.13,.3)],1,.0008),WHITE)
solid('head',mouth)
tone=lambda h:V(rgb(h)[:3]);DULL,ANGRY,WELL=tone('D27F88'),tone('FA2A26'),tone('FF6F8A');LIT=LIP.node_tree.nodes['Principled BSDF'].inputs
def slide(o,f,name,v):k=o.data.shape_keys.key_blocks[name];k.value=v;k.keyframe_insert(data_path='value',frame=f)
def lips(f,mood='flat',dry=1.,red=0.,gloss=0.,swell=1.):
    """dry runs 1 to 0 as the cracks close, red is how irritated they are."""
    for o in [*skin_parts,shine,*sum(stages,[])]:
        for n in MOODS:
            if n!='flat':slide(o,f,n,float(n==mood))
    for k,parts in enumerate(stages):
        for o in parts:slide(o,f,'Gone',1-span(dry*3,k,k+1));o.scale=(float(dry*3>k),)*3;o.keyframe_insert(data_path='scale',frame=f)
    slide(shine,f,'Gone',1-gloss);key(shine,f,scale=float(gloss>.01));key(mouth,f,scale=swell);c=WELL.lerp(DULL,min(1,dry*1.1)).lerp(ANGRY,min(1,red))
    for n,v in (('Base Color',(*c,1)),('Emission Color',(*c,1)),('Emission Strength',.22+.25*red)):LIT[n].default_value=v;LIT[n].keyframe_insert(data_path='default_value',frame=f)
BIG=dict(hook=1.18,eleven=1.14,still=1.16,paint=1.16);puffy=[1.]  # The dry lips are drawn a little larger than life.
def spot(u,side=-1,mood='flat',gap=0.):bpy.context.view_layer.update();c=mouth.location;return face.matrix_world@((c+(on_lip(side,u,.5,mood)-c)*puffy[0])*(1+gap/HEAD))

# ---- Sparks.
def star(k,colors):
    ring=[((.0125 if j%2==0 else .0046)*sin(j*pi/4),(.0125 if j%2==0 else .0046)*cos(j*pi/4)) for j in range(8)];c=colors[k%len(colors)]
    return geom('Spark',[(x,y,z) for y in (-.002,.002) for x,z in ring],[tuple(range(8)),tuple(range(15,7,-1))]+[(j,j+8,(j+1)%8+8,(j+1)%8) for j in range(8)],paint('Spark '+c,c),None,ink=.0034)
fizz=Bits(lambda k:star(k,('FFE14D','FFF6D6','8FF0E4')),34);stings=Bits(lambda k:star(k,('FF4A2E','FFB02E')),34)
def sparks(f,t,rate,pool=fizz,power=1.,size=1.,life=.42,seed=3,mood='flat'):
    for k in range(int((t+life)*rate)+1):
        age=t-(k/rate-life);r=random.Random(97*k+seed);g=1 if k%2 else -1;up=k%4==0;u=g*r.uniform(0,.12) if up else g*r.uniform(.35,.90);v=V((u*.3 if up else g*r.uniform(.22,.55),-.24,r.uniform(.30,.55) if up else r.uniform(-.50,.10)))*power
        if 0<=age<life:pool.put(f,spot(u,1 if up else -1,mood,.022)+v*(1-exp(-4*age))/2.6,Q((0,1,0),(k%5-2)*4*age),size*r.uniform(.85,1.45)*min(1,age*16,(life-age)*8))
def peel(f,t,rate,seed=5):
    for k in range(int((t+.9)*rate)+1):
        age=t-(k/rate-.9);r=random.Random(31*k+seed)
        if 0<=age<.9:
            u=r.uniform(-.7,.7);flakes.put(f,clear(falling(spot(u,-1,'flat',.020),V((.12*u,-.30,.10)),age,5),.022),Q((1,.4*u,.3),5*age+k),1.0*min(1,(.9-age)*6))

# ---- Eleven used balms, a twelfth for his hand.
def stick(k,color,worn):
    root=node('Balm');shell=paint('Balm '+color,color,.35,.22);lathe('Barrel',[(.0175,0),(.0195,.003),(.0195,.066),(.0170,.068)],shell,root,ink=.0034);lathe('Base ring',[(.0202,.002),(.0202,.013)],WHITE,root)
    lathe('Wax',[(.0135,.060),(.0135,.080-worn),(.011,.088-worn),(.005,.092-worn)],paint('Wax','FFF3C9',.4,.35),root,ink=.0030)
    t=text('BALM',(0,-.0212,.040),.0185,WHITE if k%3!=2 else LETTER,root,0);t.rotation_quaternion=Q((0,1,0),-pi/2)@Q((1,0,0),pi/2);return solid(f'balm{k}',root)
HUES=('E2557B','2FB8A6','7C5BD0','F08A3C','3E8FE0','FFC93C');used=[stick(k,HUES[k%6],.010*(k%3)) for k in range(11)];held=stick(11,'2FB8A6',.004);TALL=.088
DOWN=Q((0,1,0),pi/2);SPOTS=[(-.205,-.545,0),(-.150,-.555,0),(-.095,-.545,0),(.095,-.545,0),(.150,-.555,0),(.205,-.545,0),(-.172,-.655,.35),(-.088,-.690,0),(.004,-.660,-.25),(.088,-.690,0),(.172,-.655,.45)];LYING={6,8,10}
def shelf(f,on=True,shift=lambda k:0,hop=lambda k:0):
    for k,(o,(x,y,a)) in enumerate(zip(used,SPOTS)):
        lie=k in LYING;at=V((x+shift(k)-(.045*cos(a) if lie else 0),y,COUNTER+.0006+(.0202 if lie else 0)+hop(k)));key(o,f,at if on else AWAY,Q(Z,a)@DOWN if lie else Q(Z,.12*sin(5*k)))
def swipe(f,u,mood='flat',side=-1,way=(-.62,-.62,-.48),off=.0):
    """His right glove runs a balm along the lips."""
    d=V(way).normalized();tip=spot(u,side,mood,.013+off);key(held,f,tip+d*TALL,(-d).to_track_quat('Z','Y'));pip.hand('R',f,tip+d*(TALL+GLOVE+.004),elbow=(-.60,-.20,tip.z-.38))

# ---- The tube with a label front and back.
def slab(name,rows,mat,root,ink=.0035,n=48):
    p=lambda a,r:r*(1 if a>0 else -1)*abs(a)**.45
    verts=[(p(cos(2*pi*k/n+.01),a),p(sin(2*pi*k/n+.01),b),z) for a,b,z in rows for k in range(n)];m=len(rows)
    return geom(name,verts,[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(m-1) for k in range(n)]+[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))],mat,root,ink=ink,smooth=True)
tube_=node('Tube');slab('Tube body',[(.056,.020,.030),(.066,.022,.036),(.070,.022,.190),(.071,.010,.212),(.071,.006,.230)],paint('Tube','35C2AE',.35,.25),tube_)
slab('Tube cap',[(.046,.018,0),(.048,.019,.004),(.048,.019,.030)],WHITE,tube_);back=node('Back',None,tube_);back.rotation_quaternion=Q(Z,pi);front=node('Front',None,tube_)
for side,m in ((front,paint('Tube label','FFE36B')),(back,PAPER)):box('Label',(0,-.0232,.114),(.124,.002,.150),m,side,.0005)
for w,z,s in (('LIP',.158,.050),('BALM',.112,.040),('SO TINGLY!',.066,.0205)):text(w,(0,-.0246,z),s,LETTER,front,0)
text('INGREDIENTS',(0,-.0246,.176),.0150,paint('Label grey','6B5876'),back,0);box('Rule',(0,-.0244,.1635),(.108,.0006,.002),LETTER,back)
strikes=[]
for w,z in (('MENTHOL',.141),('MINT',.106),('CINNAMON',.071)):
    text(w,(0,-.0246,z),.0235,LETTER,back,0);wide={'MENTHOL':.106,'MINT':.066,'CINNAMON':.118}[w];r=node('Strike',None,back,(-wide/2,-.0262,z));r.rotation_quaternion=Q((0,1,0),-.045);strikes.append(r)
    box('Strike ink',(wide/2,0,0),(wide+.004,.0010,.0078),INK,r,.0003);box('Strike red',(wide/2,-.0010,0),(wide,.0012,.0046),paint('Strike red','F2263C'),r,.0003)
solid('tube',tube_)

# ---- One very plain white jar.
plain=node('Plain jar');MILK=paint('Plain white','F6F4F2',.45,.42);lathe('Jar',[(.052,0),(.058,.005),(.058,.066),(.054,.071)],MILK,plain,ink=.0036)
for w,z,s in (('PETROLEUM',.043,.0152),('JELLY',.022,.0190)):
    t=text(w,(0,0,0),s,LETTER,None,0);bpy.context.view_layer.update();flat=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(t)
    for v in flat.vertices:x,y=v.co.x,v.co.y;v.co=(x*.98,-(.0595**2-x*x)**.5,z+y)
    node('Word',flat,plain)
lathe('Jelly',[(.050,.066),(.048,.0705),(.030,.0735),(.004,.0745)],paint('Jelly','FFFDF0',.12,.62),plain,ink=.0025);solid('jar',plain)
lid=node('Lid');lathe('Lid body',[(.0605,0),(.0620,.003),(.0620,.022),(.057,.027)],MILK,lid,ink=.0036);solid('lid',lid);SHUT=.0760  # Clears the jelly.
def jar_at(f,at=None,turn=None,cover=None):
    turn=turn or Q();key(plain,f,at if at is not None else AWAY,turn);key(lid,f,cover[0] if cover else at+turn@V((0,0,SHUT)) if at is not None else AWAY,cover[1] if cover else turn)

# ---- An alarm clock, a tear-off calendar and a painted board.
alarm=clock(AWAY);feet=paint('Coral','FF6F61')
for g in (-1,1):orb('Bell',(.085*g,-.018,.172),(.052,.034,.040),GOLD,alarm,ink=.006).rotation_quaternion=Q((0,1,0),.45*g);tube('Foot',[(.085*g,-.018,-.13),(.112*g,-.018,-.176)],.014,feet,alarm,ink=.005)
solid('alarm',alarm);SMALL=.50
cal=node('Calendar');box('Page',(0,0,.066),(.124,.014,.132),PAPER,cal,.004,.0040);box('Header',(0,-.0078,.112),(.119,.002,.034),paint('Calendar red','F2607F'),cal);text('DAY',(0,-.0092,.112),.027,WHITE,cal,0)
DAYS=(1,2,3,4,5,6,7,8,9,10,11,12,13,14);days=[text(str(k),(0,-.0086,.049),.084,LETTER,cal,0) for k in DAYS]
for x in (-.036,.036):tube('Ring',[(x,.010*cos(a),.132+.012*sin(a)) for a in [2*pi*k/20 for k in range(20)]],.0032,GOLD,cal,closed=True,ink=.0018)
solid('calendar',cal)
board=node('Old paint');box('Plank',(0,0,.100),(.135,.020,.200),paint('Bare wood','C99763',.7,.25),board,.002,.0040);box('Paint',(0,-.0104,.100),(.131,.0024,.196),paint('Old pink','D27F88',.6,.25),board,.001)
flatly=lambda s,x,z,l=0:V((x,-.0118-l,z))
r=random.Random(5);wood=[(0,x,z,a,b,r.random()) for x,z,a,b in ((-.036,.155,.022,.026),(.030,.120,.026,.021),(-.022,.070,.028,.022),(.038,.040,.017,.022),(.040,.176,.016,.013))]
lines=[[(0,x+.010*sin(3*j+x*90),z+h*j/5) for j in range(6)] for x,z,h in ((-.052,.01,.09),(-.012,.09,.10),(.012,.01,.07),(.052,.06,.09),(.012,.13,.06),(-.055,.10,.05))]+[[(0,x+w*j/5,z+.006*sin(2.2*j+z*70)) for j in range(6)] for x,z,w in ((-.06,.108,.05),(.0,.088,.06),(-.03,.034,.06),(-.01,.182,.05))]
for n,make,m,ink in (('Board cracks',ribbons(lines,.0014,flat=True),EDGE,0),('Board edge',blots(wood,1.16,.0004),EDGE,0),('Board wood',blots(wood,1,.0009),paint('Wood spot','A9713F'),0),('Board chips',curls([(0,x+.012,z+.008,.012,.024,s) for _,x,z,a,b,s in wood],.014),CHIP,.0018)):
    v,f_=make(flatly);o=geom(n,v,f_,m,board,smooth=True)
    if ink:o.modifiers.new('Body','SOLIDIFY').thickness=.0008;inked(o,ink)
solid('board',board)
lamps=[(o.data,o.data.energy,o.name.startswith('Moon')) for o in bpy.data.objects if o.type=='LIGHT']
def dim(f,night):
    for d,e,moon in lamps:d.energy=e*(1+1.8*night if moon else 1-.72*night);d.keyframe_insert(data_path='energy',frame=f)
    k=bpy.context.scene.world.node_tree.nodes['Background'].inputs[1];k.default_value=1-.45*night;k.keyframe_insert(data_path='default_value',frame=f)
show(wall,1,False)
hop=lambda t,h=.03,d=.22:h*max(0,4*span(t,0,d)*(1-span(t,0,d)))
def props(f,tube=None,cal_=None,day=1,boards=None,tick=None,cross=(0,0,0)):
    key(tube_,f,*(tube or (AWAY,Q())));key(cal,f,*(cal_ or (AWAY,Q())));key(board,f,*(boards or (AWAY,Q())));key(alarm,f,tick or AWAY,scale=SMALL)
    for d,o in zip(DAYS,days):key(o,f,scale=float(d==day))
    for o,v in zip(strikes,cross):key(o,f,scale=(max(.001,v),1,1) if v>0 else 0)
def fists(f,q,x=.300,y=-.47):
    for k,g in(('L',1),('R',-1)):pip.hand(k,f,(g*x,y,COUNTER+GLOVE+.004+.010*max(0,sin(7*q+g))),elbow=(g*.62,-.05,1.30))
def dab(f,k,near,mood='flat',u=0):
    """near 1 is a glove against the lips."""
    g=1 if k=='L' else -1;out=pip.touch(.030*g,-.110,.030);away=V((g*.235,-.30,out.z-.10));pip.hand(k,f,away.lerp(out,near),elbow=(g*.60,-.12,out.z-.45))
GIVE=COUNTER+.0006
def pose(j,t,u,f,q):
    p=pip;pts={};b=sin(2.1*q);use=dict();balms=dict(on=False);stand=lambda lean=.02,**k:p.stand(f,q,lean=lean,**k);crouch=lambda low=.43,lean=.08:p.stand(f,q,lean=lean,low=low);jarred={};hold=False;puffy[0]=BIG.get(j,1.);L=dict(swell=puffy[0])
    pace=(8*60+720*ease((q-starts[55])/(starts[63]-starts[55]-.08))) if q>=starts[55] else 9*60+q
    if q>=starts[63]:pace=22*60+30+5*(q-starts[63])
    if q>=starts[67]:pace=9*60+20+q
    set_clock(dial,f,pace);set_clock(alarm,f,pace);dim(f,float(j=='bed'))
    def face_(mood,**k):p.face(f,q,mouth='none',**k);L['mood']=mood
    if j=='hook':
        w=sin(13*t+.6);m=crouch(.50);p.look(f,.05*sin(6.5*t),-.12,.05*sin(6.5*t));hold=True;face_('flat',brow=.6,glance=(.0,-.008),blush=0);swipe(f,.55*w);p.hand('L',f,(.30,-.47,COUNTER+GLOVE+.004+.01*max(0,sin(9*q))),elbow=(.62,-.05,1.30))
        balms=dict(hop=lambda k:.004*max(0,sin(15*q+1.9*k)));peel(f,t,5)
    elif j=='eleven':
        m=crouch(.48);p.look(f,-.30+.60*u,.03,.04*sin(9*t));fists(f,q,.325);face_('sad',brow=.9,glance=(-.012+.024*u,-.014),blush=0,wide=1.05);T=(starts[8]-starts[5])/11.5
        balms=dict(hop=lambda k:hop(t-T*ORDER.index(k),.040,.20));pts['count']=V((.272,0,1.29))
    elif j=='still':
        m=stand(.04);p.look(f,.20*sin(3.4*t+.4),-.12,.05*sin(3*t));p.hand('L',f);p.hand('R',f);face_('wobble' if t>.35 else 'flat',brow=.9,glance=(.004,-.012),blush=0);peel(f,t,9)
    elif j=='paint':
        e=ease(t/.22);m=stand(.02);p.look(f,-.05,-.06,-.06+.03*b);h=p.hand('L',f,(.205,-.30,1.500+.09*e-.09+.006*sin(6*t)),elbow=(.60,-.12,1.15));p.hand('R',f)
        face_('sad',brow=.8,glance=(.016*ease((t-.25)*6),-.010),blush=0,wide=1.04);use['boards']=(h+Z*(GLOVE+.006),Q((0,1,0),.05+.05*sin(5*t)));peel(f,t,5)
    elif j=='tingle':
        w=sin(12*t-1.2);m=stand();p.look(f,.04*b,-.12,.04*sin(6*t));hold=True;face_('flat',eyes='open',brow=.3,wide=1.10,glance=(0,-.006),blush=.8);swipe(f,.60*w);p.hand('L',f);sparks(f,t,34,size=1.15);L['red']=.12
    elif j=='proud':
        e=ease(t/.25);m=stand(-.05*e);p.look(f,.10*sin(4*t),-.14*e,.07*sin(5*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,p.idle[k].lerp(V((g*.235,-.16,1.13+.008*sin(8*t))),e),elbow=(g*.70,.05,1.22))
        face_('grin',eyes='happy' if t>.18 else 'open',brow=-.2,blush=1.1);sparks(f,t,26,size=1.2,mood='grin');L['red']=.22
    elif j=='isnt':
        e=ease((t-.14)*8);m=stand(.02);p.look(f,.10*sin(9*t)*(1-e),-.04,.05*sin(5*t));p.hand('L',f);p.hand('R',f);face_('smile' if t<.16 else 'oh' if t<.40 else 'wobble',brow=.95*e,wide=1+.16*e,glance=(0,-.010*e),blush=0);L['red']=.30+.20*e;sparks(f,t,30,stings if t>.3 else fizz,size=1.1)
    elif j=='sting':
        g=.5+.5*sin(24*t);m=stand(.02);p.look(f,-.04+.012*sin(33*t),-.10,.04*sin(5*t));p.hand('L',f);p.hand('R',f);face_('wobble',brow=1,wide=1.08,glance=(0,-.010),blush=0);L.update(red=.42+.28*u,swell=1+.03*g);sparks(f,t,40,stings,.85,1.05)
    elif j=='irritate':
        g=.5+.5*sin(17*t);m=stand(.02);p.look(f,.08*sin(8*t),-.06,.09*sin(6*t));face_('sad',eyes='shut' if .25<t<.95 else 'open',brow=1,blush=0);L.update(red=.78+.22*ease(t*2),swell=1.04+.10*ease(t*2)+.05*g)
        for k,gg in(('L',1),('R',-1)):p.hand(k,f,(gg*(.250+.010*g),-.24,1.500+.020*sin(20*t+gg)),elbow=(gg*.62,-.10,1.10))
        sparks(f,t,34,stings,1.15,1.25)
    elif j=='read':
        e=ease((t-.16)/.42);m=stand(.05);p.look(f,.20,.02+.05*e,.05*sin(4*t));h=p.hand('L',f,(.165,-.36,1.330+.008*sin(5*t)),elbow=(.62,-.10,1.05));p.hand('R',f)
        face_('flat',brow=-.8,wide=.80,glance=(.012,-.014),blush=0);use['tube']=(h+Z*(GLOVE+.005),Q(Z,pi*e)@Q((0,1,0),.03*sin(6*t)));L['red']=.55
    elif j=='chapped':
        w=9*t;m=stand(.02);p.look(f,-.16+.05*sin(3*t),-.12,-.05);p.hand('L',f);p.hand('R',f,p.touch(-.100+.006*sin(w),-.128,.022+.010*(1+sin(w))),elbow=(-.60,-.20,1.15));face_('sad',brow=1,glance=(-.008,-.014),blush=0);L['red']=.40;peel(f,t,8)
    elif j=='skip':
        m=crouch(.38,.04);c=[ease(said(k,q)/.20) for k in (43,44,46)];n=sum(v>.5 for v in c);p.look(f,.0,.24-.03*n,.05*sin(3*t)+.03*n);fists(f,q,.285);face_('flat' if n==0 else 'oh' if n==1 else 'smile' if n==3 else 'flat',brow=-.5+.3*n,glance=(0,-.014),blush=.0);L['red']=.32
        jolt=sum(exp(-9*max(0,said(k,q)))*(said(k,q)>0) for k in (43,44,46));use.update(tube=(V((0,-.64,GIVE+.002)),Q(Z,pi+.05*sin(3.1*t)+.05*jolt*sin(40*t))),cross=c)
    elif j=='boring':
        e=ease((t-.02)/.42);m=crouch(.49,.04);p.look(f,.02*sin(3*t),.10,.06*ease((t-.5)*3)+.02*sin(3*t));fists(f,q);face_('flat',brow=-.25,wide=.72,glance=(0,-.014),blush=0);balms=dict(shift=lambda k:(1 if SPOTS[k][0]>0 else -1)*(.02+.40*e));jarred=dict(at=V((0,-.57,GIVE+hop(t-.02,.030,.24))),turn=Q((0,1,0),.05*sin(26*t)*exp(-5*t)));L['red']=.26
    elif j=='jar':
        go=ease((said(53,q)+.02)/.45);m=crouch(.46,.03);p.look(f,-.05*go,.12,.03*b);at=V((0,-.56,GIVE));sway=Q(Z,.10*sin(2.3*t));cover=at+V((-.100*go,-.0*go,SHUT+.070*sin(pi*min(1,go*.62))+.012*sin(6*t)*go));tilt=Q((0,1,0),-.25*go)
        p.hand('R',f,cover+V((-.066,.112,.020)),elbow=(-.62,-.06,1.30));p.hand('L',f,(.300,-.47,COUNTER+GLOVE+.004+.01*max(0,sin(7*q))),elbow=(.62,-.05,1.30));face_('flat',brow=.2,glance=(0,-.014),blush=0);jarred=dict(at=at,turn=sway,cover=(cover,tilt@sway));L['red']=.24
    elif j=='day':
        T=(starts[63]-starts[55])/3;a=(t/T)%1;near=ease(a/.30)*(1-ease((a-.58)/.34));n=int(t/T);m=crouch(.40,.05);p.look(f,.03*sin(3*t),-.06,.05*sin(2*pi*t/T));dab(f,'R',near);p.hand('L',f,(.335,-.45,COUNTER+GLOVE+.004+.006*max(0,sin(9*q))),elbow=(.66,-.05,1.30))
        face_('flat',eyes='shut' if near>.7 else 'open',brow=.2,glance=(.008,-.006),blush=.4);use['tick']=V((.128,-.575,COUNTER+.0965+.003*abs(sin(20*q))));jarred=dict(at=V((-.115,-.57,GIVE)),cover=(V((-.195,-.452,COUNTER+.0015)),Q()));L.update(red=.20-.03*n,dry=.96,gloss=min(1,.4*(n+near)))
    elif j=='bed':
        near=ease((t-.10)/.24)*(1-ease((t-.62)/.30));doze=ease((t-.80)/.35);m=crouch(.40+.012*doze,.05);p.look(f,-.03,-.05+.16*doze,.10*doze+.03*sin(3*t));dab(f,'R',near);p.hand('L',f,(.335,-.45,COUNTER+GLOVE+.004),elbow=(.66,-.05,1.30))
        face_('smile' if t>.70 else 'flat',eyes='shut' if t>.30 else 'open',brow=.2,blush=.6);use['tick']=V((.128,-.575,COUNTER+.0965+.0005*sin(20*q)));jarred=dict(at=V((-.115,-.57,GIVE)),cover=(V((-.195,-.452,COUNTER+.0015)),Q()));L.update(red=.12,dry=.92,gloss=1)
    elif j in('notingle','fun','heal'):
        day={'notingle':min(4,2+int(t/.38)),'fun':min(8,5+int(t/.33)),'heal':min(14,9+int(t/.10))}[j];turn=Q((0,1,0),.03*sin(9*q));use.update(cal_=(V((.130,-.575,GIVE+.004)),turn),day=day);jarred=dict(at=V((-.125,-.57,GIVE)))
        L.update(dry={'notingle':.80,'fun':.56-.16*u,'heal':.36*(1-ease(u*1.1))}[j],gloss=.8,red={'notingle':.06,'fun':0,'heal':0}[j])
        if j=='notingle':m=crouch(.40,.05);p.look(f,.16*sin(4*t),-.06,.10*sin(3*t));fists(f,q);face_('flat',brow=.7,wide=1.12,glance=(.012*sin(6*t),-.016),blush=.3)
        elif j=='fun':
            m=crouch(.43,.07);p.look(f,-.24,.06,.16+.02*sin(3*t));p.hand('L',f,p.touch(.148,-.090,.002),elbow=(.50,-.40,1.02));p.hand('R',f,(-.325,-.47,COUNTER+GLOVE+.004+.022*max(0,sin(16*q))),elbow=(-.62,-.05,1.30));face_('flat',brow=-.3,wide=.62,glance=(-.014,-.012),blush=.3)
        else:m=crouch(.40,.05);p.look(f,.06*sin(3*t),-.07,.06*sin(4*t));fists(f,q);face_('flat' if t<.38 else 'smile',brow=.4,wide=1.06,glance=(0,-.010),blush=.5+.5*u)
    elif j=='calm':
        m=stand(-.02);p.look(f,.12*sin(2.6*t),-.10,.08*sin(3.4*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,(g*.150,-.27,1.400+.010*sin(4*t)),elbow=(g*.60,-.10,1.12))
        face_('smile',eyes='happy' if t>.22 else 'open',blush=1.1);L.update(dry=0,gloss=1)
        for n,x,z in(('a',.135,-.030),('b',-.128,-.105),('c',.108,-.140)):pts[n]=face.matrix_world@on_head(x,z,.01)
    else:
        up=ease(t/.22);w=sin(11*t)*up;m=stand();p.look(f,.03,-.02,.07*sin(5.5*t));p.hand('R',f,p.idle['R'].lerp(V((-.285+.035*w,-.20,1.60+.008*abs(w))),up));h=p.hand('L',f,(.215,-.27,1.36+.006*b))
        face_('smile' if t<.35 else 'grin',eyes='open' if t<.55 else 'happy',blush=1.12,wide=1.05);L.update(dry=0,gloss=1);jarred=dict(at=h+Z*(GLOVE+.006),turn=Q((0,1,0),.05*w))
    if not hold:key(held,f,AWAY,Q())
    shelf(f,**balms);jar_at(f,**jarred);props(f,**use);lips(f,**L);fizz.done(f);stings.done(f);return m,pts
ORDER=[6,0,1,7,2,8,3,9,4,10,5]
YEL,ICE,BAD,PEACH='#ffe183','#8fe9e0','#ff7b7b','#ffb59e'
row=((0,-1.60,1.34),(0,0,.985),50);face_on=((.03,-1.40,1.665),(.03,0,1.655),58);near=((.045,-1.75,1.68),(.045,0,1.620),54);mid=((.02,-2.35,1.62),(.02,0,1.45),50);macro=((0,-1.12,1.625),(0,0,1.615),60);desk=((0,-1.72,1.37),(0,0,1.052),50)
shots=[(0,'hook','WHY SO CRACKED?',BAD,*row),(5,'eleven','11 TIMES TODAY',YEL,(0,-1.62,1.36),(0,0,1.005),46),(8,'still','STILL DRY',BAD,*face_on),(12,'paint','LIKE OLD PAINT',PEACH,(.075,-1.66,1.68),(.075,0,1.625),54),
 (16,'tingle','IT TINGLES',YEL,*near),(19,'proud','IT WORKS?',ICE,(.02,-1.95,1.64),(.02,0,1.52),52),(24,'isnt','NOPE',BAD,*face_on),(26,'sting','NOT A GOOD SIGN',BAD,*macro),(30,'irritate','IRRITATED',BAD,*near),
 (33,'read','READ THE LABEL',YEL,(.085,-1.62,1.66),(.085,0,1.570),52),(37,'chapped','CHAPPED LIPS?',PEACH,(-.30,-1.38,1.665),(-.03,0,1.640),58),(42,'skip','SKIP THESE',BAD,(0,-1.62,1.32),(0,0,1.088),50),
 (47,'boring','BORING IS GOOD',ICE,*row),(50,'jar','PLAIN JELLY',ICE,(0,-1.62,1.36),(0,0,1.016),54),(55,'day','A FEW TIMES A DAY',YEL,*desk),(63,'bed','AND AT BEDTIME',PEACH,*desk),
 (67,'notingle','NO TINGLE',ICE,*desk),(70,'fun','NO FUN',YEL,*desk),(75,'heal','DAYS LATER',PEACH,*desk),(78,'calm','ALL CALM',ICE,*face_on),(81,'follow','FOLLOW FOR MORE',PEACH,*mid)]
shoot(shots,('sting',lambda e,a,u:(e.lerp(V((0,-1.00,1.622)),ease(u)),a)),pose)
