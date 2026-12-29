import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from math import hypot
INK=paint('Face ink','0B0714');WHITE=paint('Face white','FFFFFF');PAPER=paint('Label','FFF6E8');GOLD=paint('Gold','F3C27A',.3,.16);LETTER=paint('Aubergine ink','2A1838')
VIOLET=paint('Treatment','8A5CF0',.25,.45);BLUE=paint('Moisturizer jar','4C9FEA',.3,.2);YELLOW=paint('Sunscreen tube','FFCB2E',.35,.25);ROSE=paint('Compact','F2547D',.3,.22);MINT=paint('Cleanser bottle','5FD3BD',.3,.22);CAP=paint('Cap white','FFF1E6',.3,.2)
LOTION=paint('Cream','FFFDF6',.32,.5);tint=LOTION.node_tree.nodes['Principled BSDF'].inputs;X=V((1,0,0));face=pip.mount
for n in ('Base Color','Emission Color'):tint[n].default_value=rgb('CBE5FF')
tint['Emission Strength'].default_value=.30  # Moisturizer is pale blue, so it shows on a white face.

# ---- Five products. Origin at the base, label on -Y.
def slab(name,rows,mat,root,ink=.0035,n=48):
    p=lambda a,r:r*(1 if a>0 else -1)*abs(a)**.45
    verts=[(p(cos(2*pi*k/n+.01),a),p(sin(2*pi*k/n+.01),b),z) for a,b,z in rows for k in range(n)];m=len(rows)
    return geom(name,verts,[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(m-1) for k in range(n)]+[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))],mat,root,ink=ink,smooth=True)
def word(body,at,width,mat,root):
    t=text(body,at,.02,mat,root,0);bpy.context.view_layer.update();t.data.size*=width/t.dimensions.x;return t
def label(body,z,y,w,h,root,lift=0):box('Label',(0,-y-.0008,z),(w,.002,h),PAPER,root,.0006);word(body,(0,-y-.0024,z+lift),w*.92,LETTER,root)
treatment=node('Treatment bottle');slab('Body',[(.044,.026,0),(.048,.029,.005),(.048,.029,.092),(.040,.025,.106),(.016,.015,.112),(.016,.015,.122)],VIOLET,treatment);label('TREATMENT',.046,.029,.088,.040,treatment)
stopper=node('Stopper',None,treatment);lathe('Collar',[(.021,.118),(.021,.134),(.016,.137)],GOLD,stopper,ink=.003);lathe('Bulb',[(.013,.136),(.017,.148),(.016,.166),(.008,.178)],LETTER,stopper,ink=.003)
moisturizer=node('Moisturizer jar');slab('Body',[(.060,.044,0),(.066,.049,.005),(.066,.049,.064),(.060,.044,.069)],BLUE,moisturizer);slab('Lid',[(.066,.049,.069),(.068,.051,.072),(.068,.051,.092),(.062,.046,.098)],CAP,moisturizer);label('MOISTURIZER',.035,.049,.122,.038,moisturizer)
sunscreen=node('Sunscreen tube');slab('Tube',[(.040,.024,.030),(.047,.027,.036),(.050,.026,.130),(.051,.012,.166),(.051,.005,.182)],YELLOW,sunscreen);slab('Cap',[(.036,.022,0),(.038,.024,.004),(.038,.024,.030)],paint('Sunscreen cap','FF8A3D',.3,.2),sunscreen);label('SUNSCREEN',.084,.0275,.092,.076,sunscreen,-.020)
def sunny(r,mat,ray,root,at,n=10,depth=.0010):
    """A flat sun facing -Y."""
    o=node('Sunny',None,root,at);geom('Disc',[(r*cos(2*pi*k/40),0,r*sin(2*pi*k/40)) for k in range(40)],[tuple(range(40))],mat,o)
    for k in range(n):a=2*pi*k/n;s,c=V((cos(a),0,sin(a))),V((-sin(a),0,cos(a)));geom('Ray',[s*r*1.25-c*r*.22,s*r*1.25+c*r*.22,s*r*1.75],[(0,1,2)],ray,o)
    return o
