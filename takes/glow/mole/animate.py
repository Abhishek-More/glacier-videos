import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
INK,WHITE=paint('Face ink','0B0714'),paint('Face white','FFFFFF');PAPER=paint('Label','FFF6E8');GOLD=paint('Gold','F3C27A',.3,.16);LETTER=paint('Aubergine ink','2A1838')
face=pip.mount;said=lambda k,q:q-starts[k]  # Seconds since a word began.
last={}
def put(o,f,at=None,rotation=None,scale=1):
    """key(), but only on the frames where something changes."""
    now=(tuple(at) if at is not None else None,tuple(rotation) if rotation is not None else None,scale);old=last.get(o.name)
    if old and old[0]==now:last[o.name]=(now,f);return
    if old:key(o,old[1],*old[0])
    key(o,f,at,rotation,scale);last[o.name]=(now,f)

# ---- The mole: a picture laid on the skin. x runs to screen right and y up, in units of U. No picture reaches past EDGE.
U,EDGE=.036,1.5
RIM=[(0,.78),(25,.80),(45,.93),(62,.79),(85,.87),(108,.98),(124,.82),(146,1.03),(168,1.17),(186,.97),(205,1.21),(226,1.04),(240,1.08),(254,.84),(275,.92),(300,.84),(322,.80),(342,.78)]
def rim(deg):
    """Distance to the edge at an angle, a smooth curve through RIM. The left side is ragged."""
    deg=np.asarray(deg,float)%360;a=np.array([p[0]-360 for p in RIM[-2:]]+[p[0] for p in RIM]+[p[0]+360 for p in RIM[:3]],float);r=np.array([p[1] for p in RIM[-2:]+RIM+RIM[:3]])
    k=np.clip(np.searchsorted(a,deg,'right')-1,1,len(a)-3);t=(deg-a[k])/(a[k+1]-a[k]);p,q,m,n=r[k-1],r[k],r[k+1],r[k+2]
    return q+(m-p)*t/2+(p-2.5*q+2*m-n/2)*t*t+(1.5*(q-m)+(n-p)/2)*t**3
def step(d,w):t=np.clip(.5-d/w,0,1);return t*t*(3-2*t)
def picture(name,shape=1,shades=1,n=1024):
    """shape 0 is round and even, 1 is uneven with a soft lower right edge. shades 0 is one brown."""
    y,x=np.mgrid[0:n,0:n];x,y=((v+.5)/n*2*EDGE-EDGE for v in (x,y));r=np.hypot(x,y);deg=np.degrees(np.arctan2(y,x));tone=lambda h:np.array([c/255 for c in bytes.fromhex(h)])
    soft=np.clip(1.5-np.abs((deg+30+180)%360-180)/48,0,1);soft=soft*soft*(3-2*soft)*shape;edge=.90+(rim(deg)+(1-soft)*(.012*np.sin(np.radians(17*deg))+.009*np.sin(np.radians(31*deg+40)))-.90)*shape;fine=6*EDGE/n
    alpha=1-(1-step(r-edge-.04*soft,fine+.95*soft))**(1+1.3*soft)  # Light mixes faster than paint, so the soft part is weighted.
    c=np.ones((n,n,1))*tone('8E5636')
    for h,cx,cy,size,ph in (('CC9560',.26,.40,.40,.4),('CC9560',-.20,-.66,.20,2.),('5C3322',-.60,.40,.32,1.),('241512',-.56,-.18,.37,2.6),('241512',.06,-.10,.13,.2)):
        a=np.arctan2(y-cy,x-cx);d=np.hypot(x-cx,y-cy)-size*(1+.13*np.sin(3*a+ph)+.08*np.sin(5*a+2*ph));k=(step(d,.05)*shades)[...,None];c=c*(1-k)+tone(h)*k
    img=bpy.data.images.new(name,n,n,alpha=True);img.pixels.foreach_set(np.dstack([c,alpha]).astype('f').ravel());img.pack();return img
