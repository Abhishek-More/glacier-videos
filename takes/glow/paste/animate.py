import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
INK,WHITE,LETTER=paint('Face ink','0B0714'),paint('Face white','FFFFFF'),paint('Aubergine ink','2A1838');PAPER=paint('Label','FFF6E8');GOLD=paint('Gold','F3C27A',.3,.16);WATER=paint('Tap water','7FD0F5',.1,.45)
CHALK,MINT,CORAL,TEAL=paint('Paste white','FFFBF0',.75,.62),paint('Paste mint','2FC9AC',.75,.40),paint('Coral','FF6F61'),paint('Treatment teal','2FB3A4',.35,.25);CREAM=paint('Cream','FFFDF6',.32,.5)
RED,SORE=paint('Pimple red','F2384C',.18,.30),paint('Sore skin','FFA9A2');tone=lambda h:V(rgb(h)[:3])
ball=lambda a,e,d=0:V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*(HEAD+d)  # Angles on the head: a is round to his left, e is up.
world=lambda p:pip.mount.matrix_world@V(p)
def own(p):bpy.context.view_layer.update();return pip.o['Move climber'].matrix_world.inverted()@world(p)
hop=lambda t,h=.03,d=.22:h*max(0,4*span(t,0,d)*(1-span(t,0,d)))
said=lambda k,q:q-starts[k]  # Seconds since a word began.
sway=lambda a:Q((0,1,0),a)
stood=lambda a,half:Z*half*abs(sin(a))  # Lift a leaning base so its low edge stays on the counter.

# ---- The pimple is on his left cheek, screen right. Built one unit wide, facing -Y.
SPOT=on_head(.127,-.099);OUT=SPOT.normalized();DEEP=.82
def pimple(name,root,at,mat):
    o=node(name,None,root,at);orb('Pimple body',(0,0,0),(1,DEEP,1),mat,o,ink=.075);orb('Pimple glint',(-.42,-.70,.42),(.13,.06,.19),WHITE,o).rotation_quaternion=Q((0,1,0),.6);return o
zit=pimple('Pimple',pip.mount,SPOT,RED);zit.rotation_quaternion=(-SPOT).to_track_quat('Y','Z')
RIGHT=(V((1,0,0))-OUT*OUT.x).normalized();UP=OUT.cross(RIGHT);UP=UP if UP.z>0 else -UP
def patch(size,lift):
    v=[OUT*(HEAD+lift)]+[(OUT*cos(size*i/8)+(RIGHT*cos(2*pi*k/48)+UP*sin(2*pi*k/48))*sin(size*i/8))*(HEAD+lift) for i in range(1,9) for k in range(48)]
    return geom('Patch',v,[(0,k+1,(k+1)%48+1) for k in range(48)]+[(1+48*i+k,1+48*(i+1)+k,1+48*(i+1)+(k+1)%48,1+48*i+(k+1)%48) for i in range(7) for k in range(48)],SORE,node('Sore',None,pip.mount),smooth=True).parent
sores=[patch(.014*k,.0010+.00004*k) for k in range(12,36)]
def spot(f,R=0.,heat=0.,halo=1.25):
    """R is its radius in metres. heat 0 is a plain pimple, 1 is very irritated."""
    key(zit,f,scale=R);want=max(0,min(len(sores)-1,round((R*halo+.004)/HEAD/.014)-12)) if R>.004 else -1
    for k,o in enumerate(sores):key(o,f,scale=float(k==want))
    for m,a,b in((RED,'F0777C','EC0F2F'),(SORE,'FFCFC8','FF6F70')):
        c=(*tone(a).lerp(tone(b),min(1,heat)),1);n=m.node_tree.nodes;i=n['Principled BSDF'].inputs if 'Principled BSDF' in n else n['Emission'].inputs
        for k in((('Base Color','Emission Color') if m==RED else ('Color',))):i[k].default_value=c;i[k].keyframe_insert(data_path='default_value',frame=f)
    pip_blush=float(R<.004)
    for o in pip.parts[1]['cheek']:key(o,f,scale=pip_blush*BLUSH[0])
BLUSH=[1.]

# ---- One blob of mint striped toothpaste, dried and cracked. One unit wide, pointing up +Z.
paste=node('Paste');TALL=.92
def crust(t,h,d=1.):
    p=((0,.90),(.10,1.02),(.26,.98),(.44,.84),(.62,.62),(.78,.40),(.90,.20),(1.,.04));r=next(a+(b-a)*(h-x)/(y-x) for (x,a),(y,b) in zip(p,p[1:]) if h<=y)
    r*=(1+.10*cos(6*t-7*h))*(1+.045*sin(3*t+9*h)*sin(5*t+1));return V((r*cos(t)+.16*h*h,r*sin(t)-.05*h,TALL*h+.03*sin(4*t+2)*(h>.05)))*d
