import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
INK,WHITE,LETTER=paint('Face ink','0B0714'),paint('Face white','FFFFFF'),paint('Aubergine ink','2A1838');PAPER=paint('Label','FFF6E8');GOLD=paint('Gold','F3C27A',.3,.16)
face=pip.mount;X=V((1,0,0));said=lambda k,q:q-starts[k];world=lambda p:face.matrix_world@V(p);tone=lambda h:V(rgb(h)[:3])  # said: seconds since a word began.
ball=lambda a,e,d=0:V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*(HEAD+d)  # Angles on the head: a is round to his left, e is up.
facing=lambda a,e:Q(Z,a)@Q(X,-e)
hop=lambda t,h=.03,d=.22:h*max(0,4*span(t,0,d)*(1-span(t,0,d)))
def slide(o,f,name,v):k=o.data.shape_keys.key_blocks[name];k.value=v;k.keyframe_insert(data_path='value',frame=f)
def tint(m,f,c,glow=None):
    for n,v in (('Base Color',(*c,1)),('Emission Color',(*c,1)),*((('Emission Strength',glow),) if glow is not None else ())):m[n].default_value=v;m[n].keyframe_insert(data_path='default_value',frame=f)
def keyed(name,make,mats,values,slot=lambda i:0,ink=0,parent=face):
    """make(value) returns verts and faces. The first value is the basis and the rest are shape keys named by value."""
    v,faces=make(values[-1]);o=geom(name,v,faces,mats[0],parent,smooth=True)  # The full shape gives the right outward side.
    for a,b in zip(o.data.vertices,make(values[0])[0]):a.co=b
    for m in mats[1:]:o.data.materials.append(m)
    for i,p in enumerate(o.data.polygons):p.material_index=slot(i)
    o.shape_key_add(name='Basis')
    for w in values[1:]:
        k=o.shape_key_add(name=str(w));k.slider_max=2
        for a,b in zip(k.data,make(w)[0]):a.co=b
    return inked(o,ink) if ink else o

# ---- Bags laid on the head below each eye: u runs from nose to temple, v from the lower lid down, s from flat to very puffy.
def on_bag(g,u,v,s,lift=0):
    e=max(0,1-u*u)**.5;x=g*(.070+.003*s+(.034+.013*s)*u);z=-.049+.017*u*u-v*(.013+.045*s)*e**1.05
    return on_head(x,z)*(1+(.0012+.036*s*e**.85*max(0,sin(pi*(.05+.87*v**.9)))**.75+lift)/HEAD)
def bag(g,n=32,m=12):
    c=m+3
    def make(s):return [on_bag(g,2*i/n-1,min(1,j/m) if j<=m else float(j==m+1),s,0 if j<=m else -.012*min(1,3*(1-(2*i/n-1)**2)**.5)) for i in range(n+1) for j in range(c)],[(i*c+j,i*c+(j+1)%c,(i+1)*c+(j+1)%c,(i+1)*c+j) for i in range(n) for j in range(c)]+[tuple(range(c)),tuple(range(n*c,n*c+c))]
    return keyed('Under-eye bag',make,(PUFF,SHADE),(0.,1.),lambda i:int(8<=i%c<=m and i<n*c),.0042)
def glint(g,u0,v0,ru,rv,n=24):
    def make(s):return [on_bag(g,u0,v0,s,.0006)]+[on_bag(g,u0+ru*r*cos(2*pi*k/n),v0+rv*r*sin(2*pi*k/n),s,.0006) for r in(.5,1) for k in range(n)],[(0,1+k,1+(k+1)%n) for k in range(n)]+[(1+k,1+n+k,1+n+(k+1)%n,1+(k+1)%n) for k in range(n)]
    return keyed('Bag shine',make,(WHITE,),(0.,1.))
PUFF,SHADE=paint('Puffy skin','F2B4CC',.5,.2),paint('Puffy shade','CB82AE',.55,.2);puffs={g:[bag(g),glint(g,-g*.30,.34,.20,.13),glint(g,-g*.02,.30,.05,.08)] for g in(-1,1)};solid('head',*(puffs[g][0] for g in puffs))
for o in sum(puffs.values(),[]):o.visible_shadow=False  # Their own ink shells would speckle them.
skins=[m.node_tree.nodes['Principled BSDF'].inputs for m in(PUFF,SHADE)]
def bags(f,left,right=None,blue=0.):
    for g,s in((1,left),(-1,left if right is None else right)):
        for o in puffs[g]:slide(o,f,'1.0',s)
        for o in puffs[g][1:]:key(o,f,scale=float(s>.3 and blue<.6))
        m=puffs[g][0].modifiers['Outline'];m.thickness=.0010+.0034*min(1,s*1.5);m.keyframe_insert(data_path='thickness',frame=f)
    s=min(1,max(left,left if right is None else right)*1.4)
    for m,thin,full,wet in zip(skins,('F6E6EC','EBCFDD'),('D68BB0','A05A8E'),('58B6EE','2F7ECC')):tint(m,f,tone(thin).lerp(tone(full),s).lerp(tone(wet),blue),.34-.22*s+.22*blue)