def printed(name,img,under=None):
    """The picture as flat ink, see-through where it is empty, or over a plain colour."""
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();new=t.nodes.new;pic,ink,mix,uv,shift=(new('ShaderNode'+k) for k in ('TexImage','Emission','MixShader','TexCoord','Mapping'))
    pic.image,pic.extension=img,'CLIP';back=new('ShaderNodeEmission' if under else 'ShaderNodeBsdfTransparent')
    if under:back.inputs[0].default_value=rgb(under)
    else:m.surface_render_method='BLENDED'
    for a,b in ((uv.outputs['UV'],shift.inputs['Vector']),(shift.outputs[0],pic.inputs[0]),(pic.outputs[0],ink.inputs[0]),(pic.outputs[1],mix.inputs[0]),(back.outputs[0],mix.inputs[1]),(ink.outputs[0],mix.inputs[2]),(mix.outputs[0],new('ShaderNodeOutputMaterial').inputs[0])):t.links.new(a,b)
    return m,shift.inputs['Location']
def mapped(o,uv):
    layer=o.data.uv_layers.new()
    for l in o.data.loops:layer.data[l.index].uv=uv[l.vertex_index]
    return o
class Cheek:
    """Flat coordinates in metres on the skin round a point: a to screen right, b up."""
    def __init__(self,x,z,up=Z):self.d=on_head(x,z).normalized();self.r=up.cross(self.d).normalized();self.u=self.d.cross(self.r);self.turn=Matrix((self.r,-self.d,self.u)).transposed().to_quaternion()
    def at(self,a,b,lift=0):
        c=(a*a+b*b)**.5;return (self.d*cos(c/HEAD)+(self.r*a+self.u*b)*(sin(c/HEAD)/c if c else 0))*(HEAD+lift)
    def world(self,a=0,b=0,lift=0):bpy.context.view_layer.update();return face.matrix_world@self.at(a,b,lift)
TURN=(-.52,-.20);pip.stand(1,0,lean=.02);pip.look(1,*TURN)  # The cheek faces the mirror, and up on the skin is up on the screen.
left,right=Cheek(.112,-.092,face.matrix_world.to_3x3().inverted()@Z),Cheek(-.108,-.096)
SMALL=.30;n=16;grid=[(2*i/n-1,2*j/n-1) for j in range(n+1) for i in range(n+1)];cells=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]
def patch(name,mat):
    lay=lambda size:[left.at(x*EDGE*U*size,y*EDGE*U*size,.0016) for x,y in grid];o=mapped(geom(name,lay(1),cells,mat,face,smooth=True),[((x+1)/2,(y+1)/2) for x,y in grid])
    o.shape_key_add(name='Basis');k=o.shape_key_add(name='Small')
    for a,b in zip(k.data,lay(SMALL)):a.co=b
    return o
STEPS=[(0,0),(.35,0),(.7,0),(1,0),(1,.35),(1,.7),(1,1)];pictures=[picture(f'Mole {k}',a,c,1024 if k==6 else 512) for k,(a,c) in enumerate(STEPS)]
inks=[printed(f'Mole ink {k}',p)[0] for k,p in enumerate(pictures)];moles=[patch(f'Mole {k}',m) for k,m in enumerate(inks)]
def mole(f,stage=6,size=1.):
    for k,o in enumerate(moles):put(o,f,scale=float(k==stage))
    v=o=moles[stage].data.shape_keys.key_blocks['Small'];v.value=(1-size)/(1-SMALL);v.keyframe_insert(data_path='value',frame=f)