ORANGE=paint('Sun orange','FF8A1F');sunny(.0125,ORANGE,ORANGE,sunscreen,(0,-.0300,.099))
cleanser=node('Cleanser bottle');slab('Body',[(.046,.028,0),(.050,.031,.005),(.050,.031,.120),(.042,.027,.136),(.018,.016,.144),(.018,.016,.150)],MINT,cleanser);label('CLEANSER',.066,.031,.092,.046,cleanser)
lathe('Pump collar',[(.021,.148),(.021,.164),(.012,.168)],CAP,cleanser,ink=.003);tube('Pump',[(0,0,.166),(0,0,.190),(-.004,0,.196),(-.042,0,.191)],.0066,CAP,cleanser,ink=.0028)
makeup=node('Makeup compact');lathe('Pan',[(.060,0),(.064,.004),(.064,.016),(.060,.020)],ROSE,makeup,ink=.0035);lathe('Powder',[(.051,.0195),(.049,.0212)],paint('Powder','FFB9B0'),makeup)
lid=node('Lid',None,makeup,(0,.060,.016));lid.rotation_quaternion=Q(X,-.16)
for n,prof,m,k in (('Lid shell',[(.058,0),(.064,.003),(.064,.011),(.061,.014)],ROSE,.0035),('Lid face',[(.054,.0135),(.053,.0150)],PAPER,0)):lathe(n,prof,m,lid,(0,0,.066),ink=k).rotation_quaternion=Q(X,pi/2)
word('MAKEUP',(0,-.0158,.066),.094,LETTER,lid)
puff=node('Puff');orb('Pad',(0,0,0),(.041,.041,.014),paint('Puff pink','FFD9DF'),puff,ink=.0035);tube('Ribbon',[(.0425*cos(a),.0425*sin(a),0) for a in [2*pi*k/40 for k in range(40)]],.0026,ROSE,puff,closed=True)
goods=dict(treatment=treatment,moisturizer=moisturizer,sunscreen=sunscreen,cleanser=cleanser,makeup=makeup)
# ---- The dropper out of the treatment bottle, tip at the origin.
dropper=node('Dropper');lathe('Glass tube',[(.0022,0),(.0050,.012),(.0060,.055)],paint('Dropper glass','C9B4FF',.2,.35),dropper,ink=.0022);lathe('Collar',[(.014,.053),(.014,.070)],GOLD,dropper,ink=.0025);lathe('Bulb',[(.011,.069),(.016,.082),(.016,.102),(.008,.114)],LETTER,dropper,ink=.0028)
# ---- A doctor's note.
note=node('Note');box('Sheet',(0,0,.100),(.166,.006,.200),PAPER,note,.003,.0038);box('Header',(0,-.0036,.177),(.160,.002,.038),paint('Doctor teal','1F9C94'),note)
word("DOCTOR'S NOTE",(0,-.0052,.177),.140,WHITE,note);word('TREATMENT:',(0,-.0040,.130),.126,LETTER,note);word('ONLY AT NIGHT',(0,-.0040,.096),.144,paint('Note violet','6A3FD6'),note)
for z in (.066,.050):box('Rule',(0,-.0036,z),(.132,.0008,.0022),paint('Rule grey','C9BBD0'),note)
tube('Signature',[(-.010+.062*k/30,-.0044,.024+.008*sin(1.15*k)*(1-k/40)) for k in range(31)],.0013,LETTER,note)
towel=cloth('Towel',.21,.25,paint('Cotton','FFE9DC'),paint('Mint','8FD8D0'),fold=.010,wrap=True)
for n,o in dict(**goods,puff=puff,dropper=dropper,note=note,towel=towel).items():solid(n,o)

# ---- On the face: thick moisturizer, beads of treatment, foam, dots.
PX,PZ,RX,RZ,THICK=.100,-.094,.054,.040,.022
high=lambda dx,dz:THICK*max(0,1-hypot(dx/RX,dz/RZ)**3)**.5*(1+.17*sin(190*dz+40*dx))
def dollop(g):
    base=on_head(g*PX,PZ);verts=[on_head(g*PX,PZ,high(0,0))-base];n,m=40,9
    for j in range(1,m+1):
        for k in range(n):
            a=2*pi*k/n;w=1+.07*sin(3*a+g)+.05*sin(5*a);x,z=RX*j/m*cos(a),RZ*j/m*sin(a);verts.append(on_head(g*(PX+x*w),PZ+z*w,high(x,z) if j<m else -.002)-base)
    o=geom('Dollop',verts,[(0,1+k,1+(k+1)%n) for k in range(n)]+[(1+(j-1)*n+k,1+j*n+k,1+j*n+(k+1)%n,1+(j-1)*n+(k+1)%n) for j in range(1,m) for k in range(n)],LOTION,face,base,smooth=True);return inked(o,.0036)
