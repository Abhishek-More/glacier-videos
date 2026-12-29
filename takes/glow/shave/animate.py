import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
INK,WHITE,LETTER=paint('Face ink','0B0714'),paint('Face white','FFFFFF'),paint('Aubergine ink','2A1838');RED=paint('Bump red','F0283F',.25,.35);SEED=paint('Seed','FFE08A',.3,.45);PAPER=paint('Label','FFF6E8')
SUDS=paint('Shaving foam','CFE9FF',.6,.42);EDGE=paint('Foam edge','6C8FC4');MINT=paint('Razor mint','5FD3C4',.3,.25);STEEL=paint('Steel','DDE6F2',.25,.35);BLADE=paint('Blade','8E9DB8',.25,.2);CORAL=paint('Coral','FF6F61')
RUST,RUST2=paint('Rust','A9572B',.8,.15),paint('Rust dark','6E3218',.9,.1);HAIRY=paint('Old gray','CFCAD8',.8,.35)
def loft(name,rows,mat,root,ink=.003,n=32):
    """Stack ovals (half width, half depth, height)."""
    m=len(rows);return geom(name,[(a*cos(2*pi*k/n),b*sin(2*pi*k/n),z) for a,b,z in rows for k in range(n)],[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(m-1) for k in range(n)]+[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))],mat,root,ink=ink,smooth=True)
def googly(root,spots,r):
    """Eyes on something that faces -Y. gaze() moves them."""
    out=[]
    for p in spots:
        e=node('Eye',None,root,p);orb('Eye white',(0,0,0),(r,r*.5,r*1.15),WHITE,e,ink=r*.16);q=orb('Pupil',(0,-r*.42,0),(r*.56,r*.26,r*.66),INK,e);orb('Eye glint',(-r*.18,-r*.22,r*.26),(r*.18,r*.1,r*.2),WHITE,q);out.append((e,q,r))
    return out
def gaze(f,eyes,x=0,z=0,lids=1.):
    blink=max(0,1-abs((f/fps+.7)%2.1-1)/.09)
    for e,q,r in eyes:key(e,f,scale=(1,1,max(.1,lids*(1-.9*blink))));key(q,f,V((r*.38*x,-r*.42,r*.40*z)))
frame3=lambda x,y,z:Matrix((x,y,z)).transposed().to_quaternion()

# ---- His jaw, in angles on the head: a is round to his left, e is up. Bumps, foam and stubble share the beard shape.
ball=lambda a,e,d=0:V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*(HEAD+d)
brim=lambda a:-.67+.27*ease((abs(a)-.17)/.22)+.24*ease((abs(a)-.50)/.60)
LOW,WIDE=-1.18,1.62
def region(m,lift,inset,root):
    nx,nz=56,12;v=[]
    for i in range(nx+1):
        a=(WIDE-inset)*(2*i/nx-1);top=brim(a)-inset
        v+=[ball(a,LOW+(top-LOW)*j/nz,lift) for j in range(nz+1)]
    return geom('Jaw patch',v,[(i*(nz+1)+j,(i+1)*(nz+1)+j,(i+1)*(nz+1)+j+1,i*(nz+1)+j+1) for i in range(nx) for j in range(nz)],m,root,smooth=True)
def spots(step,seed,inset,jig):
    r=random.Random(seed);e=LOW+.10;row=0
    while e<0:
        n=int(2*WIDE*cos(e)/step)
        for k in range(n+1):
            a=(k+.5*(row%2)-n/2)*step/cos(e)+r.uniform(-jig,jig);z=e+r.uniform(-jig,jig)
            if abs(a)<WIDE-inset and z<brim(a)-inset:yield a,z,r
        e+=step*.86;row+=1
rash=node('Rash',None,pip.mount);region(paint('Sore edge','FFB0A8'),.0012,0,rash);region(paint('Sore','FF7F7C'),.0018,.055,rash)
for a,e,r in spots(.158,5,.09,.024):
    b=node('Bump',None,rash,ball(a,e));b.rotation_quaternion=(-ball(a,e)).to_track_quat('Y','Z');R=r.uniform(.0082,.0112)
    orb('Bump red',(0,0,0),(R,R*.8,R),RED,b,ink=.0016);orb('Bump tip',(0,-R*.62,0),(R*.36,R*.32,R*.48),SEED,b)
solid('head',rash)
stubble=node('Stubble',None,pip.mount);v,g=[],[]
for a,e,r in spots(.105,8,.05,.02):
    p,side,down=ball(a,e,.0018),V((cos(a),sin(a),0)),V((sin(a)*sin(e),-cos(a)*sin(e),-cos(e)));k=len(v);w,l=.0013,r.uniform(.009,.012);v+=[p-side*w,p+side*w,p+down*l+side*w*.4,p+down*l-side*w*.4];g.append((k,k+1,k+2,k+3))
geom('Stubble hairs',v,g,paint('Stubble hair','5E5470'),stubble)
beard=node('Foam beard',None,pip.mount);blobs=[]
for a,e,r in spots(.215,3,.03,.02):
    R=r.uniform(.026,.031);o=orb('Foam',ball(a,e,.002),R,SUDS,beard,wobble=.05,seed=len(blobs));o.data.materials.append(EDGE);m=o.modifiers.new('Outline','SOLIDIFY');m.thickness,m.offset,m.use_flip_normals,m.material_offset,m.material_offset_rim=.0034,1,True,1,1;blobs.append((o,a,e))