# ---- Heavy eyelids that come down over the top of each eye.
SHUT=(0.,.3,.45,.6,.8)
def lid(g,grow,lift,mat,n=20,m=6):
    def make(k):
        v=[]
        for i in range(n+1):
            u=2*i/n-1;top=(.0365+grow)*max(0,1-u*u)**.5;low=max(-top,min(top,.0365*(1-2*k)-.004*u*u-(grow*1.5 if k else 0)));v+=[on_head(g*.070+(.0265+grow)*u,-.012+top+(low-top)*j/m,lift) for j in range(m+1)]
        return v,[(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)]
    return keyed('Eyelid',make,(mat,),SHUT)
lids={g:[lid(g,.0042,.0058,INK),lid(g,0,.0072,paint('Eyelid','D9A6C6',.6,.14))] for g in(-1,1)}
def heavy(f,k,glance=(0,0)):
    j=next(i for i in range(1,len(SHUT)) if k<=SHUT[i]);w=(k-SHUT[j-1])/(SHUT[j]-SHUT[j-1])
    for g in lids:
        for o in lids[g]:
            for i in range(1,len(SHUT)):slide(o,f,str(SHUT[i]),w if i==j else 1-w if i==j-1 else 0.)
            key(o,f,on_head(g*.070+glance[0],-.012+glance[1])-on_head(g*.070,-.012),scale=float(k>.02))
for q_ in sum(pip.lips.values(),[]):q_.location=Q(X,.17)@q_.location;q_.rotation_quaternion=Q(X,.17)@q_.rotation_quaternion  # Room for the bags.
for g in(-1,1):
    r=Q(Z,.13*g)@Q(X,.13)
    for q_ in pip.parts[g]['cheek']:q_.location=r@q_.location;q_.rotation_quaternion=r@q_.rotation_quaternion