pads=[dollop(g) for g in (1,-1)]
def gem(r,parent=None):
    o=node('Treatment bead',None,parent);orb('Drop',(0,0,0),(r,r*.80,r*1.10),VIOLET,o,ink=.0026 if r<.03 else .007);orb('Drop glint',(-r*.34,-r*.66,r*.40),(r*.24,r*.12,r*.32),WHITE,o);return o
SEAT=[(-.026,.015,.0085),(.006,.020,.0110),(.030,.004,.0085),(-.012,-.006,.0100),(.014,-.012,.0080)]  # Where each bead sits on the cream.
beads=[(g,x,z,r,gem(r,face)) for g in (1,-1) for x,z,r in SEAT]
def marks(spots,mat,ink=1.2):
    out=[]
    for x,z,r,h in spots:
        root=node('Mark',None,face,on_head(x,z));out.append(root)
        for l,w,m in ((.0030,ink,INK),(.0040,1,mat)):
            if w:o=oval(x,z,r*w,h*w,m,face,l);o.parent=root;o.location-=root.location
    return out
DABS=[(g*x,z,r,r) for x,z,r in ((.088,-.066,.0100),(.122,-.074,.0115),(.098,-.102,.0105)) for g in (-1,1)];dabs=marks(DABS,paint('Treatment dab','8A5CF0'))
sheen=marks([(g*.106,-.082,.046,.033) for g in (1,-1)],paint('Treatment sheen','E3D6FF'),0)
dots=marks([(.108,-.066,.0140,.0140),(-.108,-.066,.0140,.0140),(0,-.028,.0115,.0115),(0,.034,.0150,.0150),(0,-.128,.0130,.0130)],paint('Sunscreen dot','FFD84A'))
rng=random.Random(4);foam=[]
while len(foam)<34:
    x,z=rng.uniform(-.155,.155),rng.uniform(-.150,.048)
    if hypot(x,z)<.160 and abs(abs(x)-.070)>(.044 if z>-.060 else 0) and not(abs(x)<.040 and -.100<z<-.045):foam.append(orb('Foam',on_head(x,z,-.004),rng.uniform(.010,.0165),paint('Foam','FFF8F4',.5,.22),face,ink=.0026))
for o in (*pads,*(b[4] for b in beads)):solid('head',o)
powder=Bits(lambda k:orb('Powder puff',(0,0,0),.006,paint('Powder','FFB9B0'),None,.0018),24)
fall=gem(.0090)  # The drop on its way from the dropper.

# ---- A cut through the skin.
root,layer=skin();TOP=.500
goo=Bits(lambda k:gem(.050),16);pools=[orb('Treatment film',(0,0,0),(.128,.20,.036),VIOLET,None,.006) for _ in range(5)]
ROUTE=[(.30,1.05),(.30,.62),(.30,.43),(.150,.265),(.115,.150),(.045,.040)]
def route(d):
    d=max(0,min(len(ROUTE)-1.001,d));k=int(d);v=d-k;(a,b),(c,e)=ROUTE[k],ROUTE[k+1];return a+(c-a)*v,b+(e-b)*v