# Lines over the mole, drawn on a flat sheet that just touches the cheek.
sheet=node('Sheet',None,face,left.d*(HEAD+.0050));sheet.rotation_quaternion=left.turn
spin=lambda deg,k=1.:(U*k*float(rim(deg))*cos(deg*pi/180),0,U*k*float(rim(deg))*sin(deg*pi/180))
YELLOW,CYAN=paint('Mark yellow','FFD84D'),paint('Mark cyan','4FE0D2')
dashes=[tube('Dash',[(0,0,z*U),(0,0,(z-.17)*U)],.00125,YELLOW,sheet,ink=.0009) for z in [1.32-.27*k for k in range(10)]]
fold=node('Fold',None,sheet);half=tube('Half edge',[spin(a,1.02) for a in range(90,271,3)],.0011,YELLOW,fold,ink=.0008)
veil=bpy.data.materials.new('Veil');veil.use_nodes=True;veil.surface_render_method='BLENDED';b=veil.node_tree.nodes['Principled BSDF'].inputs;b['Base Color'].default_value=(0,0,0,1);b['Emission Color'].default_value=rgb('FFD84D');b['Emission Strength'].default_value=1;b['Alpha'].default_value=.28;b['Specular IOR Level'].default_value=0
arc=[spin(a,1.02) for a in range(90,271,3)];geom('Half fill',[(0,0,0),*arc],[(0,k,k+1) for k in range(1,len(arc))],veil,fold)
other=tube('Other edge',[spin(a,1.02) for a in range(270,451,3)],.0011,CYAN,sheet,ink=.0008);border=tube('Border',[spin(a,1.03) for a in range(100,461,3)],.0011,CYAN,sheet,ink=.0008)
for o in (half,other,border):o.data.bevel_factor_mapping_end='SPLINE'
def marks(f,line=0.,first=None,second=0.,edge=0.):
    """line, second and edge draw themselves from 0 to 1. first is (drawn, turned): the left half's edge, then folded over to the right."""
    for k,o in enumerate(dashes):put(o,f,scale=float(line*len(dashes)>k))
    put(fold,f,(0,-.0006,0),Q(Z,pi*(first[1] if first else 0)),float(bool(first)))
    for o,v in ((half,first[0] if first else 0),(other,second),(border,edge)):put(o,f,scale=float(v>0));o.data.bevel_factor_end=max(.001,v);o.data.keyframe_insert(data_path='bevel_factor_end',frame=f)

# ---- A magnifying glass. The lens really enlarges whatever part of the cheek is behind it.
glass=node('Glass');LENS,REACH,POWER=.094,.215,2.0
circle=[(LENS*cos(2*pi*k/64),0,LENS*sin(2*pi*k/64)) for k in range(64)];tube('Rim',circle,.0085,GOLD,glass,closed=True,ink=.0040)
tube('Handle',[(0,0,-LENS-.008),(0,0,-REACH+.013)],.0125,paint('Handle','7C5BD0',.35,.25),glass,ink=.0040);tube('Ferrule',[(0,0,-LENS-.006),(0,0,-LENS-.026)],.0145,GOLD,glass,ink=.0030)
lensink,look_at=printed('Lens',pictures[6],'F4FBFF');level=node('Level',None,glass);scale_=1/(2*EDGE*U*POWER);mapped(geom('Lens',circle,[tuple(range(64))],lensink,level),[(x*scale_,z*scale_) for x,_,z in circle])
for a,b,w in ((2.05,2.62,.0042),(2.78,2.92,.0042)):tube('Glint',[(.80*LENS*cos(a+(b-a)*k/8),-.003,.80*LENS*sin(a+(b-a)*k/8)) for k in range(9)],w,WHITE,level)
solid('glass',glass)
def magnify(f,k,over=(0,0),gap=.075,lean=.5,elbow=None):
    """Hold the glass between the camera and the mole. over slides it across the face, in metres."""
    m=left.world();eye=cam.location.copy();v=(m-eye).normalized();c=m-v*gap+V((over[0],0,over[1]));turn=Q((0,1,0),-lean);key(glass,f,c,turn,1);key(level,f,rotation=turn.inverted())
    seen=eye+(c-eye)*((m-eye).dot(v)/(c-eye).dot(v))-m;look_at.default_value=(.5+seen.x/(2*EDGE*U),.5+seen.z/(2*EDGE*U),0);look_at.keyframe_insert('default_value',frame=f)
    pip.hand(k,f,c+turn@V((0,0,-REACH-GLOVE-.002)),elbow=elbow)

# ---- Five letter cards, a leaflet, an appointment card.
HUE=dict(A='F2607F',B='F08A3C',C='2FA596',D='3E8FE0',E='7C5BD0');WORDS=dict(A='ASYMMETRY',B='BORDER',C='COLOR',D='DIAMETER',E='EVOLVING');cards=[]
for c,h in HUE.items():r=node('Card '+c);box('Card',(0,0,.054),(.080,.012,.108),PAPER,r,.004,.0040);text(c,(0,-.0068,.054),.094,paint('Letter '+c,h),r);cards.append(solid('card'+c,r))
def row(f,hop=lambda k:0,y=-.60,on=True,gap=.0885,tilt=lambda k:0):
    for k,o in enumerate(cards):put(o,f,V(((k-2)*gap,y,COUNTER+.0045+hop(k))) if on else AWAY,Q(Z,-.10*(k-2))@Q((0,1,0),tilt(k)))