# ---- Fluid drops that travel over the face, and grains of salt.
def wet(k):o=bead(None,(0,0,0),.0085+.0022*(k%3));o.parent=face;return o
seeps=Bits(wet,40);on_skin=lambda p:(-V(p)).to_track_quat('Y','Z')
ROUTES=[((.045,-.172),(.050,-.082)),((.100,-.140),(.072,-.088)),((.150,-.085),(.098,-.074)),((.020,-.176),(.040,-.076)),((.128,-.118),(.088,-.084))]
def seep(f,t,way,rate=1.0,count=2,s=.5):
    """way 1 rolls to the bags, -1 rolls away from them toward the jaw."""
    for k in range(5*count*2):
        g=1 if k%2 else -1;(x0,z0),(x1,z1)=ROUTES[k//2%5];a=(t*rate+k*.381+.13*(k%3))%1;d=a if way>0 else 1-a;bend=.010*sin(pi*d);p=on_head(g*(x0+(x1-x0)*d+bend),z0+(z1-z0)*d);p=p*(1+(.003+.018*s*ease((d-.72)*4))/HEAD)
        seeps.put(f,p,on_skin(p),(1.0+.35*(k%3==0))*min(1,a*7,(1-a)*7))
grains=Bits(lambda k:box('Salt grain',(0,0,0),(.0085,)*3,WHITE,None,.001,.0020),34)

# ---- A folded damp washcloth, bent like the head. Its origin is the middle of the side that touches the skin.
wash=node('Washcloth');BLUE,HEM=paint('Washcloth blue','4FA8EE',.95,.22),paint('Washcloth hem','BFE4FF',.95,.3);SKINGAP=.017;RIN=HEAD+SKINGAP;THICK=.027
def fold(k,wa,he,n=30,m=14):
    r0=RIN+THICK/3*k;c=(n+1)*(m+1);v=[]
    for out in(0,1):
        for i in range(n+1):
            for j in range(m+1):
                x,y=2*i/n-1,2*j/m-1;round_=(1-abs(x)**7)**.5*(1-abs(y)**7)**.5;r=r0+THICK/3*(.5+(.5 if out else -.5)*round_)+.0007*sin(9*i+5*j)*round_;e=y*he;a=x*wa*(1-.03*y*y);v.append(V((r*sin(a)*cos(e),-r*cos(a)*cos(e)+RIN,r*sin(e))))
    q=lambda i,j:i*(m+1)+j;fs=[(q(i,j)+o,q(i,j+1)+o,q(i+1,j+1)+o,q(i+1,j)+o) for o in(0,c) for i in range(n) for j in range(m)];rim=[q(i,0) for i in range(n+1)]+[q(n,j) for j in range(1,m+1)]+[q(i,m) for i in range(n-1,-1,-1)]+[q(0,j) for j in range(m-1,0,-1)]
    o=geom('Cloth fold',v,fs+[(a,b,b+c,a+c) for a,b in zip(rim,rim[1:]+rim[:1])],BLUE,wash,smooth=True);o.data.materials.append(HEM)
    for i,p in enumerate(o.data.polygons):p.material_index=int(k==2 and i<2*n*m and (i%(n*m))//m in(24,25,27))
    return inked(o,.0030)
for k,(a,b) in enumerate(((.335,.205),(.342,.198),(.330,.203))):fold(k,a,b)
solid('cloth',wash);UNDER=(.545,-.555)  # Where it rests: on the bag, clear of the eye.
def press(f,g,off=0.,wobble=0.):
    """Holds the cloth under the eye on side g. off lifts it away."""
    a,e=g*UNDER[0],UNDER[1]+wobble;p=ball(a,e,SKINGAP+off);turn=face.matrix_world.to_quaternion();wash_at=(world(p),turn@facing(a,e));inv=pip.o['Move climber'].matrix_world.inverted()
    pip.hand('L' if g>0 else 'R',f,inv@world(ball(g*.70,-.790+wobble,SKINGAP+THICK+GLOVE+.0045+off)),elbow=(g*.62,-.16,1.10));return wash_at

# ---- Salt shaker with a small face, fries, an alarm clock and a bowl of water.
shaker=node('Salt shaker');lathe('Shaker glass',[(.036,0),(.043,.004),(.043,.050),(.0425,.078)],paint('Shaker salt','FFFFFF',.5,.35),shaker,ink=.0040);lathe('Shaker top',[(.0425,.078),(.041,.108),(.033,.124)],paint('Shaker glass','A9D3EE',.2,.25),shaker,ink=.0040)
lathe('Shaker cap',[(.034,.121),(.0375,.124),(.0375,.146),(.028,.161),(.004,.167)],paint('Shaker cap','B9BED0',.3,.2),shaker,ink=.0040)
for x,y in((0,0),(.013,0),(-.013,0),(0,.013),(0,-.013)):orb('Shaker hole',(x,y,.1655-11*(x*x+y*y)),(.0032,.0032,.002),INK,shaker)
def wrapped(s_,z,size,r,root,color):
    t=text(s_,(0,0,0),size,color,depth=0);bpy.context.view_layer.update();flat=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(t)
    for v in flat.vertices:a=v.co.x/r;v.co=(r*sin(a),-r*cos(a),z+v.co.y)
    node(s_,flat,root)
wrapped('SALT',.0215,.0265,.0436,shaker,LETTER)
for g in(-1,1):orb('Shaker eye',(.0145*g,-.0410,.070),(.0062,.004,.0088),INK,shaker);orb('Shaker shine',(.0145*g-.002,-.0448,.0735),(.0024,.0012,.003),WHITE,shaker);orb('Shaker blush',(.0265*g,-.0345,.058),(.006,.003,.0035),paint('Blush line','F08A80'),shaker)
tube('Shaker mouth',[(x,-.0440,z) for x,z in bow(0,.0585,.0075,-.0050,10)],.0019,INK,shaker);solid('shaker',shaker)
fries=node('Fries');RED=paint('Fries red','F04A4A',.5,.2);w0,w1,d0,d1,h_=.044,.060,.024,.032,.098
geom('Fries box',[(x*(w1 if z else w0),y*(d1 if z else d0),z*h_-.018*(z and y<0)) for z in(0,1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],RED,fries,bevel=.003,ink=.0040)
r=random.Random(4)
for k in range(17):x=(k%6-2.5)*.0185+r.uniform(-.004,.004);o=box('Fry',(x,-.017+.017*(k//6),.080+r.uniform(-.006,.020)-.010*(k//6==0)),(.0135,.0135,.105),paint('Fry','FFD257',.5,.3) if k%3 else paint('Fry 2','F5B93E',.5,.3),fries,.002,.0028);o.rotation_quaternion=Q((0,1,0),x*4+r.uniform(-.06,.06))
text('FRIES',(0,-.0306,.044),.0265,WHITE,fries,0).rotation_quaternion=Q(X,pi/2+.09);solid('fries',fries)
alarm=clock(AWAY);SMALL=.55
for g in(-1,1):orb('Bell',(.085*g,-.018,.172),(.052,.034,.040),GOLD,alarm,ink=.006).rotation_quaternion=Q((0,1,0),.45*g);tube('Foot',[(.085*g,-.018,-.13),(.112*g,-.018,-.176)],.014,paint('Coral','FF6F61'),alarm,ink=.005)
solid('alarm',alarm);basin=node('Bowl');solid('basin',lathe('Bowl',[(.055,.001),(.085,.022),(.108,.066),(.100,.066),(.078,.026),(.045,.010)],paint('Porcelain','FFF1E6',.25,.2),basin,ink=.004));lathe('Bowl water',[(.040,.044),(.0915,.0500),(.0915,.0506)],paint('Tap water','7FD0F5',.1,.45),basin)

# ---- A bed in front of a bedroom wall. Pip lies on his back with his head to the left and his face up.
bed=node('Bed');TOP=1.20;HIP=V((.40,0,TOP+.150));LOW,HIGH=.115,.375;LILAC,SHEET=paint('Quilt','7C6BD6',.8,.14),paint('Sheet','EFE3FA',.85,.32)
box('Mattress',(.15,0,TOP-.12),(3.4,1.30,.24),paint('Mattress','D9C6EC',.8,.12),bed,.05,.005);box('Bed base',(.15,0,TOP-.62),(3.4,1.22,.76),paint('Walnut','7A4634',.55),bed,.02,.005)
box('Bedroom wall',(0,.82,1.7),(6,.06,3.6),paint('Bedroom wall','54508F',.9),bed)
for k in range(-9,10):box('Wall stripe',(k*.26,.788,1.7),(.10,.004,3.6),paint('Wall stripe','5F5B9E',.9),bed)
window=node('Window',None,bed);sky=paint('Sky','22336F').node_tree.nodes;sky=next(n for n in sky if n.type=='EMISSION').inputs[0];box('Sky',(0,0,0),(.50,.010,.46),paint('Sky','22336F'),window)
for at,size in(((0,0,.235),(.56,.05,.036)),((0,0,-.235),(.60,.07,.042)),((-.262,0,0),(.036,.05,.47)),((.262,0,0),(.036,.05,.47)),((0,0,0),(.020,.03,.46)),((0,0,0),(.50,.03,.020))):box('Window bar',V(at)-Y*.012,size,PAPER,window,.004,.004)
moon=node('Moon and stars',None,window,-Y*.008);orb('Moon',(.125,0,.115),(.068,.003,.068),paint('Moon','FFF0C2',None,.3),moon);orb('Moon shade',(.155,-.002,.130),(.056,.003,.056),paint('Moon shade','22336F'),moon)
for x,z in((-.17,.15),(-.08,.07),(-.19,-.06),(-.09,-.14),(.07,-.09),(.18,-.13)):orb('Star',(x,0,z),(.008,.002,.008),paint('Moon','FFF0C2',None,.3),moon)
dawn=node('Sun',None,window,V((.125,-.008,.115)));orb('Sun',(0,0,0),(.064,.003,.064),paint('Sun yellow','FFD54A'),dawn,ink=.005)
def lying(theta):c_,s_=cos(theta),sin(theta);return Matrix(((0,1,0),(-s_,0,-c_),(-c_,0,s_))).transposed().to_quaternion()  # Up his body is left, his face is up.
def quilt(name,mat,slot,n=46,m=44):
    def make(v):
        theta,top=v;verts=[]
        for i in range(n+1):
            s=top-(top+1.15)*i/n;up=max(0,s);thick=.235+.035*(theta>LOW)*ease((s+.45)/.4);crest=HIP+V((-up*cos(theta)+thick*sin(theta)*min(1,up*8)-min(0,s),0,up*sin(theta)+thick*(cos(theta) if up else 1)-.055*ease(-s/.5)));x=HIP.x-up*cos(theta)-min(0,s)
            if theta>1:x=HIP.x-s;crest=V((x,0,TOP+.014+(.225+.10*ease(-s/.12)-.11*ease((-s-.15)/.5))*ease((top-s)/.10)))  # Bunched round his waist when he sits up.
            for j in range(m+1):
                y=1.42*(j/m-.5);h=exp(-abs(y/.250)**3.4);side=V((x,0,TOP+.014-.42*max(0,abs(y)-.63)**.9*2.6));p=side.lerp(crest,h);verts.append(V((p.x,min(.68,max(-.68,y)),p.z+.006*sin(7*s+5*y)*(1-h))))
        return verts,[(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for i in range(n) for j in range(m)]
    o=keyed(name,make,(mat,SHEET,paint('Quilt line','6556BE',.8,.12)),((LOW,.235),(HIGH,.235),(1.30,.255)),lambda i:1 if i//m<4 else 2 if i//m%7==4 or i%m%7==1 else 0,0,bed);o.modifiers.new('Body','SOLIDIFY').thickness=.020;return inked(o,.005)
cover=quilt('Quilt',LILAC,None)
def pillow(name,mat,half,dent,parent=None,n=34,m=24):
    """Lies in his own axes: X across, Y down through it, Z toward the top of his head. dent leaves room for the head at the origin."""
    v=[];c=(n+1)*(m+1);(lx,ly,lz),(cy,cz)=half,(.165,.030) if dent else (0,0)
    for under in(0,1):
        for i in range(n+1):
            for j in range(m+1):
                a,b=2*i/n-1,2*j/m-1;t=ly*max(0,(1-abs(a)**3.2)*(1-abs(b)**3.2))**.5;x=lx*a*(1-.10*(1-b*b)*abs(a)**3);z=lz*b*(1-.10*(1-a*a)*abs(b)**3);y=cy+(t if under else -t)
                if dent and not under:
                    d=.2030**2-x*x-(z+cz)**2;neck=ease((-.01-(z+cz))/.08)*ease((.31-abs(x))/.09);y=min(cy+t,max(y,d**.5 if d>0 else y,y+(.168-y)*neck))
                v.append(V((x,y,z+cz)))
    q=lambda i,j:i*(m+1)+j;rim=[q(i,0) for i in range(n+1)]+[q(n,j) for j in range(1,m+1)]+[q(i,m) for i in range(n-1,-1,-1)]+[q(0,j) for j in range(m-1,0,-1)]
    fs=[(q(i,j)+o,q(i,j+1)+o,q(i+1,j+1)+o,q(i+1,j)+o) for o in(0,c) for i in range(n) for j in range(m)]+[(a,b,b+c,a+c) for a,b in zip(rim,rim[1:]+rim[:1])];return solid('pillow',geom(name,v,fs,mat,parent,ink=.0055,smooth=True))
first=pillow('Pillow',paint('Pillow','FFE9DC',.9,.40),(.300,.078,.200),True);second=pillow('Extra pillow',paint('Extra pillow','6FD3C4',.9,.34),(.300,.085,.200),False)
bath=[o for o in bpy.data.objects if o.name.split('.')[0] in('Cabinet','Door','Handle','Counter')];lower=[o for o in bpy.data.objects if o.name.split('.')[0] in('Skirt','Hem','Front edge','Fold','Belt end','Belt loop','Loop crease','Belt knot')]
lamps=[(o.data,o.data.energy,o.name.startswith('Moonlight')) for o in bpy.data.objects if o.type=='LIGHT']
def dim(f,night,room):
    for d,e,m in lamps:d.energy=e*(1+1.8*night if m else 1-.52*night)*(.25 if room and d.name.startswith('Wall wash') else 1);d.keyframe_insert(data_path='energy',frame=f)
    k=bpy.context.scene.world.node_tree.nodes['Background'].inputs[1];k.default_value=1-.35*night;k.keyframe_insert(data_path='default_value',frame=f)
    sky.default_value=(*tone('8FD3FF').lerp(tone('22336F'),night),1);sky.keyframe_insert(data_path='default_value',frame=f);key(moon,f,scale=float(night>.5));key(dawn,f,scale=float(night<=.5))
def lie(f,q,theta,yaw=0.,pitch=0.,roll=0.):
    """Turns his whole body about the hips, then lays the first pillow under his head."""
    p=pip;m=p.stand(f,q);turn=lying(theta);p.root,p.turn=HIP-turn@V((0,0,.955)),turn;key(p.o['Move climber'],f,p.root,turn);bpy.context.view_layer.update();p.look(f,yaw,pitch,roll);return {n:list(p.root+turn@p.o[n].location) for n in m}
def under_him(c,e):
    """The extra pillow, squashed to the room there is below his head at c."""
    s_=max(.14,min(1,(c.z-.239-TOP)/.17));return dict(second_size=(1.,s_,1.)),V((c.x-.03,0,TOP+.003+.085*s_)),lying(.02+.20*e)
inbed=lambda w:pip.turn.inverted()@(V(w)-pip.root)

# ---- Inside the skin: grains of salt and the water that stays with them.
under,layer=skin();layer.location.x=-40
for row,k in((0,0),(1,-1),(1,0),(2,-1),(2,1)):  # skin() leaves a way out. Close it.
    c=orb('Cell',(k*.30+(.15 if row%2 else 0),0,.10+row*.165),(.131,.17,.068),paint(f'Cell {(row+k)%4}','FFC3A6'),under,ink=.007,wobble=.05,seed=row*20+k+50);solid('cells',c)
    for v in c.data.vertices:v.co.x=.131*(abs(v.co.x)/.131)**.55*(1 if v.co.x>0 else -1);v.co.z=.068*min(1,abs(v.co.z)/.068)**.7*(1 if v.co.z>0 else -1)
CUBES=[(-.197,-.110),(.197,-.110),(0,-.315)];cubes=[solid('crystal',box('Salt crystal',(x,-.30,z),(.105,.09,.105),paint('Crystal','F4FAFF',.3,.45),under,.010,.006)) for x,z in CUBES]
for c in cubes:text('SALT',(0,-.0485,0),.037,LETTER,c,0)
crowd=[droplet(under) for _ in range(6)]

class Now:
    """What this frame uses. Everything left out is parked."""
    def __init__(self,f):self.f=f;self.k={}
    def set(self,**k):self.k.update(k)
    def done(self):
        f,g=self.f,self.k.get
        for n,o in dict(wash=wash,shaker=shaker,fries=fries,basin=basin,first=first,second=second).items():key(o,f,*g(n,(AWAY,Q())),g(n+'_size',1.))
        key(alarm,f,*g('alarm',(AWAY,Q())),SMALL);grains.done(f);seeps.done(f)
def pour(f,t,rate,mouth,land,since,spread=.016,life=.34,seed=3):
    """Salt out of the shaker, stopping where it lands."""
    r=random.Random(seed)
    for k in range(int((t+life)*rate)+1):
        age=t-(k/rate-life);p=mouth+V((r.uniform(-1,1)*spread,r.uniform(-1,.3)*spread,0));v=V((r.uniform(-.38,-.18),r.uniform(-.10,.10),r.uniform(.12,.32)));a=(r.uniform(-1,1),r.uniform(-1,1),.4)
        if 0<=age<life and k/rate-life>=since and falling(p,v,age).z>land:grains.put(f,falling(p,v,age),Q(V(a).normalized(),6*age+k),1.15)
def drip(f,t,at,rate,wide,floor,seed=4,life=.40):
    r=random.Random(seed)
    for k in range(int((t+life)*rate)+1):
        age=t-(k/rate-life);p=at+V((r.uniform(-1,1)*wide,-.012*r.random(),0));z=falling(p,V(),max(0,age))
        if 0<=age<life and z.z>floor:drips.put(f,z,scale=1.1*min(1,age*18))
BEDS={'flat','collect','sit','pillow','higher'};NIGHT={'flat','collect','night','pillow','higher'}
def pose(j,t,u,f,q):
    p=pip;pts={};b=sin(2.1*q);n=Now(f);inbed_=j in BEDS;show(wall,f,False);dim(f,float(j in NIGHT),inbed_ or j=='night');show(bed,f,inbed_ or j=='night')
    for o in bath:show(o,f,not(inbed_ or j=='night'))
    for o in lower:show(o,f,not inbed_)
    for k,w in(('(0.375, 0.235)',0.),('(1.3, 0.255)',0.)):slide(cover,f,k,w)
    show(cover,f,inbed_)
    key(window,f,V((.115,.785,1.985)) if j in('flat','pillow') else V((-.235,.785,2.115)))
    if j=='night':
        for o in bed.children:
            if o.name.split('.')[0] in('Mattress','Bed base'):show(o,f,False)
    set_clock(dial,f,7*60+q/4);set_clock(alarm,f,7*60+q/4);stand=lambda lean=.02,**k:p.stand(f,q,lean=lean,**k);rest=lambda:(p.hand('L',f),p.hand('R',f));L=[1.,1.];blue=0.;sleepy=.45;glance=(0,0)
    jig=lambda a=.05,w=17:a*sin(w*q)
    def look_(mouth,eyes='open',**k):p.face(f,q,eyes=eyes,mouth=mouth,glance=glance,**k)
    if j!='hold':
        for d in crowd:key(d,f,V((0,0,-20)),Q(),1.)
        key(under,f,scale=1.)
    if j=='hook':
        nod=sin(7.5*t+.5);m=stand(.03);p.look(f,.05*sin(3.1*t+.4),-.06+.055*nod,.07*sin(3.7*t+.6));rest();sleepy=.50+.09*sin(7.5*t+.2);L=[1.05+.09*sin(15*t),1.05+.09*sin(15*t+.9)];look_('flat',brow=.7,blush=0)
    elif j=='woke':
        up=ease(t/.55);m=stand(.02,low=.36);p.look(f,.10*sin(3*t)-.04,-.02-.05*up,.10*sin(3.6*t));sleepy=.48;look_('oh' if t>.22 else 'flat',brow=.6,blush=0);L=[1.04+jig()]*2
        for k,g in(('L',1),('R',-1)):p.hand(k,f,V((g*.300,-.20,1.02)).lerp(V((g*(.315+.010*sin(9*t)),-.10,1.30)),up),elbow=(g*.70,.05,.95))
        ring=max(0,1-t/.9);n.set(alarm=(V((0,-.60,COUNTER+.1045+.010*abs(sin(30*t))*ring)),Q((0,1,0),.13*sin(46*t)*ring+.01*sin(5*t))))
    elif j in('bags','easing'):
        s=1.05+jig(.05,14) if j=='bags' else 1.0-.92*ease((t-.03)/.55);m=stand(.02);p.look(f,-.52+.10*sin(2.4*t+.3),-.08,-.05+.03*sin(3*t));rest();sleepy=.46 if j=='bags' else .46*(1-ease((t-.1)/.45));L=[s,s];look_('sad' if j=='bags' else 'smile',brow=.8*min(1,s),blush=1-min(1,s*1.4));pts['bag']=world(on_bag(1,.15,.75,s))
    elif j=='fluid':
        m=stand(.02);s=1.12+.05*sin(6*t);p.look(f,-.16+.03*sin(2.6*t),-.10,.03*sin(3*t));rest();sleepy=.44;blue=.80*ease(t/.35);L=[s,s];look_('flat',brow=.7,blush=0)
        for g in(-1,1):
            for k in range(8):
                a=2*pi*(.42*q+k/8);c_,d_=(.60*cos(a),.47+.27*sin(a)+.03*sin(9*q+k)) if k<6 else (.20*cos(2*a),.47+.06*sin(2*a));at=on_bag(g,c_,d_,s,.0015);seeps.put(f,at,on_skin(at),(.82 if k%2 else .62)*ease(t/.25+.35))
    elif j in('flat','pillow'):
        night2=j=='pillow';e=ease((t-.06)/.46) if night2 else 0;th=LOW+(HIGH-LOW)*e+.010*sin(3*q)+(.05*(1-ease(t/.28)) if not night2 else 0);m=lie(f,q,th,-.92+.05*sin(2*q),.02,.04*sin(2.2*q));slide(cover,f,'(0.375, 0.235)',(th-LOW)/(HIGH-LOW))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,(g*.115,-.310,1.150+.010*sin(3*q)),elbow=(g*.62,.02,1.16))
        L=[.60,.60] if night2 else [.45+.25*u]*2;sleepy=.45;c=face.matrix_world.translation;look_('smile' if night2 else 'flat',eyes='open' if t<(.62 if night2 else .55) else 'shut',brow=.3,blush=0)
        n.set(first=(c,lying(th*.9)))
        if night2:k,at,tip=under_him(c,e);n.set(second=(at-X*.85*(1-ease((t+.02)/.42)),tip),**k)
        pts['hip']=V((.165,-.66,TOP-.042));pts['head']=V((-.430,-.66,TOP-.042+.705*(sin(th)-sin(LOW))))
    elif j in('collect','higher'):
        up=j=='higher';th=(HIGH if up else LOW)+.008*sin(3*q);m=lie(f,q,th,.05*sin(2.1*q),-.02,.05*sin(1.7*q));slide(cover,f,'(0.375, 0.235)',float(up))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,(g*.120,-.310,1.150+.010*sin(3*q)),elbow=(g*.62,.02,1.16))
        s=(.22+.90*ease(u*1.08)+.03*sin(18*q)*u) if not up else .75-.62*ease(u*1.1);L=[s,s];blue=.85 if not up else .85*(1-.7*u);sleepy=0.;seep(f,q,-1 if up else 1,1.15,s=s);look_('smile' if up else 'flat',eyes='shut',brow=.1 if up else .5,blush=0);c=face.matrix_world.translation
        n.set(first=(c,lying(th*.9)));pts['left']=c+V((.02,-.226,.02));pts['right']=c+V((.02,.226,.02))
        if up:k,at,tip=under_him(c,1);n.set(second=(at,tip),**k)
    elif j=='sit':
        e=ease((t-.06)/.62);th=LOW+(1.36-LOW)*e+.015*sin(4*t);m=lie(f,q,th,-.86+.05*sin(3*t),-.02,.05*sin(3*t));w=span(th,LOW,HIGH)*(1-span(th,HIGH,1.30));slide(cover,f,'(0.375, 0.235)',w);slide(cover,f,'(1.3, 0.255)',span(th,HIGH,1.30))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,V((g*.115,-.310,1.150)).lerp(V((g*.16,-.380,1.175+.008*sin(6*t))),e),elbow=(g*.62,.02,1.12))
        L=[1.0+jig(.05,15)]*2;sleepy=.48-.20*e;look_('flat' if t<.7 else 'smile',brow=.5*(1-e),blush=0);c=face.matrix_world.translation;home=HIP+lying(LOW)@lying(th).inverted()@(c-HIP);n.set(first=(home,lying(LOW*.9)));pts['up']=V((-.17,-.1,1.62))
    elif j in('salty','salt'):
        m=stand(.04,low=.44);p.look(f,.05*sin(3*t)+.05,.03,.05*sin(3.2*t));glance=(.006,-.012);FRY=V((-.120,-.60,COUNTER+.0008));n.set(fries_size=.72)
        if j=='salty':
            e=ease((t+.10)/.34);wag=sin(24*t)*e;at=V((.125,-.62,COUNTER+.0008)).lerp(V((.142,-.62,COUNTER+.160+.010*wag)),e);tip=Q((0,1,0),-1.42*e+.09*wag);n.set(shaker=(at,tip),fries=(FRY,Q(Z,.12+.02*sin(5*t))))
            pour(f,t,46,at+tip@V((-.012,0,.176)),COUNTER+.095,since=.10)
            L=[1.0+.30*ease((t-.25)/.75)+jig(.04,19)]*2;sleepy=.42;look_('flat' if t<.5 else 'wobble',brow=.7,blush=0);p.hand('L',f,(.335,-.45,COUNTER+GLOVE+.004+.006*max(0,sin(9*q))),elbow=(.66,-.05,1.20));p.hand('R',f,(-.335,-.45,COUNTER+GLOVE+.004+.006*max(0,sin(9*q+2))),elbow=(-.66,-.05,1.20))
        else:
            go=ease((t-.40)/1.05);reach=ease((t+.05)/.38);x=.112+.35*go;h=p.hand('L',f,V((.02,-.42,COUNTER+GLOVE+.030)).lerp(V((x-.043-GLOVE-.007,-.585,COUNTER+GLOVE+.010)),reach),elbow=(.52,-.10,1.22));p.hand('R',f,(-.335,-.45,COUNTER+GLOVE+.004+.006*max(0,sin(9*q))),elbow=(-.66,-.05,1.20))
            n.set(shaker=(V((x,-.585,COUNTER+.0008)),Q(Z,.12*sin(7*t))),fries=(FRY,Q(Z,.12+.02*sin(5*t))));L=[.20,.20];sleepy=0.;glance=(.004+.010*go,-.014);look_('smile',brow=.1,blush=1)
    elif j=='worse':
        e=ease(t/.75);m=stand(.02);p.look(f,.06*sin(4*t),-.08,.05*sin(5*t));L=[1.05+.42*e+.06*sin(19*t)*(1-.5*e),1.05+.42*e+.06*sin(19*t+1)*(1-.5*e)];sleepy=.45+.10*e;look_('wobble',brow=1,blush=0)
        for k,g in(('L',1),('R',-1)):p.hand(k,f,(g*(.262+.006*sin(9*t)),-.22,1.455+.012*sin(8*t+g)),elbow=(g*.62,-.08,1.10))
    elif j=='hold':
        m=stand();p.look(f);rest();look_('flat');key(under,f,SKIN,scale=(1,1,1+.05*ease(t/1.1)))
        for c,(x,z),k in zip(cubes,CUBES,range(3)):key(c,f,V((x,-.30,z+.006*sin(5*q+k))),Q((0,1,0),.10*sin(3*q+2*k)),1.)
        for k,d in enumerate(crowd):
            x,z=CUBES[k//2];g=1 if k%2 else -1;e=ease((t+.12-.09*(k//2)-.05*(k%2))/.52);at=V((x+g*.126,-.30,z-.010)).lerp(V((x+g*(.60 if g*x>=0 else .126),-.30,z-(.04 if g*x>0 else .05))),1-e);pull=.010*sin(8*q+1.3*k)*e;key(d,f,at+V((g*max(0,pull)*.8,0,.012*abs(sin(6*q+k)))),Q((0,1,0),-g*.12*e+.05*sin(6*q+k)),.74*(1 if g*x>=0 else max(.02,e)));mood(d,f,True)
    elif j=='cloth':
        sq=.5+.5*sin(9*t-1.2);m=stand(.07,low=.215);p.look(f,.04*sin(3*t),.10,.05*sin(3*t));glance=(0,-.014);rise=ease((t+.12)/.40);at=V((0,-.44,1.105+.080*rise+.004*sin(5*t)));w=.96-.10*sq;n.set(wash=(at,Q(X,-.06+.03*sin(4*t))),wash_size=(w,1.,1.),basin=(V((0,-.565,COUNTER+.0008)),Q()))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,at+V((g*(.0650*w+GLOVE+.004),-.012,-.004)),elbow=(g*.56,-.10,1.00))
        drip(f,t,at+V((0,-.050,-.062)),30,.045,COUNTER+.066);L=[1.0+jig(.04,15)]*2;sleepy=.36;look_('smile',brow=.3,blush=0)
    elif j in('under','other'):
        g=1 if j=='under' else -1;near=ease((t+.10)/.30);m=stand(.02,low=0 if g>0 else .30);p.look(f,-.14*g+.03*sin(3*t),-.10,-.05*g+.02*sin(4*t));puff=lambda:1.0-.80*near;w=.010*sin(8*t);n.set(wash=press(f,g,.085*(1-near)+.0015+.0015*sin(8*t)))
        if g>0:p.hand('R',f);L=[1.0-.75*ease((t+.12)/.20),1.0+jig(.03,15)];sleepy=.30;look_('smile',brow=.3,blush=0)
        else:p.hand('L',f,(.315,-.45,COUNTER+GLOVE+.004+.006*max(0,sin(9*q))),elbow=(.66,-.05,1.20));L=[.30,1.0-.75*ease((t+.12)/.20)];sleepy=0.;look_('smile',eyes='shut',brow=.1,blush=0);set_clock(alarm,f,7*60+5+5*ease(t/.85));n.set(alarm=(V((.128,-.60,COUNTER+.1015+.002*abs(sin(20*q)))),Q((0,1,0),.012*sin(20*q))))
    elif j=='night':
        m=stand(.02);p.look(f,.08*sin(3*t),.0,.10*sin(3.3*t)+.04);sleepy=.50;L=[.35,.35];look_('oh' if t<.55 else 'smile',brow=.3,blush=.6);at=V((0,-.360,1.255+.010*sin(6*t)));tip=Q((0,1,0),.06*sin(5*t));n.set(second=(at,tip),second_size=.92)
        for k,g in(('L',1),('R',-1)):p.hand(k,f,at+tip@V((g*(.254+GLOVE),0,-.010)),elbow=(g*.66,-.02,1.05))
    elif j=='settled':
        m=stand(.0);p.look(f,.07*sin(2.8*t),-.09,.07*sin(3.4*t));rest();L=[.06,.06];sleepy=0.;look_('smile' if t<.45 else 'grin',brow=.1,wide=1.08,blush=1.1)
        for k,x,z in(('a',.142,.020),('b',-.140,-.030),('c',.128,-.125)):pts[k]=world(on_head(x,z,.01))
    else:
        up=ease(t/.22);w=sin(11*t)*up;m=stand();p.look(f,.03,-.02,.07*sin(5.5*t));p.hand('R',f,p.idle['R'].lerp(V((-.285+.035*w,-.20,1.60+.008*abs(w))),up));h=p.hand('L',f,(.225,-.27,1.345+.006*b));L=[.05,.05];sleepy=0.
        look_('smile' if t<.35 else 'grin',eyes='open' if t<.55 else 'happy',blush=1.12,wide=1.05);n.set(wash=(h+V((0,.012,GLOVE+.050)),Q((0,1,0),.10*w)@Q(X,-.10)))
    if j!='hold':
        for c in cubes:key(c,f,V((0,0,-20)),Q(),1.)
    heavy(f,sleepy if j not in('collect','higher') and not(j in('flat','pillow') and t>=(.62 if j=='pillow' else .55)) else 0.,glance);bags(f,*L,blue);n.done();return m,pts
YEL,ICE,BAD,PEACH='#ffe183','#8fe9e0','#ff7b7b','#ffb59e'
big=((0,-1.36,1.665),(0,0,1.640),58);turned=((-.035,-1.26,1.660),(-.035,0,1.640),58);side=((-.135,-2.75,1.80),(-.135,0,1.362),54);above=((.36,0,2.62),(-.225,0,1.43),50);desk=((0,-1.62,1.36),(0,0,1.015),50);mid=((.02,-2.35,1.62),(.02,0,1.45),50)
shots=[(0,'hook','PUFFY EYES',BAD,*big),(4,'woke','7:00 AM',YEL,(0,-1.86,1.42),(0,0,1.074),46),(10,'bags','UNDER-EYE BAGS',BAD,*turned),(14,'fluid','SOME IS FLUID',ICE,(.050,-.92,1.640),(.050,0,1.625),58),
 (19,'flat','LYING FLAT',BAD,*side),(23,'collect','FLUID COLLECTS',BAD,*above),(29,'salty','SALTY FOOD',YEL,*desk),(34,'worse','MORE PUFFY',BAD,(0,-1.62,1.67),(0,0,1.620),56),(39,'hold','HOLDS ON TO WATER',BAD,SKIN+V((0,-2.3,.17)),SKIN+V((0,0,-.185)),51),
 (44,'sit','SIT UP',ICE,(.13,-2.85,1.90),(.13,0,1.66),46),(50,'cloth','COOL AND DAMP',ICE,(0,-1.62,1.42),(0,0,1.075),41),(53,'under','UNDER YOUR EYES',ICE,(.03,-1.42,1.665),(.03,0,1.615),56),(57,'other','A FEW MINUTES',YEL,(0,-1.86,1.44),(0,0,1.064),46),
 (60,'night','AT NIGHT',PEACH,(0,-2.25,1.60),(0,0,1.395),50),(62,'pillow','EXTRA PILLOW',ICE,*side),(66,'higher','HEAD HIGHER',ICE,(.40,0,2.80),(-.19,0,1.55),50),(73,'salt','LESS SALT',ICE,*desk),(79,'easing','IT CAN HELP',ICE,*turned),(84,'settled','LESS PUFFY',ICE,*big),(86,'follow','FOLLOW FOR MORE',PEACH,*mid)]
shoot(shots,('collect',lambda e,a,u:(e.lerp(V((.29,0,2.52)),ease(u)),a.lerp(V((-.240,0,1.44)),ease(u)))),pose)