EDGE.use_backface_culling=True
STRIPE=.33
def foam(f,q,size=lambda a,e:1.,gone=()):
    """gone: stripes (a, low, high) already shaved."""
    for k,(o,a,e) in enumerate(blobs):key(o,f,scale=0. if any(abs(a-c)<STRIPE and lo<e<hi for c,lo,hi in gone) else max(0,size(a,e))*(1+.035*sin(5*q+1.9*k)))

# ---- Razors. The handle runs up +Z from a flat base, the blades face +Y. The head pivots, like a real one.
LONG=.120;NECK=V((0,0,LONG+.024));EDGE_OUT=.017
class Razor:
    def __init__(self,name,color,heads,face=None,grip=CORAL):
        self.root=r=node(name);loft('Handle',[(.012,.010,0),(.0165,.0125,.006),(.0150,.0115,.045),(.0175,.0130,.090),(.0125,.0100,LONG-.004),(.007,.007,LONG)],color,r)
        for z in (.016,.026,.036):loft('Grip',[(.0168,.0128,z),(.0168,.0128,z+.0045)],grip,r,0)
        tube('Neck',[(0,0,LONG-.004),NECK],.0055,STEEL if color!=RUST else RUST,r,ink=.002);self.heads={}
        for n in heads:
            h=node(name+' '+n,None,r,NECK);old=n=='rusty';box('Head',(0,.0080,0),(.080,.013,.031),RUST if old else color if color!=RUST else MINT,h,.004,.0028);box('Blade bed',(0,.0148,0),(.070,.0016,.022),RUST2 if old else WHITE,h)
            for z in (-.0065,0,.0065):box('Blade',(0,.0158,z),(.067,.0020,.0026),paint('Rusty blade','D98A4A') if old else BLADE,h)
            if old:
                for x,z,s in ((-.030,.008,.006),(-.012,-.009,.005),(.016,.009,.007),(.032,-.004,.005)):orb('Rust spot',(x,.0150,z),(s,.0022,s*.8),paint('Rust light','D4763A',.9,.2),h);orb('Rust spot',(x*.8,.0016,-z),(s,.0022,s*.8),paint('Rust light','D4763A',.9,.2),h)
            self.heads[n]=h
        load=self.load=node('Load',None,self.heads.get('fresh') or h)
        for k,(x,y,z,s) in enumerate(((-.026,.004,0,.015),(0,.0,-.004,.018),(.026,.004,0,.015),(.012,-.006,.004,.013),(-.013,-.006,.004,.013))):o=orb('Load foam',(x,y,z),s,SUDS,load,.0026,.05,k)
        solid(name,r)
        for o in load.children:del o['solid']  # Soft.
        if face:
            q=node('Razor face',None,r);q.rotation_quaternion=Q(Z,pi);self.eyes=googly(q,[(g*.0135,-.0135,.092) for g in(-1,1)],.0125)
            if face=='old':
                for k,(x,z,s) in enumerate(((0,.066,.014),(-.014,.063,.011),(.014,.063,.011),(-.010,.047,.013),(.010,.047,.013),(0,.036,.013),(-.005,.024,.010),(.004,.014,.007))):orb('Beard',(x,-.0135,z),(s,s*.62,s),HAIRY,q,.0022,.08,k)
                for g in(-1,1):orb('Old brow',(g*.0145,-.0215,.1085),(.0125,.0045,.0050),HAIRY,q,.0018).rotation_quaternion=Q((0,1,0),g*.35)
                orb('Old mouth',(0,-.0235,.0605),(.0065,.0022,.0026),INK,q)
            else:tube('New mouth',[(x,-.0143,z) for x,z in bow(0,.074,.0085,-.006,10)],.0017,INK,q)
    def put(self,f,at=AWAY,rot=None,pivot=None,scale=1.,load=0.,**heads):
        key(self.root,f,at,rot or Q(),scale);key(self.load,f,V((0,0,-.022*(1 if load>=0 else -1))),scale=abs(load))
        for n,h in self.heads.items():p,r,s=heads.get(n,(V(),Q(),1. if n==next(iter(self.heads)) else 0.));key(h,f,NECK+p,r@(pivot or Q((1,0,0),.32)),s)
    def shave(self,f,p,out,up,down,scale=1.,load=0.):
        """Blades on the skin at p. down is where the handle goes. Returns where the palm holds it."""
        out,down=out.normalized(),down.normalized();up=(up-out*up.dot(out)).normalized();head=frame3((-out).cross(up),-out,up);z=-down;x=(-out).cross(up);y=z.cross(x).normalized();rot=frame3(y.cross(z),y,z)
        at=p-head@V((0,EDGE_OUT,0))*scale-rot@NECK*scale;self.put(f,at,rot,rot.inverted()@head,scale,load);return at+down*(GLOVE+.003)
razor=Razor('razor',MINT,('fresh','rusty'));old=Razor('old',paint('Tired handle','A89A72',.8,.1),('rusty',),'old',RUST2);new=Razor('new',MINT,('fresh',),'new')
FRONT=Q(Z,pi)  # Blades to the camera.