leaflet=node('Leaflet');box('Leaf',(0,0,0),(.236,.004,.300),PAPER,leaflet,.001,.0040);box('Band',(0,-.0026,.118),(.232,.001,.056),paint('Teal','2FA596'),leaflet);text('SKIN CHECK',(0,-.0036,.118),.030,WHITE,leaflet)
for k,(c,w) in enumerate(WORDS.items()):
    z=.066-.0455*k;text(c,(-.092,-.0030,z),.040,paint('Letter '+c,HUE[c]),leaflet);t=text(w,(-.066,-.0030,z),.0225,LETTER,leaflet);t.data.align_x='LEFT'
solid('leaflet',leaflet)
visit=node('Visit');box('Visit card',(0,0,.066),(.216,.007,.132),PAPER,visit,.003,.0040);box('Visit band',(0,-.0040,.112),(.211,.001,.034),paint('Teal','2FA596'),visit)
for w,z,h,m in (('APPOINTMENT',.112,.0225,WHITE),('DERMATOLOGIST',.074,.0212,LETTER),('MON 9:30',.034,.0310,paint('Coral','FF6F61'))):text(w,(0,-.0050,z),h,m,visit)
solid('visit',visit)

# ---- A pencil with a pink eraser. The origin is the top of the eraser and the pencil hangs down from it.
pencil=node('Pencil');RUB=.0215
lathe('Eraser',[(RUB*.86,0),(RUB,-.004),(RUB,-.034)],paint('Eraser','FF8FA8',.6,.35),pencil,ink=.0028);lathe('Collar',[(RUB*1.04,-.032),(RUB*1.04,-.056)],paint('Tin','C9D3DC',.3,.25),pencil,ink=.0028)
for z in (-.038,-.044,-.050):lathe('Groove',[(RUB*1.06,z),(RUB*1.06,z-.0022)],LETTER,pencil)
lathe('Wood',[(RUB*.98,-.055),(RUB*.98,-.190)],paint('Pencil','FFC93C',.4,.3),pencil,ink=.0028,n=6);solid('pencil',pencil)
def measure(f,a,b,sway=0,away=0,k='R',elbow=(-.45,-.45,1.02)):
    """Stand the eraser in front of the cheek with its top at (a, b), leaning out clear of his chest."""
    top=left.world(a,b,.044+away);turn=cam.rotation_quaternion@Q((1,0,0),-pi/2-.72)@Q((0,1,0),sway);key(pencil,f,top,turn,1);pip.hand(k,f,top+turn@V((0,0,-.190-GLOVE-.002)),elbow=elbow);return [top+turn@V((g*RUB,0,-.004)) for g in (-1,1)]

# ---- Month pages, each with a picture of the mole that month.
MONTHS=(('JAN',0,.50),('FEB',0,.92),('MAR',3,.92),('APR',6,.92));pages=[]
for name_,stage,size in MONTHS:
    r=node('Page '+name_);box('Page',(0,0,.063),(.100,.010,.126),PAPER,r,.003,.0040);box('Header',(0,-.0056,.106),(.096,.002,.031),paint('Calendar red','F2607F'),r);text(name_,(0,-.0072,.106),.026,WHITE,r)
    h=.0285*size*EDGE;mapped(geom('Drawing',[(-h,0,-h),(h,0,-h),(h,0,h),(-h,0,h)],[(0,1,2,3)],inks[stage],r,(.002,-.0066,.045)),[(0,0),(1,0),(1,1),(0,1)])
    for x in (-.028,.028):tube('Ring',[(x,.009*cos(a),.126+.010*sin(a)) for a in [2*pi*k/16 for k in range(16)]],.0027,GOLD,r,closed=True,ink=.0016)
    pages.append(solid('page '+name_,r))