def rests(x,slide):x-=slide;return .525+(.135+.022*sin(7*x)+.012*sin(17*x))  # Top of the moisturizer.
def inside(j,t,u,f,q):
    """Moisturizer first keeps the treatment off the skin. Treatment first touches it."""
    slide=dict(ontop=1.45,compare=-.06,direct=-3.).get(j,-.72+2.2*ease(u*1.15));key(layer,f,V((slide,0,.578 if j=='after' else .545)));P=lambda x,z:SKIN+V((x,-.26,z));pts={};put=lambda x,z,s=1.,sq=1.,y=-.12:goo.put(f,SKIN+V((x,y,z)),Q((0,1,0),.10*sin(5*q+9*x)),(s,s,s*sq))
    if j in('ontop','compare'):
        for k,(x,s) in enumerate(((-.44,1.15),(-.24,.95),(.0,1.25),(.24,1.),(.44,1.10)) if j=='ontop' else ((-.45,1.05),(-.25,1.25))):
            b=max(0,1-t/.26)*.5*(k%2==0) if j=='ontop' else 0;x+=.014*sin(3.2*q+2*k);sq=1-.10*sin(9*q+1.7*k)-.12*exp(-6*max(0,t-.26))*(k%2==0)*cos(22*t);put(x,rests(x,slide)+.046*s*sq+b*b,s,sq)
    for k,o in enumerate(pools):
        x=(-.60,0,.60,-.30,.30)[k];grow=dict(direct=ease((t-.16-.10*abs(k-1))/.40)*(k<3),compare=(k in(1,2))*ease((t+.12)/.5),after=k<3).get(j,0)
        if j=='compare' and k==1:x=.045;grow*=.58
        key(o,f,SKIN+V((x,0,TOP-.012)) if grow else AWAY,scale=(max(.001,grow),1,(.92+.10*sin(4*q+k))*max(.001,grow)))
    if j in('compare','direct'):
        for side in ((1,) if j=='compare' else (1,-1)):
            for k in range(6):
                d=5*((t+.55 if j=='compare' else t-.02)/1.5)-.72*k;x,z=route(d)
                if 0<d<4.99:put(side*x,z,.86 if d>1 else 1.,1+.18*(d<1),-.20)
    if j=='direct':
        for x,delay in ((-.60,0),(0,0),(.60,0)):
            h=1.05-3.6*(t+.02)**2
            if h>TOP+.05:put(x,h,1.1,1.15)
    if j=='ontop':pts={'TREATMENT':P(0,.885),'MOISTURIZER':P(0,.585),'SKIN':P(0,.225)}
    elif j=='compare':pts={'MOISTURIZER\nFIRST':P(-.255,.885),'TREATMENT\nFIRST':P(.235,.885),'SKIN':P(-.30,.225)}
    elif j=='direct':pts={'1':P(-.405,.800),'CLEAN\nSKIN':P(0,.275)}
    else:
        pts={'2':P(-.375,.835),'SKIN':P(0,.225),'TREATMENT':P(0,.395)}
        if u>.42:pts['MOISTURIZER']=P(.06,.625)
    return pts

# ---- Night turns to morning.
night=[o for o in bpy.data.objects if o.name=='Moon' or o.name.split('.')[0]=='Star'];dawn=sunny(.105,paint('Morning sun','FFE27A',None,.35),paint('Morning ray','FFB83D',None,.2),None,(1.04,1.472,2.20),12)
SKY=paint('Night','2C3E7C').node_tree.nodes['Emission'].inputs[0];GLOW=s.world.node_tree.nodes['Background'].inputs[0]
blend=lambda a,b,v:V(a).lerp(V(b),v)
LIGHTS=dict([('Moonlight',(26,'8FA9FF',95,'FFDC92')),('Fill',(22,'FFB3C4',34,'FFDDB8')),('Mirror key',(62,'FFD9B8',66,'FFE8CC'))])
def morning(f,v,q):
    for o in night:key(o,f,scale=float(v<.5))
    key(dawn,f,None,Q((0,1,0),.5*q),float(v>.5));SKY.default_value=(*blend(rgb('2C3E7C')[:3],rgb('7CCBF7')[:3],v),1);SKY.keyframe_insert(data_path='default_value',frame=f)
    GLOW.default_value=(*blend((.23,.135,.25),(.46,.34,.36),v),1);GLOW.keyframe_insert(data_path='default_value',frame=f)
    for n,(e0,c0,e1,c1) in LIGHTS.items():
        b=bpy.data.lights[n];b.energy=e0+(e1-e0)*v;b.color=blend(rgb(c0)[:3],rgb(c1)[:3],v)
        for d in('energy','color'):b.keyframe_insert(data_path=d,frame=f)
show(wall,1,False)

# ---- Posing helpers.
REST=COUNTER+.0006;hop=lambda t,h=.03,d=.22:h*max(0,4*span(t,0,d)*(1-span(t,0,d)));rock=lambda a:Q((0,1,0),a)
shown=lambda t:(V((0,-.78,REST+hop(t,.022,.26)+.0021*abs(sin(5*t)))),rock(.03*sin(5*t)))  # In front of him, rocking on its base edge.
def props(f,open_=False,wrap=0.,**at):
    """Everything is keyed on every frame: where it is, or out of sight."""
    for n,o in dict(**goods,puff=puff,dropper=dropper,note=note,towel=towel,fall=fall).items():key(o,f,*at.get(n,(AWAY,Q())))
    key(stopper,f,scale=float(not open_));k=towel.data.shape_keys.key_blocks['Wrap'];k.value=wrap;k.keyframe_insert(data_path='value',frame=f)