# ---- The strawberry, 14 cm of attitude. Origin at the base.
berry=node('Strawberry');prof=[(.014,0),(.026,.006),(.041,.028),(.052,.054),(.057,.080),(.053,.101),(.039,.115),(.016,.121)];lathe('Berry',prof,paint('Berry red','F0283F',.25,.30),berry,ink=.004)
wide=lambda z:next(a+(b-a)*(z-y)/(w-y) for (a,y),(b,w) in zip(prof,prof[1:]) if z<=w)
for i,z in enumerate((.020,.038,.056,.074,.092,.106)):
    for k in range(9):
        a=2*pi*(k+.5*(i%2))/9;x,y=wide(z)*sin(a),-wide(z)*cos(a)
        if y<0 and abs(x)<.034 and .040<z<.100:continue
        orb('Berry seed',(x,y,z),(.0036,.0036,.0052),SEED,berry)
for k in range(7):
    a=2*pi*k/7;t=[V((r*sin(a),-r*cos(a),z)) for r,z in((.004,.122),(.026,.129),(.050,.120),(.063,.106))];side=V((cos(a),sin(a),0));w=(.008,.015,.012,.001)
    o=geom('Berry leaf',[p+side*g*s for p,s in zip(t,w) for g in(-1,1)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(3)],paint('Leaf light','7CC98F',.5,.05),berry);o.modifiers.new('Body','SOLIDIFY').thickness=.004;inked(o,.0028)
tube('Berry stem',[(0,0,.118),(.003,0,.138),(.010,0,.152)],.0055,paint('Leaf','4FA37A',.5,.05),berry,ink=.0025)
berry_eyes=googly(berry,[(g*.0185,-.0520,.080) for g in(-1,1)],.0150);berry_lips={n:tube('Berry mouth',[(x,-wide(z)-.0015+.35*abs(x)**1.5,z) for x,z in bow(0,.0525,.0125,h,12)],.0024,INK,berry) for n,h in(('smile',-.008),('sad',.007),('flat',.0001))}
berry_brow=[tube('Berry brow',[(g*.0185-.011,-.0605,0),(g*.0185+.011,-.0605,0)],.0024,INK,berry) for g in(-1,1)];solid('berry',berry)
# ---- Shaving cream, a tap over a bowl, the shave counter and the ballot box.
def wrapped(body,z,size,r,root,color):
    t=text(body,(0,0,0),size,color,depth=0);bpy.context.view_layer.update();flat=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(t)
    for v in flat.vertices:a=v.co.x/r;v.co=(r*sin(a),-r*cos(a),z+v.co.y)
    node(body,flat,root)
can=node('Shaving cream');lathe('Can',[(.036,0),(.039,.006),(.039,.128),(.033,.140),(.020,.146)],CORAL,can,ink=.0035);lathe('Can label',[(.0395,.030),(.0395,.106)],PAPER,can);lathe('Can cap',[(.018,.145),(.018,.160),(.014,.164)],WHITE,can,ink=.003);tube('Can spout',[(0,0,.158),(-.034,0,.160)],.0065,WHITE,can,ink=.0025)
wrapped('SHAVING',.079,.0152,.0400,can,LETTER);wrapped('CREAM',.052,.0190,.0400,can,CORAL);solid('can',can)
GOLD=paint('Gold','F3C27A',.3,.16);SINK=V((0,-.50,COUNTER));tap=node('Tap');SPOUT=V((0,.02,.385))
solid('tap',tube('Tap pipe',[(-.215,.02,.0),(-.215,.02,.33)]+[(-.1325-.0825*cos(pi*k/14),.02,.37+.085*sin(pi*k/14)) for k in range(15)][:8]+[(-.10,.02,.450),(-.05,.02,.445),(-.012,.02,.425),(0,.02,.385)],.019,GOLD,tap,ink=.0035),lathe('Tap foot',[(.040,0),(.040,.016),(.026,.024)],GOLD,tap,(-.215,.02,0),ink=.0035),lathe('Tap lip',[(.026,0),(.026,.020)],GOLD,tap,SPOUT-Z*.008,ink=.003))
handle=node('Tap handle',None,tap,(-.215,-.008,.22));orb('Tap knob',(0,-.012,0),(.020,.012,.020),GOLD,handle,ink=.003);orb('Hot dot',(0,-.025,0),(.010,.003,.010),RED,handle)
solid('bowl',lathe('Bowl',[(.075,.001),(.110,.030),(.140,.095),(.132,.095),(.100,.036),(.060,.012)],paint('Porcelain','FFF1E6',.25,.2),tap,ink=.004))
WATER=paint('Tap water','7FD0F5',.1,.45);streams=[loft('Stream',[(1,1,0),(.86,1,.33),(1.08,1,.66),(1,1,1)],WATER,None,0) for _ in range(2)]
card=node('Shave counter');box('Page',(0,0,.105),(.190,.016,.210),PAPER,card,.006,.0045);box('Header',(0,-.0085,.180),(.184,.002,.052),paint('Razor teal','2FA79B'),card);text('SHAVES',(0,-.0102,.180),.036,WHITE,card,0);digits=[text(str(k),(0,-.0092,.076),.150,LETTER,card,0) for k in range(1,8)];solid('card',card)
vote=node('Ballot box');blue=paint('Ballot blue','5B7BE0',.5,.2)
for n,at,size in(('front',(0,-.060,.070),(.150,.008,.140)),('back',(0,.060,.070),(.150,.008,.140)),('left',(-.071,0,.070),(.008,.112,.140)),('right',(.071,0,.070),(.008,.112,.140)),('lid',(0,-.037,.146),(.160,.058,.012)),('lid',(0,.037,.146),(.160,.058,.012))):solid('box',box('Box '+n,at,size,blue,vote,.002,.0032))
box('Vote label',(0,-.0648,.070),(.124,.0012,.066),PAPER,vote);text('VOTE',(0,-.0660,.070),.045,LETTER,vote,0)
slip=node('Ballot');solid('ballot',box('Slip',(0,0,.050),(.076,.003,.100),PAPER,slip,.0005,.0025));tick=[(-.018,-.0030,.066),(-.006,-.0030,.050),(.020,-.0030,.084)];tube('Tick',tick,.0040,paint('Razor teal','2FA79B'),slip)
steamy=Bits(lambda k:orb('Steam',(0,0,0),.020,WHITE,None,.0035,.10,k),18);bits=Bits(lambda k:orb('Foam bit',(0,0,0),.010+.002*(k%3),SUDS,None,.0022,.05,k),16)