# ---- The other spot, and a sticking plaster for it.
dot=node('Spot',None,face);geom('Spot body',[right.at(0,0,.0016)]+[right.at(.0130*(1+.03*sin(3*a+1))*cos(a),.0112*sin(a),.0016) for a in [2*pi*k/40 for k in range(40)]],[(0,k+1,(k+1)%40+1) for k in range(40)],paint('Spot brown','A8694A'),dot)
plaster=node('Plaster',None,face)
def strip(name,L,H,m,lift,ends=.0,ink=0):
    """A rounded strip bent round the cheek."""
    k,w=28,8;v=[]
    for i in range(k+1):
        a=L*(2*i/k-1);x=max(0,(abs(a)-L+ends)/ends) if ends else 0;h=H*max(.02,1-x*x)**.5;v+=[right.at(a*cos(.32)-h*(2*j/w-1)*sin(.32),a*sin(.32)+h*(2*j/w-1)*cos(.32),lift) for j in range(w+1)]
    o=geom(name,v,[(i*(w+1)+j,i*(w+1)+j+1,(i+1)*(w+1)+j+1,(i+1)*(w+1)+j) for i in range(k) for j in range(w)],m,plaster,smooth=True)
    if ink:o.modifiers.new('Body','SOLIDIFY').thickness=.0012;inked(o,ink)
strip('Strip',.050,.0165,paint('Plaster tan','F0B48C'),.0036,.018,.0026);strip('Pad',.0165,.0150,paint('Plaster pad','FBD3B4'),.0052)
for i in (-1,1):
    for x in (.026,.034):
        for y in (-.006,.006):p=right.at(i*x*cos(.32)-y*sin(.32),i*x*sin(.32)+y*cos(.32),.0052);orb('Hole',p,.0014,paint('Plaster hole','C9835C'),plaster)

show(wall,1,False)
hop=lambda t,h=.03,d=.24:h*max(0,4*span(t,0,d)*(1-span(t,0,d)))
def macro(a=0.,b=0.,high=.30,lens=90,side=0.,up=0.):
    """A camera square to the cheek, aimed at (a, b), that sees high metres from top to bottom."""
    pip.stand(1,0,lean=.02);pip.look(1,*TURN);at=left.world(a*U,b*U);out=(face.matrix_world.to_3x3()@left.d).normalized();out=(out+V((side,0,up))).normalized();return tuple(at+out*high*lens/36),tuple(at),lens
def fists(f,q,x=.300,y=-.47):
    for k,g in(('L',1),('R',-1)):pip.hand(k,f,(g*x,y,COUNTER+GLOVE+.004+.010*max(0,sin(7*q+g))),elbow=(g*.62,-.05,1.30))