def skinned(f,q,pad=0.,bead=0,dab=0.,film=0.,dot=0.,suds=0.):
    for o in pads:key(o,f,scale=pad)
    for k,(g,x,z,r,o) in enumerate(beads):
        z-=.0032*min(q,4)+.0010*sin(5*q+k);x+=.0008*sin(6*q+2*k);v=bead(k) if callable(bead) else bead;at=on_head(g*(PX+x),PZ+z,high(x,z)+r*.42);key(o,f,at,(-at).to_track_quat('Y','Z')@rock(.10*sin(4*q+k)),v*(1+.05*sin(8*q+1.3*k)))
    for group,v in ((dabs,dab),(sheen,film),(dots,dot)):
        for k,o in enumerate(group):key(o,f,scale=float(max(0,v(k) if callable(v) else v)))
    for k,o in enumerate(foam):key(o,f,scale=suds*(1+.16*sin(9*q+1.9*k)))
def pour(f,t,origins,rate,life=.46,speed=.10,seed=9):
    r=random.Random(seed)
    for k in range(int((t+life)*rate)+1):
        born=k/rate-life;p=V(origins[r.randrange(len(origins))]);v=V((r.uniform(-1,1)*speed,-r.uniform(.3,1)*speed,0));size=r.uniform(.8,1.4);age=t-born
        if 0<=age<life:drips.put(f,clear(falling(p,v,age),.02),scale=size)
def fists(f,q,x=.312,y=-.47):
    for k,g in(('L',1),('R',-1)):pip.hand(k,f,(g*x,y,COUNTER+GLOVE+.004+.010*max(0,sin(7*q+g))),elbow=(g*.62,-.05,1.30))
def rub(f,w,gap,x=.122,z=-.080,r=.016):
    for k,g in(('L',1),('R',-1)):pip.hand(k,f,pip.touch(g*(x+r*cos(w)),z+r*1.3*sin(w),gap))
def drip(f,x,z,gap,back=0.):
    """His right glove brings the dropper to a spot on the face. Returns the tip."""
    bpy.context.view_layer.update();d=V((-.60,-.66,.02)).normalized();spot=face.matrix_world@on_head(x,z,gap);tip=spot+d*(.012+back);pip.hand('R',f,tip+d*(.114+GLOVE+.003),elbow=(-.62,-.20,1.25));return tip,d.to_track_quat('Z','Y'),spot
