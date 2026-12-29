import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from math import atan2
INK,WHITE=paint('Face ink','0B0714'),paint('Face white','FFFFFF')
RED=paint('Pimple red','F2384C',.18,.30);HOT=RED.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];PUS=paint('Pimple tip','FFF0B0',.3,.35);SORE=paint('Sore skin','FFA9A2');MARK=paint('Scar','B9617A');GOLD=paint('Gold','F3C27A')

# ---- The pimple lives on his left cheek, screen right, clear of the eye and mouth. Built one unit wide, facing -Y.
SPOT=on_head(.127,-.099);D=SPOT.normalized();DEEP=.82
bump=lambda a,e,d=1:V((d*sin(a)*cos(e),-DEEP*d*cos(a)*cos(e),d*sin(e)))
def pimple(at):
    root=node('Pimple',None,pip.mount,at);root.rotation_quaternion=(-at).to_track_quat('Y','Z');orb('Pimple body',(0,0,0),(1,DEEP,1),RED,root,ink=.085)
    orb('Pimple tip',bump(-.35,.98,.90),(.34,.24,.24),PUS,root,ink=.05).rotation_quaternion=Q((1,0,0),-.85);orb('Pimple glint',bump(-1.10,.50,.99),(.10,.06,.17),WHITE,root).rotation_quaternion=Q((0,1,0),.6)
    return solid('head',root)
front=lambda a,e,d=1:bump(a-.42,e,d)  # The face is turned a little to the nose, to the camera.
zit=pimple(SPOT);new=pimple(on_head(-.120,-.078));look=node('Pimple face',None,zit);parts={}
eyes=[]
for g in(-1,1):
    e=node('Pimple eye',None,look,front(.40*g,.10,.99));orb('Eye white',(0,0,0),(.25,.07,.27),WHITE,e,ink=.045);p=orb('Pupil',(0,-.07,0),(.12,.03,.15),INK,e);eyes.append((e,p))
for n,g,tilt in(('angry',1,-.50),('worry',1,.50),('smug',1,0)):
    parts[n]=[tube('Pimple brow',[front(s*(.16+.46*k/5),.50+tilt*g*(.5-k/5)*.62,1.06) for k in range(6)],.055,INK,look) for s in(-1,1)]
for n,(w,z,h) in dict(angry=(.26,-.52,.17),worry=(.19,-.50,.12),smug=(.27,-.36,-.17)).items():parts[n]+=[tube('Pimple mouth',[front(x,zz,1.03) for x,zz in bow(0,z,w,h,12)],.052,INK,look)]
def patch(root,m,size,lift):
    """A round patch of skin about SPOT, size in radians, that follows the head past its edge."""
    v=[D*(HEAD+lift)]+[(D*cos(size*i/8)+(RIGHT*cos(2*pi*k/48)+UP*sin(2*pi*k/48))*sin(size*i/8))*(HEAD+lift) for i in range(1,9) for k in range(48)]
    f=[(0,k+1,(k+1)%48+1) for k in range(48)]+[(1+48*i+k,1+48*(i+1)+k,1+48*(i+1)+(k+1)%48,1+48*i+(k+1)%48) for i in range(7) for k in range(48)];return geom('Patch',v,f,m,root,smooth=True)
RIGHT=(V((1,0,0))-D*D.x).normalized();UP=D.cross(RIGHT);UP=UP if UP.z>0 else -UP
sores=[patch(node('Sore',None,pip.mount),SORE,.014*k,.0010+.00004*k) for k in range(12,33)]
scar=node('Scar',None,pip.mount);oval(.127,-.099,.029,.024,paint('Scar edge','EBA0A6'),scar,.0014);oval(.127,-.099,.018,.014,MARK,scar,.0026,.3)
for x,z,w in((.127,-.0955,.011),(.129,-.1025,.008)):stroke(bow(x,z,w,.003),.0014,paint('Scar line','7E3A55'),scar,.0040)
def spot(f,R=0,face=None,stare=(0,0),lids=1,hot=.3,squash=0,dot=0,halo=1.2,mark=0):
    """R is its radius in metres. squash above zero is squeezed taller. hot is how much it glows."""
    key(zit,f,scale=(R*(1-.16*squash),R*(1+.35*squash),R*(1-.05*squash)));key(new,f,scale=float(dot));key(scar,f,scale=float(mark))
    want=round((R*halo+.004)/HEAD/.014)-12 if R else -1
    for k,o in enumerate(sores):key(o,f,scale=float(k==max(0,min(20,want)) and R>0))
    key(look,f,scale=float(face is not None))
    for e,p in eyes:key(e,f,scale=(1,1,max(.08,lids)));key(p,f,V((.085*stare[0],-.07,.08*stare[1])))
    for n,q in parts.items():
        for o in q:key(o,f,scale=float(n==face))
    HOT.default_value=hot;HOT.keyframe_insert(data_path='default_value',frame=f)