def pose(j,t,u,f,q):
    p=pip;pts={};b=sin(2.1*q);stand=lambda lean=.02,**k:p.stand(f,q,lean=lean,**k);crouch=lambda low=.46,lean=.05:p.stand(f,q,lean=lean,low=low);set_clock(dial,f,9*60+q)
    use=dict(glass=0,leaflet=0,pencil=0,visit=0);pages_=[None]*4;cards_=dict(on=False);M={};L={};spot=0;stuck=0;blush=1
    def cheek(**k):
        """A close look at the mole: the head barely sways and the eyes watch the mirror."""
        m=stand(still=.25);p.look(f,TURN[0]+.008*sin(2.3*q),TURN[1]+.007*sin(3.1*q+1),.012*sin(1.7*q));p.face(f,q,**dict(dict(mouth='flat',brow=.35,glance=(.012,-.006)),**k));return m
    rest=lambda:(p.hand('L',f),p.hand('R',f));tilt=lambda deg,k=1.:left.world(U*k*float(rim(deg))*cos(deg*pi/180),U*k*float(rim(deg))*sin(deg*pi/180))
    if j=='hook':
        m=stand(.03);p.look(f,-.34+.03*sin(3*t),-.12,.03*sin(2.4*t));p.face(f,q,mouth='oh' if t<.55 else 'sad',brow=.9,wide=1.12,glance=(.014,-.012));use['glass']=1;p.hand('R',f);magnify(f,'L',(-.007+.007*sin(4*t),-.002+.006*sin(5.3*t)),elbow=(.62,-.10,1.15))
    elif j=='cheek':
        e=ease(t/.25);m=stand();p.look(f,-.42+.03*sin(2.6*t),-.16,.03*b);p.hand('R',f);p.face(f,q,mouth='flat',brow=.7,glance=(.014,-.010));p.hand('L',f,face.matrix_world@left.at(.100+.020*(1-e)+.003*sin(7*t),-.030,GLOVE+.006),elbow=(.62,-.15,1.10))
    elif j=='letters':
        T=.19;m=crouch(.47);p.look(f,-.22+.34*ease(t/1.0),.05,.03*sin(4*t));fists(f,q,.335);p.face(f,q,mouth='flat' if t<.6 else 'smile',brow=.3,glance=(-.010+.020*ease(t/1.0),-.014));cards_=dict(hop=lambda k:hop(t-.02-T*k,.035),tilt=lambda k:.05*sin(5*t+k))
    elif j=='spot':
        e=ease(t/.45);m=stand(.03);p.look(f,-.36+.05*sin(2.6*t),-.10,.04*sin(2*t));p.face(f,q,mouth='flat',brow=.2,wide=1.05,glance=(.014,-.010));use['glass']=1;p.hand('R',f);magnify(f,'L',(.155-.145*e+.006*sin(5*t),.035-.040*e),lean=.75,elbow=(.62,-.10,1.12))
    elif j in('melanoma','serious'):
        if j=='melanoma':
            m=stand(.02);p.look(f,.06*sin(3*t),.20,.03*b);c=V((0,-.36,1.350+.006*sin(3*t)));r=.02*sin(2.6*t);use['leaflet']=1;key(leaflet,f,c,Q((0,1,0),r))
            for k,g in(('L',1),('R',-1)):p.hand(k,f,c+V((g*(.120+GLOVE+.006),0,-.055-g*.12*r)),elbow=(g*.60,-.02,1.08))
            p.face(f,q,mouth='flat',brow=.4,glance=(.012*sin(6*t),-.016))
        else:
            e=ease(t/.3);m=stand(.03);p.look(f,-.22*(1-e)+.02*sin(3*t),-.03+.05*sin(pi*span(t,.75,1.25)),.03*b);p.hand('L',f);p.hand('R',f,p.idle['R'].lerp(V((-.030,-.245,1.335+.006*sin(4*t))),e),elbow=(-.60,-.10,1.12));p.face(f,q,mouth='flat',brow=.75,glance=(0,-.004))
    elif j in('a','line','half','match'):
        m=cheek(brow=.45);rest();L=dict(line=0 if j=='a' else span(t,0,.62) if j=='line' else 1)
        if j=='half':L['first']=(max(.02,span(t,.02,.60)),0)
        if j=='match':e=ease((t-.05)/.50);L.update(first=(1,e),second=span(t,.50,.95))
    elif j in('b','edge','blurry'):
        m=cheek(brow=.45);rest()
        if j=='b':L=dict(edge=max(.01,span(t,.05,1.15)))
        if j=='edge':
            for n_,deg in (('n1',124),('n2',186),('n3',254)):pts[n_]=tilt(deg)
        if j=='blurry':pts['soft']=left.world(.74*U,-.46*U)
    elif j in('c','shade'):
        m=cheek(brow=.3);rest()
        if j=='shade':pts=dict(tan=left.world(.30*U,.42*U),brown=left.world(.22*U,-.38*U),black=left.world(-.58*U,-.16*U))
    elif j=='d':
        m=cheek(brow=.3);rest();pts=dict(l=tilt(205),r=tilt(10),top=left.world(0,1.10*U))
    elif j in('eraser','smaller'):
        m=cheek(brow=.3);p.hand('L',f);use['pencil']=1;size=1 if j=='eraser' else 1-.58*ease((t-.62)/.55);M['size']=size
        if j=='eraser':e=ease(t/.40);ends=measure(f,-.17*U,-1.20*U-.02*(1-e),.010*sin(3*t),.13*(1-e));pts=dict(l=tilt(205),r=tilt(10),top=left.world(0,1.10*U))
        else:ends=measure(f,-.17*U*(1-.6*(1-size)),-1.20*U,.012*sin(3*t+1));pts=dict(l=tilt(205,size),r=tilt(10,size),top=left.world(0,1.10*U*size))
        pts.update(e0=ends[0],e1=ends[1])
    elif j=='evolve':
        T=.27;m=crouch(.47);p.look(f,-.20+.42*ease(t/1.2),.05,.03*sin(4*t));fists(f,q,.345);p.face(f,q,mouth='flat',brow=.45,glance=(-.012+.024*ease(t/1.2),-.014));pages_=[(V(((k-1.5)*.1125,-.60,COUNTER+.0045+hop(t-.02-T*k,.032))),Q((0,1,0),.035*sin(4*t+1.3*k))) for k in range(4)]
    elif j=='change':
        turns=[said(k,q) for k in (82,83,85)];k=sum(v>=0 for v in turns);jolt=sum(exp(-9*v) for v in turns if v>=0);m=cheek(brow=.5+.1*k,mouth='flat' if k<3 else 'sad')
        grow=ease(turns[0]/.22);stage=0 if turns[1]<0 else min(3,1+int(turns[1]/.05)) if turns[2]<0 else min(6,4+int(turns[2]/.05));M=dict(stage=stage,size=.42+.50*grow+.02*sin(5*t))
        view=cam.rotation_quaternion;at=HELD+view@V((.002*sin(3*t),.002*sin(4.1*t),0));turn=view@Q((1,0,0),-pi/2)@Q((0,1,0),.025*sin(4*t)+.10*jolt*sin(30*t));pages_[k]=(at,turn,.80);p.hand('L',f,at+view@V((.045,-GLOVE-.006,.056)),elbow=(.55,-.20,1.12));p.hand('R',f);pts=dict(tag=left.world(-.10*U,-1.50*U))
    elif j=='notice':
        m=crouch(.44,.06);near=ease((t-.12)/.30);p.look(f,-.36+.42*ease((t-.45)/.4),.02+.05*ease((t-.45)/.4),.05*sin(3*t));p.hand('R',f,(-.335,-.47,COUNTER+GLOVE+.004+.008*max(0,sin(7*q))),elbow=(-.62,-.05,1.30));p.hand('L',f,face.matrix_world@left.at(.098,-.034,GLOVE+.006+.05*(1-near)+.004*sin(6*t)),elbow=(.62,-.15,1.02));p.face(f,q,mouth='flat',brow=.6,glance=(.004,-.014))
        cards_=dict(hop=lambda k:hop(t-.30-.17*k,.028),tilt=lambda k:.04*sin(5*t+k))
    elif j=='itch':
        w=15*t;m=stand();p.look(f,.36+.02*sin(w),-.10,-.04+.02*sin(w));p.hand('L',f);p.face(f,q,mouth='sad',brow=.8,glance=(-.014,-.010));spot=1;blush=0;p.hand('R',f,face.matrix_world@right.at(-.082+.008*sin(w),-.030+.009*sin(w),GLOVE+.005),elbow=(-.60,-.20,1.10));pts['itch']=right.world(0,.004)
    elif j=='bleed':
        e=ease((t-.20)/.35);m=stand();p.look(f,.38+.02*b,-.10,-.03*sin(3*t));p.hand('L',f);p.face(f,q,mouth='flat',brow=.6,glance=(-.014,-.010));spot=1;stuck=1;blush=0;p.hand('R',f,face.matrix_world@right.at(-.034-.080*e,-.016-.014*e,GLOVE+.012+.020*e),elbow=(-.62,-.22,1.08))
    elif j=='doctor':
        e=ease(t/.38);m=crouch(.45,.05);p.look(f,.02,.08*(1-ease((t-.9)*3))-.02,.04*sin(3*t));at=V((.13*(1-e),-.60,COUNTER+.0045));use['visit']=1;key(visit,f,at,Q(Z,.05*sin(2.6*t))@Q((0,1,0),0));p.hand('R',f,(-.325,-.47,COUNTER+GLOVE+.004+.008*max(0,sin(7*q))),elbow=(-.62,-.05,1.30))
        p.hand('L',f,at+V((.108+GLOVE+.012+.04*ease((t-.45)/.3),.030+.05*ease((t-.45)/.3),.066)),elbow=(.66,-.10,1.28));p.face(f,q,mouth='flat' if t<.7 else 'smile',brow=.3,glance=(.010*(1-e),-.014*(1-ease((t-.9)*3))))
    else:
        up=ease(t/.22);w=sin(11*t)*up;m=stand();p.look(f,.03,-.02,.07*sin(5.5*t));p.hand('R',f,p.idle['R'].lerp(V((-.285+.035*w,-.20,1.60+.008*abs(w))),up));h=p.hand('L',f,(.235,-.27,1.25+.006*b));lean=-.08+.04*w
        turn=Q((0,1,0),-lean);c=h+turn@V((0,0,REACH+GLOVE+.002));key(glass,f,c,turn,1);key(level,f,rotation=turn.inverted());look_at.default_value=(3,3,0);look_at.keyframe_insert('default_value',frame=f);use['glass']=1;p.face(f,q,eyes='open' if t<.55 else 'happy',mouth='smile' if t<.35 else 'grin',blush=1.12,wide=1.05)
    for g,on in ((1,0),(-1,blush)):  # No blush under the mole.
        for o in p.parts[g]['cheek']:key(o,f,scale=float(on))
    for n_,o in dict(glass=glass,leaflet=leaflet,pencil=pencil,visit=visit).items():
        if not use[n_]:key(o,f,AWAY,Q())
    for o,at in zip(pages,pages_):put(o,f,*(at or (AWAY,Q())))
    row(f,**cards_);mole(f,**M);marks(f,**L);put(dot,f,scale=float(spot));put(plaster,f,scale=float(stuck));return m,pts