NUM,LOW=(-.245,0,1.848),(-.285,0,1.365)  # Where the step number sits, standing and behind the counter.
LINE=dict(treatment=-.208,moisturizer=-.078,sunscreen=.062,makeup=.194);JUMBLE=dict(sunscreen=-.252,makeup=-.126,cleanser=.006,moisturizer=.134,treatment=.258)
def pose(j,t,u,f,q):
    p=pip;pts={};b=sin(2.1*q);use={};on={};day=float(j in('morning','spf','makeup','last','lineup','note','follow'));set_clock(dial,f,(7*60+30 if day else 21*60+10)+q/2);morning(f,day,q);h=None
    stand=lambda lean=.02,**k:p.stand(f,q,lean=lean,**k);crouch=lambda low=.44,lean=.06:p.stand(f,q,lean=lean,low=low);held=lambda n,at,turn=None:use.update({n:(at+Z*(GLOVE+.005),turn or Q())})
    if j in('ontop','compare','direct','after'):
        m=stand();p.look(f);p.hand('L',f);p.hand('R',f);p.face(f,q);skinned(f,q);props(f);pts=inside(j,t,u,f,q);goo.done(f);powder.done(f);return m,pts
    key(layer,f,V((-3,0,.545)));[key(o,f,AWAY) for o in pools];goo.done(f)
    if j=='hook':
        m=stand(.03);p.look(f,.05*sin(2.6*t+.3),.03,.05*sin(3*t+.5));p.hand('R',f,(-.300,-.20,1.36+.010*sin(4*t)),elbow=(-.62,-.05,1.12));h=p.hand('L',f,(.196,-.27,1.388+.006*b))
        p.face(f,q,mouth='sad',brow=1,glance=(.004*sin(2*t),-.013),wide=1.06,blush=0);on=dict(pad=1.,bead=1.);held('moisturizer',h,rock(.04*sin(5*t)))
    elif j=='drop':
        m=stand(.03);p.look(f,.16+.03*sin(3*t),.02,.05*sin(2.4*t));cyc=(t-.10)/.36;k=int(max(0,cyc));w=cyc-k;x,z,r=SEAT[k%3];z-=.0032*q;tip,turn,spot=drip(f,-(PX+x),PZ+z,high(x,z)+.010,.012+.010*sin(pi*min(1,max(0,w)))**2)
        h=p.hand('L',f,(.170,-.27,1.365+.006*b));held('treatment',h,rock(.04*sin(4*t)));use.update(open_=True,dropper=(tip,turn));p.face(f,q,mouth='flat',brow=.8,glance=(-.010,-.012),blush=0)
        on=dict(pad=1.,bead=lambda n:1. if n<5 or n-5>=3 else ease((t-.10-.36*(n-5)-.20)/.08))
        if 0<=cyc<3 and w<.62:use['fall']=(tip.lerp(spot,ease(w/.60)),Q())
    elif j=='mixed':
        m=crouch(.38,.03);p.look(f,-.26+.52*ease(u),.20,.04*b);fists(f,q,.330,-.455);p.face(f,q,mouth='flat',brow=.8,glance=(-.012+.024*u,-.014),blush=.4)
        for k,(n,x) in enumerate(JUMBLE.items()):use[n]=(V((x,-.62,REST+hop(t-.10-.24*k,.026,.26))),rock(.0))
    elif j=='wash':
        w=11*t;m=stand(.03);p.look(f,.04*sin(w*.5),.02,.04*sin(w*.5));rub(f,w,.018,.126,-.078,.018);p.face(f,q,eyes='shut',mouth='flat',brow=.1,beads=1,blush=.4);on=dict(suds=1.);pour(f,t,[p.on_face(x,z,.030) for x,z in((.09,-.135),(-.09,-.135),(0,-.155),(.04,-.15),(-.04,-.15))],22)
    elif j=='cleanser':
        w=10*t+1;m=crouch();p.look(f,.04*sin(w*.5),.05,.04*sin(w*.5));rub(f,w,.018,.140,-.074,.016);p.face(f,q,eyes='shut' if t<.55 else 'happy',mouth='smile',blush=.4);on=dict(suds=1.);use['cleanser']=shown(t)
    elif j=='pat':
        press=.5+.5*sin(2*pi*t/.40-pi/2);m=stand();p.look(f,-.10-.03*press,.03,-.05-.03*press);az=.62;off=.045*(1-press);at=p.around(az,-.060,WRAP+off)
        p.hand('L',f,p.around(az,-.060,WRAP+off+.078));p.hand('R',f);p.face(f,q,eyes='shut' if t<.75 else 'open',mouth='smile',beads=1-ease((t-.15)/.75),blush=.5);use.update(towel=(at-Z*.125,Q(Z,az)),wrap=.45+.55*press)
    elif j=='pick':
        e=ease(t/.30);m=stand();p.look(f,.26,.06,.05+.03*b);h=p.hand('L',f,V((.215,-.24,1.24)).lerp(V((.160,-.33,1.385+.007*sin(3*t))),e));p.hand('R',f);p.face(f,q,mouth='flat' if t<.9 else 'smile',brow=.25,glance=(.013,-.012),blush=.5);held('treatment',h,rock(.07*sin(3.4*t)));pts['1']=NUM
    elif j=='apply':
        m=stand();p.look(f,.24,.00,.06+.02*sin(3*t));cyc=(t-.06)/.34;k=int(max(0,min(2,cyc)));w=cyc-k;x,z=DABS[2*k][:2];tip,turn,spot=drip(f,x,z,.004,.012+.016*(1-ease(min(1,max(0,w))*3)))
        h=p.hand('L',f,(.175,-.27,1.345+.006*b));held('treatment',h,rock(.04*sin(4*t)));use.update(open_=True,dropper=(tip,turn));p.face(f,q,mouth='smile',brow=.2,glance=(-.012,-.010),blush=0);on=dict(dab=lambda n:1. if n%2 else ease((t-.06-.34*(n//2)-.16)/.07))
        if 0<=cyc<2.5 and w<.5:use['fall']=(tip.lerp(spot,ease(w/.48)),Q())
        pts['1']=NUM
    elif j=='cream':
        w=11*t+1.2;m=crouch();p.look(f,.04*sin(w*.5),.05,.04*sin(w*.5));e=ease((t-.10)/.60);rub(f,w,.032+.05*(1-ease(t/.22)),.150,-.086,.014);p.face(f,q,eyes='open' if t<.45 else 'happy',mouth='smile',glance=(0,-.010),blush=0);on=dict(film=1.,dab=1.,pad=.90*e);use['moisturizer']=shown(t);pts['2']=LOW
    elif j=='morning':
        e=ease(t/.35);m=stand(-.02);p.look(f,.55*e,-.12*e,.05*sin(4*t));p.hand('R',f);p.hand('L',f);p.face(f,q,mouth='smile',brow=.1,glance=(.014*e,.006*e),wide=1.05,blush=.5)
    elif j=='spf':
        w=11*t;m=crouch();e=ease((t-.55)/.22);p.look(f,.04*sin(w*.5)*e,.05,.05*sin(3*t));p.face(f,q,eyes='open' if t<.72 else 'happy',mouth='smile',blush=.3);rub(f,w,.012+.075*(1-e),.146,-.074,.016);on=dict(dot=lambda k:ease((t+.20-.11*k)*8)*(1-ease((t-.95-.04*k)/.45)));use['sunscreen']=shown(t);pts['3']=LOW
    elif j=='makeup':
        e=ease(t/.28);m=stand();p.look(f,.20,.08,.05*sin(3*t));h=p.hand('L',f,V((.215,-.26,1.22)).lerp(V((.145,-.34,1.350+.006*sin(4*t))),e));held('makeup',h,rock(.04*sin(4*t)));r=p.hand('R',f,(-.215+.008*sin(5*t),-.27,1.375+.014*sin(6*t)),elbow=(-.62,-.08,1.12));use['puff']=(r-Y*(GLOVE+.018),Q(X,pi/2)@Q(Z,.2*sin(5*t)))
        p.face(f,q,mouth='smile',brow=.2,glance=(.012,-.012),blush=0);pts['4']=NUM
    elif j=='last':
        T=.34;w=sin(2*pi*t/T-.6);press=max(0,w);m=stand();p.look(f,.26,.0,.07+.02*press);bpy.context.view_layer.update();out=(face.matrix_world.to_3x3()@on_head(-.112,-.072)).normalized();mid=face.matrix_world.translation;gap=.055*(1-press)
        p.hand('R',f,mid+out*(HEAD+.036+GLOVE+gap),elbow=(-.62,-.15,1.15));use['puff']=(mid+out*(HEAD+.0185+gap),out.to_track_quat('Z','Y'));h=p.hand('L',f,(.170,-.28,1.340+.006*b));held('makeup',h,rock(.03*sin(4*t)));p.face(f,q,eyes='open' if t<.60 else 'happy',mouth='smile' if t<.60 else 'grin',blush=.35+.95*ease(t/.9))
        for k in range(24):  # Loose powder.
            r=random.Random(k);age=t-T*(k//6)-.14;side=V((r.uniform(-1,1),-.3,r.uniform(-.4,1)))
            if 0<=age<.42:powder.put(f,clear(mid+out*(HEAD+.030)+out.cross(side).normalized()*.056+side*(.16*age)-Z*.25*age*age,.009),None,(1-age/.42)*r.uniform(.7,1.3))
        pts['4']=NUM
    elif j=='lineup':
        m=crouch(.36,.02);p.look(f,.10*sin(2.6*t),.12,.05*sin(3*t));h=p.hand('L',f,(.268,-.30,1.205+.006*sin(4*t)),elbow=(.66,-.02,1.05));p.hand('R',f,(-.312,-.47,COUNTER+GLOVE+.004+.010*max(0,sin(7*q))),elbow=(-.62,-.05,1.30));held('note',h,rock(.03*sin(4*t)));p.face(f,q,mouth='smile',brow=.2,glance=(.006,-.010),blush=1)
        for k,(n,x) in enumerate(LINE.items()):use[n]=(V((x,-.62,REST+hop(t-.04-.13*k,.022,.22))),Q());pts[str(k+1)]=(x,-.62,COUNTER+.232)
        use['puff']=(use['makeup'][0]+V((0,-.004,.0375)),Q())
    elif j=='note':
        e=ease((t-.10)/.4);m=stand();p.look(f,.24,.08+.05*sin(5*t)*e,.05*b);h=p.hand('L',f,(.172,-.34,1.385+.006*sin(4*t)));p.hand('R',f);held('note',h,rock(.035*sin(3.6*t)));p.face(f,q,mouth='flat',brow=.3,glance=(.012-.004*sin(9*t),-.010-.004*e),wide=1.04,blush=.8)
    elif j=='those':
        near=ease((t-.12)/.28);w=8*t;m=crouch(.42,.04);p.look(f,-.03,.03+.05*sin(6*t),.04*sin(3*t));p.hand('R',f,p.touch(-.140+.010*cos(w),-.076+.012*sin(w),.008+.08*(1-near)));p.hand('L',f,(.318,-.46,COUNTER+GLOVE+.004+.008*max(0,sin(8*q))),elbow=(.64,-.05,1.30));p.face(f,q,mouth='smile',eyes='open' if t<.60 else 'happy',glance=(.004,-.012),blush=.8)
        on=dict(dab=1.);use.update(note=(V((.085,-.66,REST+.0005)),rock(.0)),treatment=(V((-.085,-.68,REST+hop(t-.05,.024,.26))),Q()))
    else:
        up=ease(t/.22);w=sin(11*t)*up;m=stand();p.look(f,.03,.02,.07*sin(5.5*t));p.hand('R',f,p.idle['R'].lerp(V((-.285+.035*w,-.20,1.60+.008*abs(w))),up));h=p.hand('L',f,(.215,-.27,1.36+.006*b))
        p.face(f,q,eyes='open' if t<.55 else 'happy',mouth='grin',blush=1.12,wide=1.05);held('moisturizer',h,rock(.05*w))
    skinned(f,q,**on);props(f,**use);powder.done(f);return m,pts
YEL,ICE,BAD,PEACH,LILAC='#ffe183','#8fe9e0','#ff7b7b','#ffb59e','#c9adff'
near=((.045,-1.75,1.68),(.045,0,1.620),54);left=((.0,-1.80,1.68),(.0,0,1.610),52);mid=((.02,-2.35,1.62),(.02,0,1.45),50);macro=((0,-1.95,1.27),(0,0,1.083),49);cut=(SKIN+V((0,-2.55,.70)),SKIN+V((0,0,.42)),46);row=((.02,-1.98,1.36),(.02,0,1.09),46)
shots=[(0,'hook','WRONG ORDER',BAD,(.040,-1.55,1.68),(.040,0,1.625),54),(6,'drop','TREATMENT ON TOP',BAD,*left),(11,'ontop','SITS ON TOP',BAD,*cut),(13,'mixed','ORDER MATTERS',YEL,(-.05,-1.98,1.36),(-.05,0,1.09),45),(18,'compare','ORDER MATTERS',YEL,*cut),
 (23,'wash','WASH YOUR FACE',ICE,*left),(28,'cleanser','GENTLE CLEANSER',ICE,*macro),(32,'pat','PAT DRY',ICE,*near),(36,'pick','TREATMENT',LILAC,*left),(43,'apply','TREATMENT NEXT',LILAC,*left),(46,'direct','ON CLEAN SKIN',LILAC,*cut),
 (51,'cream','MOISTURIZER',ICE,*macro),(54,'after','AFTER TREATMENT',ICE,*cut),(56,'morning','IN THE MORNING',YEL,(-.33,-2.0,1.60),(.27,0,1.72),40),(59,'spf','SUNSCREEN',YEL,*macro),(63,'makeup','MAKEUP',PEACH,*left),(67,'last','MAKEUP GOES LAST',PEACH,*left),
 (71,'lineup','THE USUAL ORDER',YEL,*row),(76,'note',"DOCTOR'S NOTE",ICE,*near),(78,'those','FOLLOW YOUR DOCTOR',ICE,*macro),(80,'follow','FOLLOW FOR MORE',PEACH,*mid)]
shoot(shots,('mixed',lambda e,a,u:(e+X*.10*ease(u),a+X*.10*ease(u))),pose)