def beside(turn,R,gap=.004):
    """Where a glove rests on the skin and against the pimple. turn 0 is the ear side, pi/2 is above."""
    a=HEAD+GLOVE+.002;c=R*1.09+GLOVE+gap;k=(a*a+HEAD*HEAD-c*c)/(2*a*HEAD);d=D*k+(RIGHT*cos(turn)+UP*sin(turn))*(1-k*k)**.5
    return own(d*a)
def own(p):bpy.context.view_layer.update();return pip.o['Move climber'].matrix_world.inverted()@(pip.mount.matrix_world@V(p))

# ---- Props he holds.
bill=node('Bill');sheet=box('Paper',(0,0,.115),(.172,.004,.230),paint('Paper','FFF6E8'),bill,.001,.0035)
for body,z,size,c in(('BILL',.198,.040,INK),('YOU OWE ME',.146,.0265,INK),('$5',.075,.088,paint('Coral','FF6F61'))):text(body,(0,-.0035,z),size,c,bill)
box('Rule',(0,-.003,.171),(.135,.001,.003),INK,bill)
gel=node('Gel');turn=Q((0,1,0),-pi/2);shell=paint('Gel tube','8FD8D0',.35,.25)  # Nozzle at the origin, pointing at -X.
for n,prof,m in(('Gel body',[(.034,-.175),(.035,-.165),(.035,-.050),(.026,-.036),(.013,-.030)],shell),('Nozzle',[(.0125,-.031),(.011,-.012),(.006,-.001)],WHITE),('Gel cap',[(.0365,-.190),(.0365,-.172)],GOLD)):lathe(n,prof,m,gel,ink=.003).rotation_quaternion=turn
label=lathe('Gel label',[(.0356,-.160),(.0356,-.060)],paint('Label','FFF6E8'),gel);label.rotation_quaternion=turn;text('ACNE GEL',(.110,-.0365,0),.0195,INK,gel)
dab=node('Dab',None,zit,bump(0,.35,.90));orb('Dab body',(0,0,0),(.62,.34,.52),paint('Cream','FFFDF6'),dab,ink=.06);orb('Dab peak',(.04,-.30,.12),(.24,.20,.20),paint('Cream','FFFDF6'),dab,ink=.05);solid('head',dab)
# An ice cube in a square of towel. The shape key folds the four sides up. The skin side is -Z.
CUBE,WALL,HALF=.037,.050,.105;bundle=node('Bundle');ice=node('Ice',None,bundle);block=box('Ice block',(0,0,0),(2*CUBE,)*3,paint('Ice','A9E6FF',.08,.45),ice,.009,.004)
for face in range(4):
    a=Q(Z,face*pi/2)
    for x,z,w,h in((-.018,.016,.006,.022),(-.006,.024,.004,.012)):box('Ice glint',a@V((x,-CUBE-.0004,z-.004)),(w,.0012,h),WHITE,ice,.0005).rotation_quaternion=a