YEL,ICE,PEACH='#ffe183','#8fe9e0','#ffb59e'
desk=((0,-1.72,1.37),(0,0,1.030),50);mid=((.02,-2.35,1.62),(.02,0,1.45),50);wide=macro(high=.30);close=macro(high=.255)
months=macro(1.35,0,.40);HELD=V(months[1]);turn_=(V(months[1])-V(months[0])).to_track_quat('-Z','Y');HELD+=turn_@V((.040,-.062,.055))
shots=[(0,'hook','MOLE CHECK',YEL,(.06,-1.35,1.665),(.060,0,1.625),66),(4,'cheek','ON YOUR CHEEK',YEL,(.10,-1.30,1.60),(.030,0,1.625),64),(7,'letters','FIVE LETTERS',ICE,(0,-1.62,1.36),(0,0,1.015),38.5),(13,'spot','WARNING SIGNS',PEACH,(.05,-1.70,1.68),(.055,0,1.610),58),
 (18,'melanoma','WARNING SIGNS',PEACH,(0,-1.66,1.53),(0,0,1.392),50),(19,'serious','TAKE IT SERIOUSLY',YEL,(.03,-1.75,1.66),(.02,0,1.600),54),
 (23,'a','ASYMMETRY',YEL,*wide),(28,'line','ASYMMETRY',YEL,*close),(29,'half','ONE HALF',YEL,*wide),(34,'match','HALVES DIFFER',YEL,*close),
 (38,'b','BORDER',ICE,*wide),(42,'edge','UNEVEN EDGE',ICE,*macro(-.30,-.05,.200)),(46,'blurry','BLURRY EDGE',ICE,*macro(.35,-.15,.170)),
 (48,'c','COLOR',PEACH,*close),(52,'shade','SEVERAL SHADES',PEACH,*macro(high=.27)),
 (59,'d','DIAMETER',ICE,*wide),(63,'eraser','DIAMETER',ICE,*macro(-.05,-.75,.30)),(69,'smaller','CAN BE SMALLER',YEL,*macro(.0,-.80,.265)),
 (75,'evolve','EVOLVING',PEACH,(0,-1.66,1.36),(0,0,1.030),39.5),(79,'change','EVOLVING',PEACH,*months),
 (86,'notice','ANY OF THESE',YEL,(0,-1.75,1.40),(0,0,1.075),43),(92,'itch','ITCHES',PEACH,(-.12,-1.35,1.64),(-.050,0,1.625),64),(97,'bleed','OR BLEEDS',PEACH,(-.08,-1.55,1.66),(-.045,0,1.620),62),
 (99,'doctor','DERMATOLOGIST',ICE,*desk),(103,'follow','FOLLOW FOR MORE',PEACH,*mid)]
shoot(shots,('shade',lambda e,a,u:(e.lerp(a,.16*ease(u)),a)),pose)