n,m=72,22;blob=geom('Paste blob',[crust(2*pi*k/n,j/m) for j in range(m+1) for k in range(n)],[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(m) for k in range(n)]+[tuple(range(n))[::-1],tuple(range(m*n,m*n+n))],CHALK,paste,smooth=True)
blob.data.materials.append(MINT)
for k,poly in enumerate(blob.data.polygons):
    if k<n*m:poly.material_index=int(cos(6*2*pi*(k%n+.5)/n-7*(k//n+.5)/m)<-.25)
inked(blob,.060);r=random.Random(4)
for k in range(9):
    t,h=2*pi*k/9+r.uniform(-.2,.2),r.uniform(.12,.45);line=[]
    for _ in range(5):line.append(crust(t,h,1.012));t+=r.uniform(-.17,.17);h+=.075
    tube('Paste crack',line,.017,paint('Crack line','7C8F8B'),paste)
for k in range(13):t=2*pi*k/13+r.uniform(-.1,.1);orb('Crumb',V((1.03*cos(t),1.03*sin(t),.03)),r.uniform(.07,.13),(CHALK,MINT,CHALK)[k%3],paste,.035,.16,k)
solid('head',zit,paste)
smear=node('Smear',None,pip.mount)  # What it leaves on the skin around the spot.
for k,(da,de,w,h) in enumerate(((-.33,.24,.055,.034),(-.16,-.36,.08,.042),(.12,-.35,.05,.03),(.05,.36,.12,.05),(.34,.24,.06,.04))):
    ph=random.Random(k).uniform(0,6);ring=[(t,1+.13*sin(3*t+ph)+.09*sin(5*t+2*ph)) for t in [2*pi*j/36 for j in range(36)]];v=[ball(.958+da,-.568+de,.0044)]+[ball(.958+da+w*g*c*cos(t),-.568+de+h*g*c*sin(t),.0044) for c in(.35,.7,1) for t,g in ring]
    geom('Smear patch',v,[(0,1+i,1+(i+1)%36) for i in range(36)]+[(1+36*(j-1)+i,1+36*j+i,1+36*j+(i+1)%36,1+36*(j-1)+(i+1)%36) for j in(1,2) for i in range(36)],MINT if k in(1,3) else CHALK,smear,smooth=True)
ON=lambda R:OUT*(HEAD+R*DEEP*.70)
def on_cheek(f,R,size=.80,scale=1.):
    bpy.context.view_layer.update();q=pip.mount.matrix_world.to_quaternion();key(paste,f,world(ON(R)),q@OUT.to_track_quat('Z','Y'),R*size*scale)
crumbs=Bits(lambda k:orb('Crumb',(0,0,0),.0062+.0018*(k%3),(CHALK,MINT)[k%2],None,.0018,.16,k),26)
for o in crumbs.all:solid('flakes',o)
def shed(f,t,rate,R,seed=5,power=1.,life=.75):
    """Crumbs drop off the dried paste."""
    for k in range(int((t+life)*rate)+1):
        age=t-(k/rate-life);r=random.Random(31*k+seed)
        if 0<=age<life:crumbs.put(f,clear(falling(world(OUT*(HEAD+R*1.55)+V((r.uniform(-.03,.02),-.012,r.uniform(-.045,.0)))),V((r.uniform(-.10,.30),-.30,r.uniform(.05,.45)))*power,age),.014),Q((1,.4,.3),7*age+k),min(1,(life-age)*6))

# ---- Small faces for the props.
class Look:
    def __init__(self,root,at,r,gap,w,tilt=0.):
        o=self.root=node('Look',None,root,at);o.rotation_quaternion=Q((1,0,0),-tilt);self.r=r;self.eyes=[];self.brow=[]
        for g in(-1,1):
            e=node('Eye',None,o,(g*gap,0,0));orb('Eye white',(0,0,0),(r,r*.42,r*1.15),WHITE,e,ink=r*.16);q=orb('Pupil',(0,-r*.36,0),(r*.58,r*.24,r*.70),INK,e);orb('Eye glint',(-r*.18,-r*.20,r*.28),(r*.20,r*.1,r*.22),WHITE,q);self.eyes.append((e,q))
            b=node('Brow',None,o,(g*gap,-r*.35,r*1.75));tube('Brow line',[(-r*.62,0,0),(r*.62,0,0)],r*.15,INK,b);self.brow.append((g,b));orb('Cheek',(g*(gap+r*1.15),-r*.06,-r*1.50),(r*.52,r*.12,r*.30),paint('Blush','FFB3A6'),o)
        z=-r*1.95;line=lambda p:tube('Prop mouth',[(x,-r*.18,y) for x,y in p],r*.17,INK,o)
        self.lips=dict(smile=line(bow(0,z,w,-w*.55,12)),sad=line(bow(0,z-w*.3,w,w*.5,12)),wobble=line([(w*(k/8-1),z+w*.16*sin(k*1.1)) for k in range(17)]),oh=orb('Prop mouth',(0,-r*.12,z),(w*.42,r*.14,w*.55),INK,o))
    def put(self,f,mouth='smile',x=0.,z=0.,brow=0.,lids=1.):
        blink=max(0,1-abs((f/fps+self.r*70)%2.3-1)/.09);r=self.r
        for e,q in self.eyes:key(e,f,scale=(1,1,max(.1,lids*(1-.9*blink))));key(q,f,V((r*.36*x,-r*.36,r*.36*z)))
        for g,b in self.brow:key(b,f,rotation=sway(g*.45*brow),scale=float(abs(brow)>.05))
        for n,o in self.lips.items():key(o,f,scale=float(n==mouth))
def slab(name,rows,mat,root,ink=.0035,n=48,power=.45):
    p=lambda a,r:r*(1 if a>0 else -1)*abs(a)**power;m=len(rows)
    return geom(name,[(p(cos(2*pi*k/n+.01),a),p(sin(2*pi*k/n+.01),b),z) for a,b,z in rows for k in range(n)],[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(m-1) for k in range(n)]+[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))],mat,root,ink=ink,smooth=True)

# ---- The toothpaste tube stands on its cap.
tube_=node('Toothpaste');BODY=[(.030,.024,.033),(.046,.026,.044),(.054,.025,.100),(.060,.018,.180),(.064,.008,.222),(.064,.006,.242)]
def girth(z,extra=0.):(a,b,y),(c,d,w)=next((p,q) for p,q in zip(BODY,BODY[1:]) if z<=q[2]);u=(z-y)/(w-y);return a+(c-a)*u+extra,b+(d-b)*u+extra,z
lathe('Cap',[(.024,0),(.027,.003),(.025,.031),(.022,.034)],CORAL,tube_,ink=.0034).scale.y=.92;slab('Tube body',BODY,paint('Tube white','FFFFFF',.35,.52),tube_)
for a,b,c in((.056,.068,paint('Tube mint','35C2AE',.35,.25)),(.072,.078,CORAL),(.190,.203,CORAL),(.207,.220,paint('Tube mint','35C2AE',.35,.25))):slab('Tube band',[girth(a,.0009),girth((a+b)/2,.0011),girth(b,.0009)],c,tube_,0)
o=text('TOOTHPASTE',(0,-girth(.166)[1]-.0016,.166),.0172,paint('Tube navy','23407A'),tube_,.0002);o.rotation_quaternion=Q((1,0,0),pi/2-.0875);tube_look=Look(tube_,(0,-.0236,.128),.0120,.0170,.0105,.09);solid('toothpaste',tube_)

# ---- A tooth and a square of skin, both with faces.
tooth=node('Tooth');v=[];n,m=72,44;pw=lambda c,e:(1 if c>0 else -1)*abs(c)**e
for i in range(1,m):
    a=pi*i/m
    for k in range(n):
        b=2*pi*(k+.5)/n;x,y,z=.068*pw(sin(a)*cos(b),.74),.044*pw(sin(a)*sin(b),.80),.088*pw(cos(a),.80);d=max(0,-z/.088);g=max(0,z/.088)
        v.append(V((x*(1-.13*d),y*(1-.30*d),z+.080*exp(-(x/.021)**2)*d**1.2-.017*exp(-(x/.024)**2)*g)))
v+=[V((0,0,.071)),V((0,0,-.008))];low=min(p.z for p in v)
geom('Tooth body',[p-Z*low for p in v],[(i*n+k,(i+1)*n+k,(i+1)*n+(k+1)%n,i*n+(k+1)%n) for i in range(m-2) for k in range(n)]+[(len(v)-2,k,(k+1)%n) for k in range(n)]+[(len(v)-1,(m-2)*n+(k+1)%n,(m-2)*n+k) for k in range(n)],paint('Tooth','FFFFFF',.15,.58),tooth,ink=.0040,smooth=True)
TOP=max(p.z for p in v)-low;orb('Tooth shine',(-.043,-.0370,.150),(.007,.003,.016),WHITE,tooth).rotation_quaternion=sway(.35);tooth_look=Look(tooth,(0,-.0440,.112),.0135,.0215,.0135);solid('tooth',tooth)
flesh=node('Skin patch');TONE=paint('Patch skin','FFC6A8',.55,.45);slab('Patch under',[(.074,.034,0),(.078,.037,.006),(.078,.037,.044)],paint('Patch under','F0808F',.5,.26),flesh);slab('Patch top',[(.078,.037,.0445),(.079,.038,.050),(.079,.038,.124),(.073,.033,.131)],TONE,flesh)
text('SKIN',(0,-.0385,.0235),.027,WHITE,flesh,.0002);patch_look=Look(flesh,(0,-.0385,.101),.0135,.0225,.0130)
for x,y,a in((-.050,.012,-.3),(.052,.016,.35)):tube('Patch hair',[V((x+a*.05*(j/6)**2,y,.130+.030*j/6)) for j in range(7)],.0014,paint('Hair','3A2440'),flesh)
solid('skinpatch',flesh)
def flush(f,red):
    c=(*tone('FFCDB2').lerp(tone('FF4A50'),red),1);i=TONE.node_tree.nodes['Principled BSDF'].inputs
    for n in('Base Color','Emission Color'):i[n].default_value=c;i[n].keyframe_insert(data_path='default_value',frame=f)

# ---- A toothbrush. Bristle tips at the origin pointing -Z, handle along +X. In the cup the handle goes down.
brush=node('Toothbrush');GRIP=paint('Brush lilac','8E6FE0',.35,.25);REST=.222;o=box('Brush head',(0,0,.0275),(.062,.021,.010),GRIP,brush,.004,.0030)
tube('Brush neck',[(.028,0,.0275),(.058,0,.029)],.0062,GRIP,brush,ink=.003);tube('Brush handle',[(.056,0,.029),(.110,0,.029),(REST,0,.029)],.0105,GRIP,brush,ink=.0032);orb('Brush pad',(.088,0,.029),(.034,.0135,.0235),GRIP,brush,ink=.0032)
for k in range(6):
    for y in(-.006,.006):o=box('Bristles',(-.0255+.0102*k,y,.0115),(.0088,.0092,.023),MINT if k in(1,4) else WHITE,brush,.001,.0016);o['soft']=1
turn=node('Brush face',None,brush,(.086,-.0125,.029));turn.rotation_quaternion=sway(-pi/2);brush_look=Look(turn,(0,0,.006),.0080,.0105,.0078);solid('brush',brush)
for o in brush.children:
    if 'soft' in o:del o['solid']
UPRIGHT=sway(pi/2);BASE=V((-.029,0,REST))  # Where the brush goes when its handle ends at the cup's floor.
cup=node('Cup');lathe('Cup body',[(.086,0),(.098,.004),(.107,.104),(.100,.104),(.091,.012),(.020,.012)],paint('Cup glaze','FFC857',.28,.22),cup,ink=.0040);solid('cup',cup);geom('Cup band',[(w*cos(2*pi*k/48),w*sin(2*pi*k/48),z) for w,z in((.1012,.034),(.1045,.070)) for k in range(48)],[(k,(k+1)%48,48+(k+1)%48,48+k) for k in range(48)],paint('Cup band','FFF1E6',.3,.25),cup,smooth=True);FLOOR=.0135

# ---- The spot treatment. Its name is on the front and what to look for is on the back.
treat=node('Spot treatment');slab('Treatment body',[(.056,.020,.030),(.066,.022,.036),(.070,.022,.190),(.071,.010,.212),(.071,.006,.230)],TEAL,treat);slab('Treatment cap',[(.046,.018,0),(.048,.019,.004),(.048,.019,.030)],WHITE,treat)
back=node('Back',None,treat);back.rotation_quaternion=Q(Z,pi);front=node('Front',None,treat);GREY=paint('Label grey','8D8096')
for side in(front,back):box('Label',(0,-.0232,.114),(.128,.002,.150),PAPER,side,.0005)
for w,z,s,c in(('SPOT',.150,.044,LETTER),('TREATMENT',.108,.0215,LETTER),('FOR SKIN',.066,.0185,WHITE)):text(w,(0,-.0250,z),s,c,front,0)
box('Name band',(0,-.0246,.066),(.128,.0006,.030),TEAL,front);text('ACTIVE INGREDIENT',(0,-.0246,.1785),.0108,LETTER,back,0);text('OR',(0,-.0246,.1035),.0125,LETTER,back,0);lit=[]
for (a,b),z in((('BENZOYL','PEROXIDE'),.1385),(('SALICYLIC','ACID'),.0685)):
    for w,dz in((a,.0125),(b,-.0125)):text(w,(0,-.0246,z+dz),.0215,GREY,back,0)
    o=node('Lit',None,back,(0,-.0258,z));box('Lit panel',(0,0,0),(.123,.0010,.0565),paint('Lit green','7DEA7A'),o,.0004);lit.append(o)
    for w,dz in((a,.0125),(b,-.0125)):text(w,(0,-.0012,dz),.0220,LETTER,o,0)
solid('treatment',treat)

# ---- A tear-off calendar whose pages flip up.
cal=node('Calendar');box('Page',(0,0,.066),(.124,.014,.132),PAPER,cal,.004,.0040);box('Header',(0,-.0078,.112),(.119,.002,.034),paint('Calendar red','F2607F'),cal);text('DAY',(0,-.0092,.112),.027,WHITE,cal,0);DAYS=range(1,8)
days=[text(str(k),(0,-.0086,.049),.084,LETTER,cal,0) for k in DAYS]
for x in(-.036,.036):tube('Ring',[(x,.010*cos(a),.132+.012*sin(a)) for a in [2*pi*k/20 for k in range(20)]],.0032,GOLD,cal,closed=True,ink=.0018)
solid('calendar',cal);leaf=node('Leaf',None,cal,(0,-.0112,.094));box('Leaf page',(0,0,-.0445),(.118,.0010,.089),PAPER,leaf,0,.0022);torn=[text(str(k),(0,-.0010,-.045),.084,LETTER,leaf,0) for k in DAYS]
def calendar(f,at,rot,x):
    """x runs through the days. The last part of each day is its page flipping up."""
    key(cal,f,at,rot,1.12);d=min(6,int(x));u=span(x-d,.45,1) if d<6 else 0;show_=d+(u>0)
    for k,(a,b) in enumerate(zip(days,torn)):key(a,f,scale=float(k==show_));key(b,f,scale=float(k==d))
    key(leaf,f,rotation=Q((1,0,0),-2.75*ease(u)),scale=float(0<u<1))

# ---- A close look at the skin: a wall of it facing -Y, a spot with a red patch that spreads, and running water.
MAC=V((40,0,0));mac=node('Close skin',None,None,MAC);box('Skin wall',(0,.25,0),(9,.5,7),paint('Close skin','FFC4AB',.6,.22),mac)
area('Close key',MAC+V((-1.5,-2.4,2.0)),MAC,110,.7,'FFE6D2');area('Close fill',MAC+V((1.8,-2.0,-.6)),MAC,34,1.2,'FF9FB4');r=random.Random(12)
for i in range(13):
    for k in range(-7,8):orb('Pore',(k*.165+(.082 if i%2 else 0)+r.uniform(-.02,.02),-.0005,-.85+.150*i+r.uniform(-.02,.02)),(.013,.0012,.010),paint('Pore','F2A590'),mac)
class Sore:
    """A pimple on the wall with a red patch in three layers. area is how far the patch reaches, in metres."""
    def __init__(self,name,body,colors,seed):
        self.root=node(name,None,mac);self.zit=pimple(name+' pimple',self.root,(0,0,0),paint(name+' red',body,.18,.30));self.rings=[];r=random.Random(seed)
        for k,(c,w) in enumerate(zip(colors,(1,.80,.60))):
            ph=[r.uniform(0,6) for _ in range(3)];ring=[(t,w*(1+.07*sin(3*t+ph[0])+.05*sin(5*t+ph[1])+.025*sin(9*t+ph[2]))) for t in [2*pi*j/72 for j in range(72)]]
            self.rings.append(geom('Red patch',[(0,0,0)]+[(g*cos(t),0,g*sin(t)) for t,g in ring],[(0,1+j,1+(j+1)%72) for j in range(72)],paint(name+' area '+str(k),c),self.root,(0,-.002-.0018*k,0)))
    def put(self,f,at=None,R=.13,area=.2,q=0.):
        key(self.root,f,V((*at[:1],0,at[1])) if at else V((0,0,-9)));key(self.zit,f,scale=(R,R*.80,R))
        for k,o in enumerate(self.rings):key(o,f,scale=(area*(1+.012*sin(6*q+1.3*k)),1.,area*(1+.012*sin(6*q+1.3*k+1))))
sore=Sore('Angry','EC0F2F',('FF9C93','FF7370','F5494F'),2);calm=Sore('Calm','F0777C',('FFB6A6','FFA79B','FF978F'),5)
def on_wall(f,x,z,R,q,size=.74,scale=1.):key(paste,f,MAC+V((x,-R*DEEP*.80*.70,z)),Q((1,0,0),pi/2)@Q(Z,.4+.02*sin(5*q)),R*size*scale)
BOLT=[(-.004,.050),(.017,.050),(.005,.016),(.018,.016),(-.012,-.050),(-.002,-.006),(-.017,-.006)]
def bolt(k):
    return geom('Sting mark',[(x,y,z) for y in(-.003,.003) for x,z in BOLT],[tuple(range(7)),tuple(range(13,6,-1))]+[(j,j+7,(j+1)%7+7,(j+1)%7) for j in range(7)],paint('Sting yellow','FFE14D') if k%2 else paint('Sting orange','FF8A2B'),None,ink=.0060)
bolts=Bits(bolt,14)
def sting(f,q,x,z,ring,count=7,size=1.):
    """Small marks that jab in towards the spot, all round the red patch."""
    for k in range(count):
        a=2*pi*(k+.35)/count;p=(2.6*q+.37*k)%1;d=ring*(1.16-.16*ease(p/.35));bolts.put(f,MAC+V((x+d*cos(a),-.05,z+d*sin(a))),sway(pi/2-a+pi),size*min(1,p*8,(1-p)*3.2))
def rivulet(k):
    wave=2*pi/.5;v=[];w=.026+.006*(k%3);n=121
    for j in range(n):
        z=1.5-3.*j/(n-1);x=.020*sin(wave*z+k)
        for i in range(9):b=pi*i/8;v.append((x-w*cos(b)*(1+.2*sin(2*wave*z+k)),-.022*sin(b),z))
    return geom('Rivulet',v,[(j*9+i,j*9+i+1,j*9+i+10,j*9+i+9) for j in range(n-1) for i in range(8)],WATER,None,smooth=True,ink=.004)
runs=[rivulet(k) for k in range(6)]
steamy=Bits(lambda k:orb('Steam',(0,0,0),.020,WHITE,None,.0035,.10,k),14)
def steam(f,q,rate=5.5):
    for k in range(10):g=1 if k%2 else -1;a=(q*rate/6+(k//2)/5+.1*(k%2))%1;steamy.put(f,pip.around(g*1.35,.03,HEAD+.035+.055*a)+V((g*.018*sin(7*a+k),0,.24*a)),Q(),(.55+1.25*a)*min(1,(1-a)*3.5))
def splash(f,t,at,rate=44,seed=2,life=.42,fast=1.,wide=.10):
    r=random.Random(seed)
    for k in range(int((t+life)*rate)+1):
        a=r.uniform(0,2*pi);v=V((cos(a)*r.uniform(.3,.9),-r.uniform(.25,.7),r.uniform(.2,1.2)))*fast;o=at+V((cos(a)*wide,-.02,r.uniform(-.05,.05)));age=t-(k/rate-life)
        if 0<=age<life:drips.put(f,clear(falling(o,v,age),.02),scale=1.5*min(1,(life-age)*7))

class Now:
    """What this frame uses. Everything left out is parked."""
    def __init__(self,f):self.f=f;self.k={}
    def set(self,**k):self.k.update(k)
    def done(self):
        f,g=self.f,self.k.get;park=AWAY,Q(),1.
        for n,o in dict(tube=tube_,tooth=tooth,flesh=flesh,brush=brush,cup=cup,treat=treat).items():key(o,f,*g(n,park))
        if 'cal' in self.k:calendar(f,*g('cal'))
        else:calendar(f,AWAY,Q(),0)
        if not g('pasted'):key(paste,f,AWAY,Q(),1.)
        tube_look.put(f,**g('tube_look',{}));tooth_look.put(f,**g('tooth_look',{}));patch_look.put(f,**g('patch_look',{}));brush_look.put(f,**g('brush_look',{}));key(brush_look.root,f,scale=float('brush_look' in self.k))
        for o,v in zip(lit,g('lit',(0,0))):key(o,f,scale=float(v))
        flush(f,g('flush',0.));key(smear,f,scale=float(g('smear',0)))
        if 'close' not in self.k:sore.put(f);calm.put(f)
        for k,o in enumerate(runs):key(o,f,MAC+V((g('runs')[k],-.004,-((1.5*f/fps+.17*k)%.5))) if g('runs') else AWAY)
        crumbs.done(f);bolts.done(f);steamy.done(f)
ST=lambda a,x,y,h=0,half=.02:(V((x,y,COUNTER+.0012+h))+stood(a,half),sway(a))
glow=lambda s:.86+.14*s if 0<s<1 else float(s>=1)
def lights_up(k,q):s=said(k,q);return 0. if s<0 else 1+.09*sin(pi*min(1,s/.20))
def pose(j,t,u,f,q):
    p=pip;pts={};b=sin(2.1*q);n=Now(f);now=q>=starts[8];later=q>=starts[74];set_clock(dial,f,(22*60+40 if not now else 7*60+5 if not later else 7*60+40)+q/2);BLUSH[0]=1.;rest=lambda:(p.hand('L',f),p.hand('R',f))
    stand=lambda lean=.02,**k:p.stand(f,q,lean=lean,**k);crouch=lambda low=.43,lean=.06,**k:p.stand(f,q,lean=lean,low=low,**k)
    def fists(x=.31,y=-.47):
        for k,g in(('L',1),('R',-1)):p.hand(k,f,(g*x,y,COUNTER+GLOVE+.004+.010*max(0,sin(7*q+g))),elbow=(g*.64,-.05,1.30))
    if j in('sting','spread','before','gently'):
        m=stand();p.look(f);rest();p.face(f,q);spot(f);n.set(close=1)
        if j=='sting':
            R=.150*(1+.03*sin(17*t));A=.205+.085*ease(t/.75);sore.put(f,(-.03,.11),R,A,q);calm.put(f);on_wall(f,-.03,.11,R,q);n.set(pasted=1);sting(f,q,-.03,.11,A+.020,8,.9)
        elif j=='spread':
            R=.150*(1+.03*sin(17*t));A=.25+.17*ease(t/1.05);sore.put(f,(0,.12),R,A,q);calm.put(f);on_wall(f,0,.12,R,q);n.set(pasted=1);sting(f,q,0,.12,A*.72,9,.95)
        elif j=='before':
            g=.5+.5*sin(15*t);calm.put(f,(-.170,.06),.062*(1+.015*sin(5*t)),.092,q);sore.put(f,(.108,.06),.092*(1+.05*g),.150+.030*ease(t/.5),q);sting(f,q,.108,.06,.140,6,.60);pts['before']=MAC+V((-.170,-.02,.06));pts['after']=MAC+V((.108,-.02,.06))
        else:
            wash=ease((t-.06)/.62);R=.150;calm.put(f);sore.put(f,(0,.06),R*(1-.08*wash),.27-.03*wash,q);on_wall(f,.02*sin(20*t)*wash,.06-.10*wash,R,q,scale=1-wash);n.set(pasted=wash<.98,runs=(-.33,.35,-.205,.225,-.45,.47))
            for k in range(11):
                a=(1.25*t+.37*k)%1;x=-.30+.060*k+.012*sin(9*a+k);drips.put(f,MAC+V((x,-.045-(.13 if abs(x)<.16 else 0),.62-1.15*a*a-.10*a)),scale=(4.2+.8*(k%3))*(abs(x)>.13))
            for k in range(12):
                a=t-.05*k
                if 0<a<.6:r=random.Random(k);crumbs.put(f,MAC+V((r.uniform(-.12,.12)*(1+a),-.16-.10*a,.02-.25*a-1.6*a*a)),Q((1,.4,.2),6*a+k),2.6*min(1,(.6-a)*5))
    elif j=='hook':
        m=crouch(.425,.08,at=(.055,0));p.look(f,-.46+.05*sin(4.5*t),-.07,.05*sin(6*t+.5));fists(.300);p.face(f,q,mouth='wobble',brow=1,glance=(.014,-.012),wide=1.06+.05*sin(9*t));R=.056*(1+.03*sin(12*t));spot(f,R,.30);on_cheek(f,R);shed(f,t,9,R)
        a=.07*sin(8*t+1);at,r=ST(a,-.146,-.54,hop((t+.10)%.42,.020,.30),.022);n.set(pasted=1,tube=(at,r,1.08),tube_look=dict(x=.9,z=.4))
    elif j=='crust':
        w=max(0,sin(2*pi*t/.42));R=.056;m=stand();p.look(f,-.42+.05*sin(3*t),-.06,.05*sin(4*t));out=own(OUT*(HEAD+R*DEEP*.70+R*.80*TALL+GLOVE+.010+.030*(1-w)))+V((.012,0,-.018));p.hand('L',f,out,elbow=(.62,-.10,1.20));p.hand('R',f)
        p.face(f,q,mouth='flat',brow=.6,glance=(.017,-.012));spot(f,R*(1+.02*w),.35);on_cheek(f,R);shed(f,t,15,R,8,1.2);n.set(pasted=1)
    elif j=='off':
        R=.058;e=ease((t-.10)/.40);m=stand();p.look(f,-.36+.10*e,-.05,.03+.03*sin(4*t));H=R*.80*TALL;mid=OUT*(HEAD+R*DEEP*.70);a=own(mid);d=(own(mid*2)-a).normalized();start=a+d*(H+GLOVE+.004);goal=start.lerp(V((.300,-.300,1.500+.006*sin(9*t))),e)+V((.03,-.05,0))*sin(pi*e)
        h=p.hand('L',f,goal,elbow=(.62,-.10,1.15));p.hand('R',f);dirn=d.lerp(V((-.62,-.72,.30)),e).normalized() if e<1 else V((-.62,-.72,.30)).normalized();base=h-d*(H+GLOVE+.004) if e<=0 else h-(d.lerp(V((.55,.70,-.32)),e)).normalized()*(H+GLOVE+.004)
        out=(h-base).normalized();key(paste,f,base,p.turn@(out.to_track_quat('Z','Y')),R*.80);p.face(f,q,mouth='flat' if t<.42 else 'oh',brow=.8*ease(t*3),glance=(.016,-.010),wide=1+.12*e);spot(f,R*(1+.10*e),.35+.65*e,1.25+.25*e);shed(f,t,16,R,3,1.2);n.set(pasted=1,smear=1)
    elif j=='redder':
        g=.5+.5*sin(15*t);m=stand(.03);p.look(f,-.34+.04*sin(3*t),-.05,.05*sin(5*t));p.hand('L',f,(.30,-.22,1.40+.02*g),elbow=(.64,-.05,1.10));p.hand('R',f);p.face(f,q,mouth='sad',brow=1,glance=(.014,-.012),wide=1.08);spot(f,.064*(1+.055*g),.85+.15*g,1.50);n.set(smear=1)
    elif j in('tube','teeth'):
        m=crouch(.36 if j=='tube' else .40);p.look(f,-.10+.05*sin(3*t),.10,.06*sin(4*t));spot(f)
        if j=='tube':
            fists();p.face(f,q,mouth='smile',glance=(0,-.015));land=max(0,.10*(1-(t/.20)**2)) if t<.20 else hop((t-.24)%.44,.016,.30)*(t>.24);a=.06*sin(8*t);at,r=ST(a,0,-.62,land,.022);n.set(tube=(at,r,1.20),tube_look=dict(x=.3*sin(4*t),z=.1))
        else:
            s=.026*sin(2*pi*t/.24);p.hand('R',f,(-.31,-.47,COUNTER+GLOVE+.005),elbow=(-.64,-.05,1.30));a=.03*sin(2*pi*t/.24+.6);S=1.30;at,r=ST(a,.044,-.60,0,.03);n.set(tooth=(at,r,S),tooth_look=dict(x=-.2,z=.5));top=at+Z*(S*TOP+.0005);bat=V((top.x+s,-.60,top.z+.004*sin(4*pi*t/.24)*0));rot=sway(-.10);n.set(brush=(bat,rot,1.05))
            grip=bat+rot@V((REST+.012,0,.029))*1.05;h=p.hand('L',f,grip+V((GLOVE,.0,.0)),elbow=(.60,-.05,1.30));p.face(f,q,eyes='happy',mouth='grin',glance=(.010,-.012));a2=-.10+.05*sin(7*t);at,r=ST(a2,-.134,-.60,hop(t%.40,.012,.3),.022);n.set(tube=(at,r,1.05),tube_look=dict(x=.8,z=.2))
            for k in range(8):r_=random.Random(k);c=(2.4*t+.31*k)%1;crumbs.put(f,V((top.x+s*.5+(.062*(1 if k%2 else -1))*(1+.25*c)+r_.uniform(-.008,.008),-.60-.074-.01*c,top.z+.012-.030*c+r_.uniform(-.006,.01))),Q(),1.35*min(1,c*6,(1-c)*3))
            for k,x,z in(('a',-.062,.205),('b',.118,.120),('c',-.075,.095)):pts[k]=V((.044+x,-.66,COUNTER+z))
            pts['mark']=V((.200,-.60,COUNTER+.070))
    elif j in('near','harsh'):
        m=crouch(.44);p.look(f,.06+.04*sin(3*t),.10,.05*sin(4*t));fists();spot(f);S=1.34
        if j=='near':
            e=ease(t/.40);p.face(f,q,mouth='flat',brow=.7,glance=(.004,-.015));a=.03+.10*e+.03*sin(9*t);at,r=ST(a,-.140+.022*e,-.62,hop(t,.014,.3),.022);n.set(tube=(at,r,1.22),tube_look=dict(x=.9,z=0));a=.05+.04*e+.012*sin(30*t);at,r=ST(a,.100+.012*e,-.62,0,.074*S);n.set(flesh=(at,r,S),flush=.10*e,patch_look=dict(mouth='wobble',x=-1,z=.2,brow=1))
        else:
            c=ease((t-.02)/.20);hot=ease((t-.18)/.55);p.face(f,q,mouth='oh' if t>.2 else 'flat',brow=.9,glance=(.008,-.015));a=.016*sin(34*t)*(t>.18);at,r=ST(a,.040,-.62,0,.074*S);S=1.34;n.set(flesh=(at,r,S),flush=hot,patch_look=dict(mouth='sad',x=.1,z=1,brow=1.1),pasted=1);key(paste,f,at+r@V((0,0,.1362))*S+Z*(.12*(1-c)),r@Q(Z,.5),.052*(1+.05*sin(12*t)));a=-.08+.03*sin(7*t)
            at,r=ST(a,-.158,-.50,0,.022);n.set(tube=(at,r,.88),tube_look=dict(x=.9,z=.2,mouth='oh'));pts['mark']=V((.170,-.62,COUNTER+.262))
    elif j=='burn':
        g=.5+.5*sin(20*t);m=stand(.03);p.look(f,-.28+.05*sin(7*t)+.010*sin(31*t),-.06,.07*sin(9*t))
        for k,g_ in(('L',1),('R',-1)):p.hand(k,f,(g_*(.272+.015*sin(26*t)),-.26,1.395+.020*sin(26*t+1.2)),elbow=(g_*.64,-.05,1.05))
        p.face(f,q,eyes='shut',mouth='wobble',brow=1.1);R=.058*(1+.05*g);spot(f,R,.9+.1*g,1.5);on_cheek(f,R);n.set(pasted=1);steam(f,q,9)
    elif j=='rinse':
        w=2*pi*t/.44;up=.5+.5*cos(w);wash=ease((t-.10)/.60);m=stand(.08);p.look(f,-.20+.04*sin(5*t),.02-.08*up,.05*sin(4*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,(g*(.112+.03*up),-.330,1.360+.075*(1-up)),elbow=(g*.62,-.10,1.02))
        p.face(f,q,eyes='shut' if t<.40 else 'happy',mouth='smile',beads=1);R=.056;spot(f,R,.75,1.4);on_cheek(f,R,scale=1-.55*wash);n.set(pasted=1,smear=1);splash(f,t,world((.03,-HEAD-.05,-.10)),52)
    elif j=='leave':
        e=ease((t-.10)/.50);m=crouch(.37);p.look(f,-.34+.10*sin(2*t),.03,.04*sin(4*t));x=.020-.166*e;S=1.0;a=-.10*sin(pi*e)+.02*sin(20*t)*(1-e);at,r=ST(a,x,-.60,0,.022);n.set(tube=(at,r,S),tube_look=dict(mouth='oh' if t<.6 else 'smile',x=.8,z=.5,brow=.5))
        p.hand('L',f,V((at.x+.073*S+GLOVE+.006,-.560,COUNTER+.150)).lerp(V((.250,-.45,COUNTER+GLOVE+.012)),ease((t-.62)/.3)),elbow=(.62,-.05,1.36));p.hand('R',f,(-.38,-.36,COUNTER+GLOVE+.10),elbow=(-.66,-.05,1.30));p.face(f,q,mouth='flat' if t<.5 else 'smile',brow=.2,glance=(-.012,-.012),beads=1);spot(f,.052,.60,1.3)
    elif j=='spot':
        e=ease(t/.26);m=stand();p.look(f,-.22,-.02,.05*sin(4*t));h=p.hand('R',f,p.idle['R'].lerp(V((-.165,-.400,1.330+.006*sin(6*t))),.72+.28*e),elbow=(-.60,-.10,1.02));p.hand('L',f);p.face(f,q,mouth='smile',brow=.2,glance=(-.012,-.012));spot(f,.050,.45,1.25);n.set(treat=(h+Z*(GLOVE+.004),sway(.05*sin(6*t))@Q(Z,.10*sin(4*t)),.86))
    elif j=='made':
        m=crouch(.44);p.look(f,.04+.05*sin(3*t),.10,.06*sin(4*t));fists();spot(f,.050,.45);p.face(f,q,mouth='smile',glance=(.004,-.015));S=1.34;a=.03*sin(7*t);at,r=ST(a,-.112,-.62,hop(t,.016,.26),.046);n.set(treat=(at,r,1.18));a=-.05*sin(6*t);at,r=ST(a,.108,-.62,hop((t-.20)%.46,.012,.3)*(t>.2),.074*S);n.set(flesh=(at,r,S),patch_look=dict(x=-.7,z=.2));pts['mark']=V((.172,-.62,COUNTER+.262))
    elif j in('look','acid'):
        lits=(lights_up(58,q),lights_up(61,q));m=crouch(.35);fists(.33);spot(f,.050,.45)
        if j=='look':e=ease((t-.02)/.34);p.look(f,.05*sin(3*t),.12,.05*sin(4*t));p.face(f,q,mouth='smile' if lits[0] else 'flat',glance=(0,-.016));n.set(treat=(V((0,-.62,COUNTER+.0015)),Q(Z,pi*e+.05*sin(3*t)),1.16),lit=lits)
        else:p.look(f,-.05*sin(3*t),.12,.05*sin(4*t));p.face(f,q,mouth='smile',glance=(0,-.016));a=.022*sin(4*t);at,r=ST(a,0,-.62,0,.048*1.42);n.set(treat=(at,r@Q(Z,pi+.10*sin(2.4*t+.5)),1.42),lit=lits)
    elif j=='dab':
        R=.050;s=ease(t/.30);go=ease((t-.42)/.34);m=stand();p.look(f,-.50+.02*sin(4*t),-.04,.04*sin(4*t));tip=OUT*(HEAD+R*DEEP);a=own(tip);d=(own(OUT*2)-own(OUT)).normalized();gap=.0135+.060*(1-s)+.115*go;goal=a+d*(GLOVE+gap)+V((.03,-.02,-.03))*go;h=p.hand('L',f,goal,elbow=(.62,-.10,1.18))
        h2=p.hand('R',f,(-.090,-.360,1.300+.005*sin(6*t)),elbow=(-.60,-.10,1.00));n.set(treat=(h2+Z*(GLOVE+.004),sway(-.06+.02*sin(5*t)),.66));p.face(f,q,mouth='smile',glance=(.016,-.010));spot(f,R*(1-.03*sin(pi*span(t,.26,.5))),.42);stuck=go>0 or s>=1
        at=world(OUT*(HEAD+R*DEEP-.002)) if stuck else h-p.turn@d*(GLOVE+.0115);key(dab,f,at,p.mount.matrix_world.to_quaternion()@OUT.to_track_quat('Z','Y'),0.024*(1+.10*sin(9*t)*(1-go)))
    elif j=='time':
        T=max(.5,starts[74]-starts[68]);g=ease(t/T*1.12);m=crouch(.425,.08,at=(.055,0));p.look(f,-.42+.04*sin(4*t),-.05,.05*sin(5*t));fists(.300);p.face(f,q,mouth='flat' if u<.45 else 'smile',brow=.3*(1-g),glance=(-.010*(1-g),-.012));R=.052*(1-g);spot(f,R if R>.004 else 0,.42*(1-g),1.2);a=.02*sin(9*t);at,r=ST(a,-.138,-.52,.0008,.062*1.12);n.set(cal=(at,r,6.4*u))
    elif j=='work':
        m=stand(-.01);p.look(f,-.32+.34*ease(t/.7),-.07,.06*sin(5*t));h=p.hand('R',f,(-.116,-.350,1.335+.010*sin(8*t)),elbow=(-.62,-.10,1.08));p.hand('L',f,(.215,-.28,1.330+.012*sin(8*t+1)),elbow=(.62,-.10,1.05));spot(f)
        p.face(f,q,eyes='open' if t<.24 else 'happy',mouth='smile' if t<.3 else 'grin',blush=1.1);n.set(tube=(h+Z*(GLOVE+.005),sway(-.08+.05*sin(8*t)),.78),tube_look=dict(x=.8,z=.4))
        for k,x,z in(('a',.140,-.085),('b',-.130,-.090),('c',.160,.030)):pts[k]=world(V((x,-.10,z)))
    elif j in('back','cup'):
        spot(f);C=V((-.050,-.500,COUNTER+.0012));S=.92;inn=V((-.027,-.004,FLOOR));m=crouch(.36 if j=='back' else .42,.13 if j=='back' else .09,at=(.085 if j=='back' else .115,0));bs=1.08
        if j=='back':
            T=max(.5,starts[82]-starts[77]);up=ease(t/(T*.50));e=ease((t-T*.42)/(T*.40));over=C+inn+Z*(.118-.118*e);at=V((-.125,-.470,COUNTER+.140)).lerp(over,up);a=.07*sin(9*t)*(1-e)*up;loose=ease((t-T*.86)/.18)
            r=sway(a);n.set(tube=(at,r,S),tube_look=dict(x=.8*(1-e),z=.3));h=p.hand('R',f,at+r@Z*(.242*S)+Z*(GLOVE+.005+.05*loose)-p.root,elbow=(-.60,-.10,1.42));assert (h-(at+r@Z*(.242*S)+Z*(GLOVE+.005+.05*loose))).length<.004,(f,'tube out of reach',h);p.hand('L',f,(.30,-.45,COUNTER+GLOVE+.005+.01*max(0,sin(7*q))),elbow=(.66,-.05,1.30));p.look(f,-.24+.26*up,.06,.05*sin(4*t));p.face(f,q,mouth='smile',glance=(-.010+.02*up,-.014));a=.03*sin(6*t)
        else:
            fists(.375);p.look(f,-.10+.10*sin(3*t),.05,.07*sin(6*t));p.face(f,q,eyes='happy' if t>.2 else 'open',mouth='grin');a=.045*sin(9*t);n.set(tube=(C+inn+Z*hop(t%.36,.010,.3),sway(-.03+.035*sin(9*t+1)),S),tube_look=dict(x=.8,z=.1));a=.05+.035*sin(9*t)
        r=sway(.05+a*.5);n.set(cup=(C,Q(),1.),brush=(C+V((.052,.004,FLOOR+.004))+r@(Q()@V((-.029,0,REST))*bs),r@UPRIGHT,bs),brush_look=dict(x=-.8,z=0))
    else:
        up=ease(t/.22);w=sin(11*t)*up;m=stand();p.look(f,.03,-.02,.07*sin(5.5*t));p.hand('R',f,p.idle['R'].lerp(V((-.285+.035*w,-.20,1.60+.008*abs(w))),up));h=p.hand('L',f,(.225,-.29,1.310+.006*b));BLUSH[0]=1.12;spot(f)
        p.face(f,q,eyes='open' if t<.55 else 'happy',mouth='smile' if t<.35 else 'grin',blush=1.12,wide=1.05);n.set(treat=(h+Z*(GLOVE+.005),sway(.05*w),.92))
    if j!='dab':key(dab,f,AWAY,Q(),1.)
    n.done();return m,pts
dab=node('Dab');orb('Dab body',(0,0,.20),(1,.92,.52),CREAM,dab,ink=.10);orb('Dab peak',(.08,.05,.62),(.40,.36,.34),CREAM,dab,ink=.09)
show(wall,1,False)
YEL,ICE,BAD,PEACH='#ffe183','#8fe9e0','#ff7b7b','#ffb59e'
low=((0,-1.62,1.33),(0,0,1.100),47);tight=((.10,-1.30,1.67),(.055,0,1.650),58);props=((0,-1.75,1.25),(0,0,1.075),50);mid=((.02,-2.35,1.62),(.02,0,1.45),50)
close=lambda x,y,z,ax,az,lens:(MAC+V((x,y,z)),MAC+V((ax,0,az)),lens)
shots=[(0,'hook','NOT FOR PIMPLES',BAD,*low),(3,'crust','DRIED OVERNIGHT',YEL,*tight),(8,'off','NEXT MORNING',YEL,(.09,-1.75,1.67),(.09,0,1.600),54),(12,'redder','EVEN REDDER',BAD,(.16,-1.10,1.64),(.075,0,1.640),58),
 (13,'tube','TOOTHPASTE',ICE,(0,-1.62,1.27),(0,0,1.085),50),(16,'teeth','MADE FOR TEETH',ICE,*props),(19,'near','ON YOUR SKIN',BAD,*props),(23,'harsh','CAN BE TOO HARSH',BAD,(0,-1.75,1.25),(0,0,1.085),48),
 (27,'sting','IT CAN STING',BAD,*close(-1.20,-1.55,.22,0,.05,52)),(30,'burn','IT CAN BURN',BAD,(.02,-1.62,1.68),(.02,0,1.625),52),(32,'spread','RED AREA SPREADS',BAD,*close(.75,-1.65,.20,0,.05,52)),(37,'before','MORE IRRITATED',BAD,*close(0,-1.62,.14,0,.04,52)),
 (39,'rinse','RINSE IT OFF',ICE,(.02,-1.60,1.68),(.02,0,1.600),52),(43,'gently','GENTLY',ICE,*close(-.45,-1.85,.16,0,.05,52)),(44,'leave','LEAVE IT OFF',ICE,*low),
 (48,'spot','SPOT TREATMENT',ICE,(-.04,-1.60,1.63),(-.04,0,1.560),52),(52,'made','MADE FOR SKIN',ICE,*props),(56,'look','READ THE LABEL',YEL,(0,-1.75,1.30),(0,0,1.080),51),(60,'acid','EITHER ONE',YEL,(.10,-1.38,1.26),(0,-.60,1.118),50),
 (63,'dab','ONE SMALL DAB',ICE,(.09,-1.45,1.67),(.045,0,1.600),50),(68,'time','GIVE IT TIME',YEL,*low),(74,'work','CLEAR CHEEK',ICE,(.03,-1.45,1.66),(.02,0,1.610),50),
 (77,'back','BACK IN THE CUP',PEACH,(.02,-1.80,1.32),(.02,0,1.090),47),(82,'cup','FOR YOUR TEETH',ICE,(.02,-1.50,1.25),(.02,0,1.065),50),(83,'follow','FOLLOW FOR MORE',PEACH,*mid)]
shoot(shots,('spread',lambda e,a,u:(e.lerp(a,.0)+(e-a)*.14*ease(u),a)),pose)