# ---- A close look at the skin: a wall of it facing -Y, thick hairs that grow down, and the razor five times bigger.
MAC=V((40,0,0));mac=node('Close skin',None,None,MAC);BIG=5.
box('Skin wall',(0,.25,0),(9,.5,7),paint('Close skin','FFC4AB',.6,.22),mac)
area('Close key',MAC+V((-1.5,-2.4,2.0)),MAC,110,.7,'FFE6D2');area('Close fill',MAC+V((1.8,-2.0,-.6)),MAC,34,1.2,'FF9FB4')
hairs,zits=[],[];r=random.Random(12);bend=[V((0,-.022*sin(pi*k/9),-.170*k/9)) for k in range(10)]
for i in range(11):
    for k in range(-6,7):
        x,z=k*.172+(.086 if i%2 else 0)+r.uniform(-.014,.014),-.76+.150*i+r.uniform(-.014,.014)
        o=geom('Pore',[(x+.026*cos(2*pi*n/20),-.0015,z+.021*sin(2*pi*n/20)) for n in range(20)],[tuple(range(20))],paint('Pore','F09A86'),mac)
        h=tube_mesh('Hair',bend,.0145,paint('Hair','3A2440'));h.parent=mac;h.location=(x,-.004,z);inked(h,.003);strip=abs(x)<.205;hairs.append((h,x,z,r.uniform(-.13,.13),strip))
        if strip:
            b=node('Big bump',None,mac,(x,0,z));s=r.uniform(.052,.062);orb('Big halo',(0,-.001,0),(1.55*s,.004,1.45*s),paint('Sore edge','FFB0A8'),b);orb('Big halo',(0,-.003,0),(1.25*s,.004,1.18*s),paint('Sore','FF7F7C'),b);orb('Big red',(0,0,0),(s,s*.85,s),RED,b,ink=.006)
            face=node('Bump face',None,b);face.rotation_quaternion=Q(Z,-.30)
            for g in(-1,1):orb('Bump eye',(g*.36*s,-.80*s,.10*s),(.16*s,.09*s,.20*s),INK,face);tube('Bump brow',[(g*.14*s,-.92*s,.30*s),(g*.60*s,-.78*s,.52*s)],.075*s,INK,face)
            tube('Bump mouth',[(x_*s,-.88*s,z_*s) for x_,z_ in bow(0,-.40,.24,.14,10)],.065*s,INK,face);zits.append((b,z))
def macro(f,q,line,way,flop=None,pop=0.,rise=0.):
    """line is the height of the blades, way +1 for up or -1 for down. flop: stiff 0 to soft 1."""
    for h,x,z,j,strip in hairs:
        lean,size=.50+j+.05*sin(3*q+9*x),1.
        if flop is not None:g=ease(flop*1.5-.25*(1+z));lean=1.50+j*.8+(.22+j*.5-1.50-j*.8)*g+.42*sin(11*q+5*x)*g*(1-g)*4*.5+.035*sin(4*q+7*x)
        elif strip:
            d=(z-line)*way
            if way>0:
                near=ease((.36-d)/.24);lean+=(2.25-lean)*near
                if d<.10:size=.14
                if d<-.12:size,lean=.40,1.9+j+.10*sin(9*q+z*20)
            else:
                lean+=(.16-lean)*ease((.30-d)/.18)
                if d<.10:size=.10
                if d<-.06:size=0.
        key(h,f,rotation=Q((1,0,0),-lean),scale=float(size))
    for k,(b,z) in enumerate(zits):
        g=0. if way<0 or flop is not None or z>line-.13 else .34*ease((line-.13-z)/.18);g+=(1-g)*ease((pop-.05*(k%4)-.10*max(0,z+.3))/.16) if pop else 0.;key(b,f,scale=float(g*(1+.06*sin(14*q+2*k))))
    if flop is not None:return razor.put(f)
    razor.shave(f,MAC+V((0,-.004,line)),V((0,-1,0)),Z,V((.10,-.46,-.88)),BIG,.8*(1 if way<0 else -1))