box('Ice top',(-.008,-.006,CUBE+.0004),(.034,.022,.0012),WHITE,ice,.0005)
n=24;grid=[((2*i/n-1),(2*j/n-1)) for j in range(n+1) for i in range(n+1)];flat=[V((x*HALF,y*HALF,.0035*sin(5*x+1)*sin(4*y)*max(abs(x),abs(y))**2)) for x,y in grid]
rag=geom('Rag',flat,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],paint('Cotton mint','8FE0D6',.9,.25),bundle,smooth=True)
rag.data.materials.append(paint('Cotton','FFE9DC',.9,.25))
for k,poly in enumerate(rag.data.polygons):
    m=max(abs(k%n-11.5),abs(k//n-11.5));poly.material_index=int(8<m<10)
rag.shape_key_add(name='Basis');wrapped=rag.shape_key_add(name='Wrap')
for v,(x,y) in zip(wrapped.data,grid):
    m=max(abs(x),abs(y))*HALF
    if m<=WALL:continue
    up=m-WALL;flare=(up/(HALF-WALL))**2;corner=(abs(x)*abs(y)*HALF*HALF/m/m)**6;w=(WALL+.010*flare+.012*corner*flare)/(m/HALF);v.co=(x*w,y*w,up-.010*corner*flare)
thick=rag.modifiers.new('Body','SOLIDIFY');thick.thickness,thick.offset=.006,0;inked(rag,.0035)
drape=wrapped
for n,o in dict(bill=sheet,gel=gel,ice=ice,towel=rag).items():solid(n,o)
REST=CUBE+.0045
def park(f,**at):
    for n,o in dict(bill=bill,gel=gel,bundle=bundle).items():p,r=at.get(n,(AWAY,Q()));key(o,f,p,r)
    key(ice,f,V((0,0,REST+at.get('drop',0))),at.get('spin',Q()));drape.value=at.get('wrap',0);drape.keyframe_insert(data_path='value',frame=f);key(dab,f,scale=float(at.get('dab',0)))

# ---- Inside the skin: a pimple cut in half, sitting on a gap in the cells.
root,layer=skin()
for o in list(root.children):
    if o.name.startswith('Cell') and abs(o.location.x)<.01 and o.location.z>.4:bpy.data.objects.remove(o)
FLESH=paint('Pimple inside','96284A');TOP,WIDE,TALL=.47,.345,.44;dome=node('Cut pimple',None,root,(0,0,TOP))
def arch(name,w,h,y0,y1,m,ink=0,low=0):
    ring=[(w*cos(pi*k/40),h*sin(pi*k/40)) for k in range(41)]+[(-w,-low),(w,-low)]*bool(low)
    v=[(x,y,z) for y in(y0,y1) for x,z in ring];c=len(ring);return geom(name,v,[tuple(range(c)),tuple(range(2*c-1,c-1,-1))]+[(k,k+c,(k+1)%c+c,(k+1)%c) for k in range(c)],m,dome,ink=ink)
solid('dome',arch('Pimple wall',WIDE,TALL,-.10,.15,RED,.008));arch('Pimple inside',WIDE-.040,TALL-.040,-.106,-.101,FLESH,low=.030);orb('Pimple head',(0,.02,TALL+.004),(.12,.11,.034),PUS,dome,ink=.007)
box('Flesh',(0,.19,TOP/2-.03),(4.8,.02,TOP+.06),FLESH,root)
paws=[]
for g in(-1,1):
    q=node('Big glove',None,root);orb('Big palm',(0,0,0),.150,paint('Glove white','FFFFFF',.6,.75),q,ink=.009);tube('Big arm',[(.12*g,.02,.05),(.70*g,.05,.42)],.062,INK,q);tube('Big cuff',[(.36*g,.03,.20),(.70*g,.05,.42)],.115,paint('Collar cuff','FFF1E6',.8,.2),q,ink=.008);solid('paw'+'LR'[g<0],q);paws.append(q)
BLOB=.074
def gunk(k):
    r=node(f'Gunk {k}',None,root);solid(r.name,orb('Gunk body',(0,0,0),(BLOB,BLOB*.9,BLOB*.96),paint('Gunk '+'ab'[k%2],('FFF0A8','FFE48C')[k%2],.25,.62),r,ink=.006,wobble=.07,seed=k))
    for g in(-1,1):orb('Gunk eye',(.026*g,-.0635,.010),(.0105,.006,.0155),INK,r);orb('Gunk shine',(.026*g-.003,-.0695,.016),(.004,.002,.005),WHITE,r);orb('Gunk blush',(.046*g,-.053,-.014),(.010,.005,.006),paint('Blush line','F08A80'),r)
    for name,z,h in(('up',-.018,-.011),('down',-.030,.011)):r[name]=tube('Gunk mouth',[(x,-.0675,z) for x,z in bow(0,z,.015,h,10)],.0036,INK,r).name
    return r
gang=[gunk(k) for k in range(7)]
HOME=[(-.095,.52),(.095,.52),(-.18,.66),(.0,.67),(.18,.66),(-.085,.81),(.085,.81)];LAND=[(0,-.47),(-.23,-.38),(.23,-.38),(-.36,-.18),(.36,-.18),(-.12,-.17),(.12,-.17)]
def along(points,d):
    for a,b in zip(points,points[1:]):
        c=(b-a).length
        if d<c:return a+(b-a)*max(0,d)/c
        d-=c
    return points[-1].copy()
STEP=.36;shove=lambda x:int(max(0,x)/STEP)+ease((max(0,x)/STEP%1)/.55);jab=lambda x:max(0,sin(pi*min(1,(x/STEP%1)/.8)))
def inside(j,x,f,q):
    """x is seconds since the first push. Each push moves the queue down through the gap."""
    on=j in('push','deeper');key(layer,f,V((-3,0,.545)));w=1-.13*jab(x+.14);key(dome,f,scale=(w,1,1+.10*jab(x+.14)))
    for g,o in zip((-1,1),paws):
        a=.52;n=V((cos(a)/(WIDE*w),0,sin(a)/TALL)).normalized();key(o,f,V((g*(WIDE*w*cos(a)+n.x*.162),0,TOP+(1+.10*jab(x+.14))*TALL*sin(a)+n.z*.162)))
    n=shove(x+.22);go=.13*min(n,4.2)+.45*max(0,n-4.2);pts=[]  # Slow through the cells, then a rush.
    for k,(h,l) in enumerate(zip(HOME,LAND)):
        way=[V((h[0],0,h[1])),V((h[0]*.62,0,.44)),V((0,0,.20)),V((0,0,.00)),V((l[0],0,l[1]))];pts.append(along(way,go-.135*k))
    for _ in range(40):  # Nobody overlaps.
        for a in range(7):
            for b in range(a):
                d=pts[a]-pts[b];r=d.length
                if r<2.16*BLOB:n=d/r if r>1e-4 else V((1,0,0));n=n*(1.08*BLOB-r/2);pts[a]+=n;pts[b]-=n
    for k,(d,p) in enumerate(zip(gang,pts)):
        wob=sin(8*q+1.7*k);fell=p.z<.05;key(d,f,V((p.x,-.275,p.z+.004*wob)) if on else V((0,0,-20)),Q((0,1,0),.10*wob),(1+.05*wob,1,1-.05*wob));mood(d,f,False)

def sweat(f,t,rate,seed=4,life=.30):
    r=random.Random(seed);mid=pip.around(0,0,0)
    for k in range(int((t+life)*rate)+1):
        a=r.choice((-1,1))*r.uniform(.80,1.15);v=V((sin(a)*r.uniform(.5,.9),-.25,r.uniform(.5,1.1)));age=t-(k/rate-life);o=mid+V((sin(a)*.235,-.07,cos(a)*.235))
        if 0<=age<life:drips.put(f,clear(falling(o,v,age),.02),scale=1.25*min(1,(life-age)*8))
MOST=.073
def pose(j,t,u,f,q):
    p=pip;pts={};b=sin(2.1*q);show(wall,f,False);spin=ease((q-starts[71])/(starts[79]-starts[71]-.10));set_clock(dial,f,(14*60+10)+(0 if q<starts[71] else 60*6.6*spin if q<starts[79] else 60*6.6))
    inside(j,q-starts[22],f,q)
    both=lambda l,r,elbow=None:(p.hand('L',f,l),p.hand('R',f,r,elbow));ends=.42,.42+pi;out=(-.85,-.95,1.28)
    if j in('push','deeper'):
        m=p.stand(f,q);p.look(f);both(None,None);p.face(f,q);spot(f);park(f);return m,pts
    if j=='hook':
        g=.5+.5*sin(15*t);m=p.stand(f,q);p.look(f,-.30+.02*b,-.13,.02+.020*sin(15*t));R=.055
        both(beside(ends[0],R,.012*(1-g)),beside(ends[1],R,.012*(1-g)),out);p.face(f,q,mouth='wobble',brow=-.55,glance=(.012,-.012),wide=.98+.10*g);spot(f,R,squash=g,hot=.25+.35*g);park(f)
    elif j=='squeeze':
        g=.5+.5*sin(26*t);m=p.stand(f,q,tilt=.02*sin(26*t));p.look(f,-.16,-.12,.03+.035*sin(26*t));R=.055
        both(beside(ends[0],R,.003),beside(ends[1],R,.003),out);p.face(f,q,eyes='shut',mouth='wobble',brow=-.8,beads=1);spot(f,R,squash=.7+.5*g,hot=.6);park(f);sweat(f,t,40)
    elif j=='money':
        w=exp(-2.2*t);m=p.stand(f,q,lean=.02);p.look(f,-.16,.05,.04+.04*sin(9*t));h=p.hand('L',f,(.262,-.25,1.560+.014*abs(sin(8.5*t))));p.hand('R',f,(-.24,-.24,1.36+.02*sin(8.5*t)))
        p.face(f,q,mouth='sad',brow=-.95,glance=(.014,-.010));spot(f,.050,'worry',(.1,.5),hot=.3);park(f,bill=(h+Z*.0635,Q((0,1,0),.05+.09*sin(8.5*t))))
    elif j=='proud':
        w=ease(t*3);d=sin(13*t)*(1-ease((t-.95)*5));m=p.stand(f,q,lean=-.07*w);p.look(f,-.12+.05*b,-.16*w,.05)
        for k,g in(('L',1),('R',-1)):p.hand(k,f,V((.070*g,-.30,1.335+.045*g*d)))
        p.face(f,q,eyes='happy',mouth='grin' if t>.35 else 'smile');spot(f,.030,hot=.15);park(f)
    elif j=='didnt':
        e=ease((t-.20)/.12);m=p.stand(f,q);p.look(f,-.34,.02,.03);both(None,None);p.face(f,q,mouth='smile' if t<.42 else 'flat',brow=.7*ease((t-.42)*8),glance=(.016*ease((t-.40)*9),-.010*ease((t-.40)*9)),wide=1+.12*ease((t-.40)*9))
        spot(f,.046+.006*e+.005*sin(pi*span(t,.20,.45)),'smug',(-.7*ease((t-.35)*8),.45),e,hot=.3);park(f)
    elif j=='bigger':
        g=ease((t-.05)/.75);g+=.10*sin(4*pi*span(t,.05,1.0));R=.046+(MOST-.046)*g;m=p.stand(f,q);p.look(f,-.32,.0,.03+.03*g);both((.31,-.10,1.15),(-.31,-.10,1.15))
        p.face(f,q,mouth='oh' if t>.35 else 'flat',brow=.9,glance=(.015,-.010),wide=1+.14*g);spot(f,R,'smug',(-.6,.4),hot=.3+.35*g);park(f)
    elif j=='angrier':
        g=.5+.5*sin(20*t);m=p.stand(f,q);p.look(f,-.32+.008*sin(34*t),.0,.05);both(None,None);p.face(f,q,mouth='wobble',brow=1,glance=(.014,-.008),wide=1.1);spot(f,MOST*(1+.035*g),'angry',(-.55,.4),.92,hot=.55+.75*g);park(f)
    elif j=='scar':
        m=p.stand(f,q);p.look(f,-.30+.06*sin(4.2*t),.03+.05*u,.09+.03*sin(3*t));both(None,(-.19,-.22,1.42));p.face(f,q,mouth='sad',brow=1,glance=(.013,-.012));spot(f,mark=1);park(f);pts['scar']=p.mount.matrix_world@SPOT
    elif j=='off':
        a=ease((t-.30)/.42);m=p.stand(f,q);p.look(f,-.08*(1-a),.02-.03*a,.02);R=MOST*.94
        L,Rr=beside(.25,R,.012),p.touch(-.135,-.080,.010);arc=V((.0,-.07,0))*sin(pi*a);tr=.006*sin(9*t)
        both(L.lerp(V((.272,-.19,1.54+tr)),a)+arc+V((.05,0,0))*sin(pi*a),Rr.lerp(V((-.272,-.19,1.54-tr)),a)+arc)
        p.face(f,q,mouth='flat' if t<.95 else 'smile',brow=.5,glance=(.012*(1-a),-.008*(1-a)),wide=1+.10*a);spot(f,R,'worry' if t<.95 else 'smug',(.7*(1-a),.4),hot=.35);park(f)
    elif j=='hurts':
        g=max(0,sin(2*pi*t/.45));m=p.stand(f,q,lean=.02);p.look(f,-.40,.04,.10+.03*g);both((.27,-.20,1.24),(-.25,-.22,1.26));p.face(f,q,eyes='shut',mouth='wobble',brow=1);spot(f,MOST*(.92+.13*g),'angry',(-.3,.2),hot=.4+.8*g);park(f);pts['ow']=p.mount.matrix_world@(D*(HEAD+.03))
    elif j=='ice':
        R=MOST*.86;c=ease(t/.30);m=p.stand(f,q,lean=.01);p.look(f,.10,.02,-.05*c);out=(own(D*2)-own(D)).normalized();away=(out+V((.55,-.10,.10))).normalized()
        base=own(D*(HEAD+R*DEEP+.0085))+away*(.10*(1-c)+.004*max(0,sin(5*t))*c);side=(V((0,-.75,-1))-away*away.dot(V((0,-.75,-1)))).normalized();rot=Matrix((side.cross(away),side,away)).transposed().to_quaternion()
        h=base+away*.030+side*(WALL+GLOVE+.017);p.hand('L',f,h);p.hand('R',f)
        p.face(f,q,eyes='open' if t<.45 else 'happy',mouth='flat' if t<.45 else 'smile',brow=.3,glance=(.012,-.008));spot(f,R,'worry' if t<.45 else 'smug',(.4,.2),1 if t<.45 else .10,hot=.4-.3*c);park(f,bundle=(p.root+p.turn@base,rot),wrap=1)
    elif j=='wrap':
        land=max(0,.115*(1-(max(0,t-.06)/.28)**2)) if t<.34 else .022*abs(sin(pi*span(t,.34,.56)));s=ease((t-.62)/.42);m=p.stand(f,q,lean=.02);p.look(f,0,.30,.03*b);at=V((0,-.37,1.415+.008*b+.03*ease((t-1.1)*3)-.012*sin(pi*span(t,.33,.5))))
        ang=pi/2-atan2(1-s,s);n=V((sin(ang),0,-cos(ang)));al=V((cos(ang),0,sin(ang)));c=.030+.004*s
        for k,g in(('L',1),('R',-1)):w=V((WALL,0,0))+al*c+n*(GLOVE+.010+.012*s);p.hand(k,f,at+V((g*w.x,0,w.z)))
        p.face(f,q,mouth='oh' if t<.5 else 'smile',glance=(0,-.012),wide=1.05);spot(f,MOST*.8,'worry',(-.5,-.4),hot=.3);park(f,bundle=(at,Q(Z,.0)),drop=land,spin=Q((0,1,0),.5*land/.115),wrap=s)
    elif j=='treat':
        R=.050;g=ease((t-.22)/.35);back=ease((t-.72)/.30);m=p.stand(f,q);p.look(f,-.36,.02,.03);tip=own(D*(HEAD+R*DEEP+.010))+V((.012,-.010,.012));tip=tip+V((.034,-.030,.010))*g+V((.022,-.030,-.012))*back;rot=Q(Z,-.42)@Q((0,1,0),-.10)
        h=tip+rot@V((.105,0,-.0365-GLOVE-.003));p.hand('L',f,h);p.hand('R',f);p.face(f,q,mouth='smile',glance=(.014,-.010));spot(f,R*(1+.04*sin(9*t)*(1-g)),'worry' if g<.5 else 'smug',(.5,.3),1 if g<.5 else .10,hot=.25);park(f,gel=(p.root+p.turn@tip,rot),dab=g)
    elif j=='weeks':
        R=.056*(1-spin)**.8;m=p.stand(f,q,lean=.03);p.look(f,.10*sin(5*t),-.03,.05*sin(7*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,V((.170*g,-.30,1.165+.004*sin(8*t+g))))
        p.face(f,q,mouth='flat' if spin<.55 else 'smile',brow=.25*(1-spin),glance=(.010*sin(5*t),.008));spot(f,R if R>.004 else 0,'worry',(0,.5),hot=.3*(1-spin));park(f);pts['clock']=dial.location
    elif j=='look':
        w=ease(t*4);m=p.stand(f,q,lean=-.02);p.look(f,-.22+.44*ease(t/.75),-.05,.05*sin(6*t));both(None,None);p.face(f,q,eyes='happy' if t>.15 else 'open',mouth='grin',blush=1.12);spot(f);park(f)
        for n,x,z in(('a',.19,.08),('b',-.18,.00),('c',.135,-.09)):pts[n]=p.mount.matrix_world@V((x,-.16,z))
    elif j=='notouch':
        w=ease((t+.13)/.36);m=p.stand(f,q,lean=.01);p.look(f,.10*sin(5.5*t),.02,.06*sin(5.5*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,p.idle[k].lerp(V((g*(.215+.012*sin(11*t)),-.39,1.46+.012*sin(11*t+g))),w))
        p.face(f,q,eyes='open' if t<.6 else 'happy',mouth='grin',blush=1.1,wide=1.05);spot(f);park(f)
    elif j=='another':
        e=ease((t-.32)/.16);pop=ease((t-.22)/.12);m=p.stand(f,q);p.look(f,.02+.10*ease((t-.7)*3),.02,-.05*e);both(None,None)
        p.face(f,q,mouth='smile' if t<.55 else 'wobble',brow=.9*ease((t-.5)*5),glance=(-.021*e,-.016*e),wide=1+.10*e);spot(f,dot=.017*pop*(1+.35*sin(pi*span(t,.22,.42))+.06*sin(8*t)));park(f);pts['dot']=p.mount.matrix_world@on_head(-.120,-.078)
    else:
        up=ease(t/.22);w=sin(11*t)*up;m=p.stand(f,q,lean=.02);p.look(f,.03,.02,.07*sin(5.5*t))
        p.hand('R',f,p.idle['R'].lerp(V((-.285+.035*w,-.20,1.60+.008*abs(w))),up));h=p.hand('L',f,(.215,-.27,1.36+.006*b))
        p.face(f,q,eyes='open' if t<.55 else 'happy',mouth='grin',blush=1.12,wide=1.05);spot(f,dot=.015);park(f,gel=(h+V((-.105,0,GLOVE+.041)),Q((0,1,0),.03*w)))
    return m,pts
YEL,ICE,REDT,PEACH='#ffe183','#8fe9e0','#ff7b7b','#ffb59e'
near=((.045,-1.86,1.70),(.045,0,1.630),54);face=((0,-1.55,1.70),(0,0,1.680),56);mid=((.02,-2.35,1.62),(.02,0,1.45),50);tight=((.10,-1.36,1.69),(.045,0,1.682),58);cut=SKIN+V((0,-2.55,.52)),SKIN+V((0,0,.33)),41.5
shots=[(0,'hook','ONE TINY PIMPLE',YEL,*tight),(5,'squeeze','SQUEEZE!',REDT,(.90,-1.35,1.68),(.045,0,1.64),58),(9,'money','PAY UP',YEL,(.075,-1.80,1.70),(.075,0,1.655),52),
 (14,'proud','ALL OUT?',YEL,*mid),(20,'didnt','NOPE',REDT,*tight),(22,'push','INSIDE YOUR SKIN',YEL,*cut),(28,'deeper','DEEPER',REDT,*cut),
 (33,'bigger','BIGGER',REDT,(.05,-1.60,1.70),(.05,0,1.655),54),(37,'angrier','ANGRIER',REDT,(.06,-1.22,1.69),(.03,0,1.672),60),(39,'scar','MAYBE A SCAR',PEACH,*tight),(45,'off','HANDS OFF',ICE,(0,-2.0,1.70),(0,0,1.620),54),
 (52,'hurts','IF IT HURTS',REDT,(.075,-1.55,1.70),(.075,0,1.680),54),(55,'ice','ICE HELPS',ICE,(.30,-1.60,1.70),(.085,0,1.665),56),(60,'wrap','WRAP IT FIRST',ICE,(0,-1.65,1.74),(0,-.10,1.530),45),
 (67,'treat','TREAT IT',PEACH,(.125,-1.62,1.70),(.13,0,1.665),56),(71,'weeks','A FEW WEEKS',YEL,(.05,-2.45,1.60),(.06,0,1.495),44),(79,'look','CLEAR!',PEACH,*face),
 (82,'notouch','NO TOUCHING',ICE,(0,-2.10,1.62),(0,0,1.56),52),(87,'another','OH NO',REDT,*face),(91,'follow','FOLLOW FOR MORE',PEACH,*mid)]
shoot(shots,('deeper',lambda e,a,u:(e.lerp(SKIN+V((0,-2.45,.05)),ease(u*2)),a.lerp(SKIN+V((0,0,-.16)),ease(u*2)))),pose)