world=lambda p:pip.mount.matrix_world@V(p)
turned=lambda v:pip.mount.matrix_world.to_3x3()@V(v)
def swipe(f,k,a,e,load,down):
    """The razor on his jaw at (a, e), held in glove k."""
    n=turned(ball(a,e)).normalized();up=turned((-sin(a)*sin(e),cos(a)*sin(e),cos(e)));goal=razor.shave(f,world(ball(a,e,.003)),n,up,V(down),load=load);got=pip.hand(k,f,goal,elbow=(.62*(1 if k=='L' else -1),-.10,1.05));assert (got-goal).length<.003,(f,'razor out of reach',(got-goal).length)
def steam(f,q,rate=5.5,low=.02):
    for k in range(10):
        g=1 if k%2 else -1;a=(q*rate/6+(k//2)/5+.1*(k%2))%1;steamy.put(f,pip.around(g*1.35,low,HEAD+.035+.055*a)+V((g*.018*sin(7*a+k),0,.24*a)),Q(),(.55+1.25*a)*min(1,(1-a)*3.5))
def splash(f,t,at,rate=44,seed=2,life=.42,fast=1.):
    r=random.Random(seed)
    for k in range(int((t+life)*rate)+1):
        a=r.uniform(0,2*pi);v=V((cos(a)*r.uniform(.3,.9),-r.uniform(.25,.7),r.uniform(.2,1.2)))*fast;o=at+V((cos(a)*.10,-.02,r.uniform(-.05,.05)));age=t-(k/rate-life)
        if 0<=age<life and falling(o,v,age).z>COUNTER+.11:drips.put(f,falling(o,v,age),scale=1.5*min(1,(life-age)*7))
hop=lambda t,h=.03,d=.22:h*max(0,4*span(t,0,d)*(1-span(t,0,d)))
stood=lambda turn,half:Z*half*abs((turn@V((1,0,0))).z)  # Lift a leaning base so its low edge stays on the counter.
def crouch(f,q,low=.43,lean=.10,**k):return pip.stand(f,q,lean=lean,low=low,**k)
class Now:
    """What this frame uses. Everything left out is parked."""
    def __init__(self,f):self.f=f;self.k={}
    def set(self,**k):self.k.update(k)
    def fruit(self,at,rot=None,look=(0,0),mouth='smile',brow=0,scale=1.25,lids=1.):self.k['berry']=(V(at),rot or Q(),scale);self.k['fruit']=look,mouth,brow,lids
    def done(self):
        f,g=self.f,self.k.get;park=AWAY,Q(),1.
        for n,o in dict(berry=berry,can=can,card=card,box=vote,slip=slip).items():key(o,f,*g(n,park))
        look,mouth,brow,lids=g('fruit',((0,0),'smile',0,1.));gaze(f,berry_eyes,*look,lids)
        for n,o in berry_lips.items():key(o,f,scale=float(n==mouth))
        for s,o in zip((-1,1),berry_brow):key(o,f,V((0,0,.1015+.004*abs(brow)+s*.0185*sin(.45*brow*s))),Q((0,1,0),.45*brow*s))
        key(tap,f,SINK if g('tap') else AWAY)
        for o,(at,w,d,h) in zip(streams,g('water',((AWAY,1.,1.,1.),)*2)):key(o,f,V(at),scale=(w,d,h))
        for k,o in enumerate(digits,1):key(o,f,scale=float(k==g('day',0)))
        for o,n in((rash,'rash'),(stubble,'stubble'),(beard,'foam')):key(o,f,scale=float(g(n,0)))
        steamy.done(f);bits.done(f)
RISE=lambda q:-.18+.20*(q-starts[20])/(starts[24]-starts[20]) if q<starts[24] else .02+.28*(q-starts[24])/(starts[28]-starts[24])
def pose(j,t,u,f,q):
    p=pip;pts={};b=sin(2.1*q);n=Now(f);day2=q>=starts[35];set_clock(dial,f,(7*60+35 if day2 else 8*60+5)+q/2);show(wall,f,False);free=lambda:(p.hand('L',f),p.hand('R',f));throb=1+.006*sin(11*q)
    mine=old_=new_=False
    if j in('against','going','bumps','soft','grows'):
        m=p.stand(f,q);p.look(f);free();p.face(f,q);mine=True
        if j=='soft':
            macro(f,q,0,1,flop=ease((t-.12)/.85)*1.3)
            for k in range(9):
                a=(t*.62+.37*k)%1;x=-.42+.105*k+.012*sin(9*a+k);drips.put(f,MAC+V((x,-.030,.66-1.35*a*a-.10*a)),scale=5.2+.8*(k%3))
        elif j=='grows':line=.50-.62*ease((t+.10)/1.0);macro(f,q,line,-1);pts['arrow']=MAC+V((-.36,0,.05))
        else:
            gone=.34+3.4*max(0,t-.02)**1.3 if j=='bumps' else 0;macro(f,q,(.30+gone if j=='bumps' else RISE(q)),1,pop=t+.07 if j=='bumps' else 0.)
            if j!='bumps':pts['arrow']=MAC+V((-.36,0,.05) if j=='against' else (-.30,0,.12))
    elif j=='hook':
        g=ease((t-.45)/.3)-ease((t-1.15)/.3);m=crouch(f,q,low=.365);p.look(f,.05*sin(3*q)-.26*g,-.17,.05*sin(5.5*q));h=p.hand('L',f,(.192,-.50,COUNTER+GLOVE+.004+.012*max(0,sin(9*q))),elbow=(.62,-.05,1.36));p.hand('R',f,(-.50,-.20,1.10),elbow=(-.62,-.05,1.2))
        p.face(f,q,mouth='wobble',brow=1,glance=(-.014*g,-.010*g),wide=1.10,blush=0);n.set(rash=throb);r=Q((0,1,0),.10+.07*sin(9*q))@FRONT;razor.put(f,h+Z*(GLOVE+.003)+stood(r,.012),r);mine=True
        lean=Q((0,1,0),.07*sin(6*q));n.fruit(V((-.158,-.55,COUNTER+hop((q+.05)%.8,.016)))+stood(lean,.02),lean,(.9,.6),'smile')
    elif j=='now':
        e=ease(t/.25);m=p.stand(f,q,lean=.03);p.look(f,.30-.55*ease((t-.02)/.55),-.16,.05*sin(6*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,V((g*(.250+.012*sin(13*t)),-.20,1.56-.05*(1-e)+.012*sin(11*t+g))))
        p.face(f,q,mouth='oh',brow=1,wide=1.16,glance=(0,-.012),blush=0);n.set(rash=throb)
    elif j=='twin':
        w=.05*sin(8*t);m=p.stand(f,q,lean=.02);p.look(f,.30,-.12,.05+.04*sin(8*t));h=p.hand('L',f,(.285,-.22,1.500+.006*sin(8*t)));p.hand('R',f)
        p.face(f,q,mouth='sad' if t>.35 else 'flat',brow=.9,glance=(.018,-.006),wide=1.05,blush=0);n.set(rash=throb);n.fruit(h+Z*(GLOVE+.004),Q((0,1,0),w),(-1,.25),'smile',scale=1.28)
    elif j in('up','down','swipe'):
        m=p.stand(f,q,lean=.02);n.set(foam=1);mine=True
        if j=='up':
            e=-.98+.66*ease((t+.10)/.80);p.look(f,.10,-.30,.03*sin(5*t));p.hand('L',f);p.face(f,q,eyes='open',mouth='smile',brow=-.35,glance=(-.010,-.004),blush=0);swipe(f,'R',-.70,e,-.9,(-.16,-.60,-.78));foam(f,q,gone=[(-.70,-2,e+.08)]);pts['arrow']=p.mount.matrix_world.translation+V((-.262,0,-.055))
        else:
            first=j=='down';side=-.70 if first else .64;hold='R' if first else 'L';d=(-.16 if first else .16,-.60,-.78);v=ease((t+.10)/.72) if first else ease((t+.08)/.62);e=-.34-.66*v+(.12*ease((t-.60)/.4) if not first else 0)
            p.look(f,.10 if first else -.10,-.30,.03*sin(5*t));p.hand('L' if first else 'R',f);p.face(f,q,eyes='open' if first else 'happy',mouth='smile',brow=.2,glance=(-.010,-.004) if first else (0,0),blush=0);lead=-.34-.66*v
            swipe(f,hold,side,min(e,-.34),.9*ease(v*3),d);foam(f,q,gone=[(side,lead-.08,2)]+([] if first else [(-.70,-2,2)]));pts['arrow']=p.mount.matrix_world.translation+V((-.262 if first else .262,0,-.055))
    elif j=='closer':
        w=12*t;m=p.stand(f,q,lean=.02);p.look(f,.16*sin(3.2*t),-.16,.07*sin(6*t));p.hand('R',f,p.touch(-.125+.010*cos(w),-.085+.022*sin(w),.008));p.hand('L',f,p.touch(.125+.010*cos(w),-.085+.022*sin(w+1.5),.008))
        p.face(f,q,eyes='happy',mouth='grin' if t>.4 else 'smile',blush=1.1)
    elif j=='burn':
        m=p.stand(f,q,lean=.03);p.look(f,.07*sin(7*t)+.010*sin(31*t),-.20,.05*sin(9*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,V((g*(.262+.020*sin(26*t)),-.22,1.545+.020*sin(26*t+1.2))))
        p.face(f,q,eyes='shut',mouth='wobble',brow=1.1,blush=0);n.set(rash=1+.012*sin(16*t));steam(f,q,11,-.02)
    elif j=='water':
        w=2*pi*t/.52;up=.5+.5*cos(w);m=p.stand(f,q,lean=.08);p.look(f,.04*sin(5*t),.02-.10*up,.05*sin(4*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,p.touch(g*.115,-.105,.010+.045*(1-up)))
        p.face(f,q,eyes='happy',mouth='smile',beads=1,blush=1);n.set(stubble=1);splash(f,t,world((0,-HEAD-.05,-.10)));steam(f,q,5,.03)
    elif j=='foam':
        w=11*t;m=p.stand(f,q,lean=.02);p.look(f,.05+.05*sin(w*.5),-.20,.05*sin(w*.5));h=p.hand('L',f,(.236,-.29,1.430+.006*sin(7*t)));sweep=1.7-3.6*ease((t+.18)/1.0)
        p.hand('R',f,p.touch(-.110+.012*cos(w),-.100+.022*sin(w),.045));n.set(stubble=1,foam=1);foam(f,q,lambda a,e:ease((a-sweep)*3.2)*(1+.10*exp(-abs(a-sweep)*3)));tilt=Q((0,1,0),.06*sin(w*.7));n.set(can=(h+Z*(GLOVE+.003)+stood(tilt,.045),tilt,1.22))
        p.face(f,q,eyes='open' if t<.75 else 'happy',mouth='smile' if t<.6 else 'grin',blush=0)
    elif j=='rinse':
        s=.018*sin(15*t);m=p.stand(f,q,lean=.12);p.look(f,-.02,.26,.04*sin(5*t));at=SINK+SPOUT;d=V((.93,.05,-.34)).normalized();hit=at+V((s,-.004,-.130+.010*sin(30*t)));head=V((0,-.94,.34)).normalized()
        goal=razor.shave(f,hit,-head,-d,d,load=.7*(1-ease(t/.45))+.01);got=p.hand('L',f,goal,elbow=(.62,-.10,1.05));assert (got-goal).length<.003,(f,'tap',(got-goal).length);p.hand('R',f);p.face(f,q,mouth='smile',glance=(0,-.015));mine=True
        pulse=1+.10*sin(40*t);n.set(tap=1,water=((V((0,at.y,hit.z+.032)),.0185*pulse,.0160,(at-hit).z-.037),(V((.0,at.y-.004,COUNTER+.022)),.028*(2-pulse),.014,hit.z-COUNTER-.064)));splash(f,t,hit+V((0,-.02,.0)),24,5,.34,.75)
        r=random.Random(9)
        for k in range(16):
            age=t-(k/16-.30);v=V((r.uniform(-.5,.3),-r.uniform(.15,.45),r.uniform(.1,.6)))
            if 0<=age<.42:bits.put(f,falling(hit+V((r.uniform(-.03,.03),-.02,0)),v,age),Q(),1.25*min(1,(.42-age)*6))
    elif j=='blade':
        m=p.stand(f,q,lean=.02);p.look(f,.16,.10,.04*sin(5*t));h=p.hand('L',f,(.075,-.40,1.350+.005*sin(7*t)),elbow=(.60,-.20,1.05));p.hand('R',f);p.face(f,q,mouth='oh' if t<.40 else 'smile',glance=(.006,-.016),wide=1.05);mine=True
        a=max(0,t-.10);off=V((.78*a,.0,1.25*a-3.6*a*a));c=span(t,.22,.46);snap=.010*exp(-9*max(0,t-.46))*sin(38*max(0,t-.46));tilt=FRONT@Q((0,1,0),.05*sin(8*t))
        razor.put(f,h+Z*(GLOVE+.003)+stood(tilt,.012),tilt,Q((1,0,0),.10),1.35,rusty=(off,Q((0,1,0),7*a),float(off.z>-.42)),fresh=(V((0,0,.34*(1-c*c)+snap)),Q(),float(t>=.20)))
    elif j=='seven':
        k=5 if q<starts[69] else 6 if q<starts[70] else 7;since=q-starts[{5:68,6:69,7:70}[k]];k=k if q>=starts[68] else 1+int(4*t/(starts[68]-starts[67]));m=crouch(f,q);p.look(f,.10*sin(3*t),.02,.05*sin(6*t))
        free();p.face(f,q,mouth='smile',glance=(-.006,-.016));rock=Q((0,1,0),.06*sin(26*max(0,since))*exp(-5*max(0,since))+.012*sin(6*q));n.set(card=(V((-.055,-.72,COUNTER))+stood(rock,.096),rock,1.),day=k)
        r=Q((0,1,0),.07*sin(9*q))@FRONT;new_=True;new.put(f,V((.119,-.72,COUNTER+hop(since,.016,.18)))+stood(r,.018),r,scale=1.25);gaze(f,new.eyes,-.8,.2)
    elif j in('old','vote'):
        m=crouch(f,q);p.look(f,(-.16 if j=='old' else -.05)+.03*sin(5*t),.10,.06);p.face(f,q,mouth='flat',brow=.6 if j=='old' else -.4,glance=(-.010,-.015));free();old_=True
        r=Q((0,1,0),(.045 if j=='old' else .03)*sin(5.5*q))@FRONT
        if j=='old':
            old.put(f,V((-.116,-.72,COUNTER))+stood(r,.024),r,Q((1,0,0),.22+.05*sin(21*t)),1.46);gaze(f,old.eyes,-.9,.1,.55);new_=True;r=Q((0,1,0),-.06*sin(9*q))@FRONT;new.put(f,V((.122,-.72,COUNTER+hop((t+.1)%.4,.018,.3)))+stood(r,.024),r,scale=1.46);gaze(f,new.eyes,.9,.1)
        else:
            old.put(f,V((-.105,-.72,COUNTER))+stood(r,.024),r,Q((1,0,0),.22),1.62);gaze(f,old.eyes,-.9,-.1,.55);c=ease((t-.05)/.26);w=.05*sin(9*t)*(1-c);n.set(box=(V((.085,-.70,COUNTER)),Q(),1.),slip=(V((.085,-.70,COUNTER+.225-.110*c+.003*sin(14*t))),Q((0,1,0),w),1.))
    elif j=='smooth':
        w=9*t;m=p.stand(f,q,lean=-.01);p.look(f,-.20+.34*ease(t/.9),-.18,.06*sin(5*t));p.hand('R',f,p.touch(-.128+.008*cos(w),-.075+.024*sin(w),.008));p.hand('L',f);p.face(f,q,eyes='happy',mouth='smile' if t<.45 else 'grin',blush=1.12)
        for k,x,z in(('a',.135,-.085),('b',-.04,-.135),('c',.185,.03)):pts[k]=world(V((x,-.16,z)))
    elif j in('jealous','back'):
        m=crouch(f,q);g=ease((t-.25)/.35) if j=='jealous' else 1;p.look(f,-.34*g+.02*sin(4*t),-.02+.10*g,.05*sin(5*t));p.hand('L',f);p.hand('R',f);p.face(f,q,eyes='open',mouth='grin' if g<.4 else 'flat',brow=.7*g,glance=(-.016*g,-.013*g),blush=1.1)
        r=Q((0,1,0),.06*sin(7*q))@Q(Z,.30);at=V((-.150 if j=='jealous' else -.105,-.56 if j=='jealous' else -.62,COUNTER+hop((t+.06)%.36,.010,.3)));n.fruit(at+stood(r,.02),r,(.75,1),'sad',1,1.42)
    else:
        up=ease(t/.22);w=sin(11*t)*up;m=p.stand(f,q,lean=.02);p.look(f,.03,.02,.07*sin(5.5*t))
        p.hand('R',f,p.idle['R'].lerp(V((-.285+.035*w,-.20,1.60+.008*abs(w))),up));h=p.hand('L',f,(.262,-.28,1.300+.006*b))
        p.face(f,q,eyes='open' if t<.55 else 'happy',mouth='grin',blush=1.12,wide=1.05);r=Q((0,1,0),.16+.06*w)@FRONT;razor.put(f,h+Z*(GLOVE+.003)+stood(r,.012),r);mine=True
    if not mine:razor.put(f)
    if not old_:old.put(f)
    if not new_:new.put(f)
    n.done();return m,pts
YEL,ICE,BAD,PEACH='#ffe183','#8fe9e0','#ff7b7b','#ffb59e'
near=((.0,-1.75,1.68),(.0,0,1.640),54);left=((-.045,-1.50,1.64),(-.045,0,1.650),54);right=((.045,-1.50,1.64),(.045,0,1.650),54);mid=((.02,-2.35,1.62),(.02,0,1.45),50)
wide=((0,-1.75,1.68),(0,0,1.640),47);low=((0,-1.95,1.36),(0,0,1.100),54);props=((0,-1.75,1.25),(0,0,1.075),50)
side=lambda x,y,z,ax,az,lens:(MAC+V((x,y,z)),MAC+V((ax,0,az)),lens)
shots=[(0,'hook','WRONG WAY',BAD,*low),(6,'now','UH OH',BAD,*wide),(10,'twin','TWINS',YEL,(.075,-1.72,1.68),(.075,0,1.635),52),(13,'up','GOING UP',BAD,*left),(16,'closer','SO SMOOTH?',YEL,(0,-1.95,1.68),(0,0,1.625),54),
 (20,'against','AGAINST THE HAIR',BAD,*side(-.75,-2.2,.10,0,.10,50)),(24,'going','WRONG WAY',BAD,*side(-.95,-1.75,.25,-.03,.17,52)),(28,'bumps','BUMPS!',BAD,*side(-.55,-1.9,.12,0,.08,52)),(32,'burn','RAZOR BURN',BAD,*wide),
 (35,'water','1. WARM WATER',ICE,*near),(40,'soft','SOFT HAIR',ICE,*side(-.80,-1.9,.12,0,.08,52)),(45,'foam','2. SHAVING CREAM',PEACH,(.045,-1.75,1.67),(.045,0,1.625),54),(50,'down','3. GO DOWN',ICE,*left),(55,'grows','WITH THE HAIR',ICE,*side(-.75,-2.2,.10,0,.10,50)),
 (57,'rinse','4. RINSE',ICE,(.03,-2.15,1.50),(.03,0,1.360),56),(60,'swipe','EVERY SWIPE',ICE,*right),(63,'blade','5. NEW BLADE',YEL,(.06,-1.70,1.66),(.06,0,1.590),52),(67,'seven','5 TO 7 SHAVES',YEL,*props),
 (72,'old','YOURS',BAD,*props),(76,'vote','OLD ENOUGH',YEL,*props),(78,'smooth','SMOOTH!',PEACH,(-.03,-1.6,1.67),(-.03,0,1.655),53),(83,'jealous','JEALOUS',YEL,(-.03,-1.85,1.32),(-.03,0,1.100),54),(87,'back','GIVE IT BACK',YEL,(-.06,-1.55,1.22),(-.06,0,1.055),49),(90,'follow','FOLLOW FOR MORE',PEACH,*mid)]
shoot(shots,('closer',lambda e,a,u:(e+V((0,.42*ease(u),0)),a+V((0,0,.030*ease(u))))),pose)
