import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
INK,WHITE,LETTER=paint('Face ink','0B0714'),paint('Face white','FFFFFF'),paint('Aubergine ink','2A1838');PAPER=paint('Label','FFF6E8');GOLD=paint('Gold','F3C27A',.3,.16);WATER=paint('Tap water','7FD0F5',.1,.45)
TEAL,PASTE=paint('Scrub teal','2FA79B',.35,.25),paint('Scrub paste','8FE0CF',.6,.40);CREAM=paint('Moisturizer','FFF0CF',.32,.42)
frame3=lambda x,y,z:Matrix((x,y,z)).transposed().to_quaternion()
ball=lambda a,e,d=0:V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*(HEAD+d)  # Angles on the head: a is round to his left, e is up.
world=lambda p:pip.mount.matrix_world@V(p)
turned=lambda v:pip.mount.matrix_world.to_3x3()@V(v)
hop=lambda t,h=.03,d=.22:h*max(0,4*span(t,0,d)*(1-span(t,0,d)))
said=lambda k,q:q-starts[k]  # Seconds since a word began.

# ---- Marks on the skin: sore cheeks, a sunburn, a bandage and the scrub itself.
def patch(ring,mat,lift,root,steps=7):
    """A flat shape on the head, from a ring of (a, e)."""
    n=len(ring);ca,ce=(sum(p[i] for p in ring)/n for i in(0,1));v=[ball(ca,ce,lift)]+[ball(ca+(a-ca)*j/steps,ce+(e-ce)*j/steps,lift) for j in range(1,steps+1) for a,e in ring]
    return geom('Skin patch',v,[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,steps) for i in range(n)],mat,root,smooth=True)
def blotch(a,e,wa,he,mat,lift,root,seed=0,rough=.05):
    r=random.Random(seed);ph=[r.uniform(0,6) for _ in range(3)];w=lambda t:1+rough*(sin(3*t+ph[0])+.7*sin(5*t+ph[1])+.5*sin(8*t+ph[2]))
    return patch([(a+wa*w(t)*cos(t),e+he*w(t)*sin(t)) for t in [2*pi*k/48 for k in range(48)]],mat,lift,root)
S1,S2,S3,S4=paint('Sore edge','FFB9B0'),paint('Sore','FF7C78'),paint('Sore middle','F5484C'),paint('Sore spot','D92C3C')
sore={}
for g in(-1,1):
    o=sore[g]=node('Sore cheek',None,pip.mount);A,E=g*.76,-.40
    for w,h,m,l in((.47,.37,S1,.0010),(.40,.31,S2,.0015),(.30,.23,S3,.0020)):blotch(A,E,w,h,m,l,o,3)
    r=random.Random(4)
    for k in range(15):t,d=2.4*k,.92*((k+.5)/15)**.5;blotch(A+.38*d*cos(t),E+.29*d*sin(t),r.uniform(.016,.030),r.uniform(.014,.024),S4,.0024,o,k)
burn=node('Sunburn',None,pip.mount);blotch(0,-.30,1.36,.74,S1,.0007,burn,2,.02);blotch(0,-.27,1.24,.64,S2,.0012,burn,2,.02)
for a,e,w,h,s in((0,-.20,.13,.11,1),(-.70,-.33,.25,.17,5),(.70,-.33,.25,.17,6),(0,.17,.33,.075,7)):blotch(a,e,w,h,paint("Burn","FA6266"),.0017,burn,s,.04)
band_=node('Bandage',None,pip.mount)
def strip(wa,he,grow,tilt=.42,at=(-.74,-.47)):
    out=[]
    for k in range(48):t=2*pi*k/48;p=lambda c:(1 if c>0 else -1)*abs(c)**.42;x,y=(wa+grow)*p(cos(t+.01)),(he+grow)*p(sin(t+.01));out.append((at[0]+x*cos(tilt)-y*sin(tilt),at[1]+x*sin(tilt)+y*cos(tilt)))
    return out
patch(strip(.30,.105,.022),INK,.0012,band_);patch(strip(.30,.105,0),paint('Bandage tan','EDB183'),.0020,band_);patch(strip(.095,.098,0),paint('Bandage pad','FFE3C6'),.0027,band_)
for x in(-.235,-.165,.165,.235):
    for y in(-.045,.045):patch([(-.74+(x+.012*cos(t))*cos(.42)-(y+.012*sin(t))*sin(.42),-.47+(x+.012*cos(t))*sin(.42)+(y+.012*sin(t))*cos(.42)) for t in [2*pi*k/12 for k in range(12)]],paint('Bandage dot','B9784F'),.0028,band_,1)
swirl={}
for g in(-1,1):  # A coil of scrub, worked in with small circles.
    c=ball(g*.72,-.40);o=swirl[g]=node('Scrub swirl',None,pip.mount,c)
    path=[ball(g*(.72+.0135*t*cos(t)),-.40+.0125*t*sin(t),.0016)-c for t in [1.0+.2*k for k in range(77)]];tube('Scrub coil',path,.0058,PASTE,o,ink=.0016)
    for k in range(4,77,6):orb('Scrub grain',path[k]*1.0+ball(g*.72,-.40).normalized()*.0050,.0021,TEAL,o)
cream={}
for g in(-1,1):  # Moisturizer, smeared outward over each cheek.
    c=ball(g*.72,-.38);o=cream[g]=node('Cream smear',None,pip.mount,c)
    for grow,m,l in((.022,INK,.0010),(0,CREAM,.0018)):q_=blotch(g*.74,-.38,.36+grow,.22+grow,m,l,o,9,.07);q_.location=-c
    for k,(e,w) in enumerate(((-.29,.20),(-.38,.26),(-.47,.18))):tube('Cream line',[ball(g*(.74+w*x/6),e+.018*(1-(x/6)**2),.0022)-c for x in range(-6,7)],.0017,paint('Cream shade','E3C49A'),o)
solid('head',*sore.values(),burn,band_)

# ---- A face brush. The bristle tips sit at the origin and point down -Z; the handle runs along +X.
brush=node('Face brush');LONG,BRISTLE=.150,.024
bristles=node('Bristles',None,brush);body=node('Brush body',None,brush);v,g_=[],[]
for k in range(62):
    d=((k+.5)/62)**.5;x,y=.033*d*cos(2.4*k),.025*d*sin(2.4*k);i=len(v);w=.0021
    for z,s in((0,1.16),(.026,.92)):v+=[(x*s+w*cos(t),y*s+w*sin(t),z) for t in(.4,1.97,3.54,5.11)]
    g_+=[(i,i+1,i+2,i+3)]+[(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j) for j in range(4)]
geom('Bristle tufts',v,g_,paint('Bristle','FFF1D6',.6,.35),bristles,ink=.0011)
pad=lathe('Brush head',[(.030,.024),(.037,.027),(.038,.036),(.032,.042),(.012,.045)],TEAL,body,ink=.0032);pad.scale.y=.80
tube('Brush neck',[(.030,0,.035),(.060,0,.040),(.085,0,.043)],.0085,TEAL,body,ink=.003);tube('Brush grip',[(.080,0,.043),(LONG,0,.046)],.0115,paint('Brush grip','FFD77A',.4,.25),body,ink=.0032)
solid('brush',body)
def brush_at(f,at=AWAY,rot=None,press=0.,scale=1.):
    """press 0 is resting on the tips, 1 is squashed flat."""
    key(brush,f,at,rot or Q(),scale);s=1-.55*press;key(bristles,f,scale=(1+.34*press,1+.34*press,s));key(body,f,V((0,0,-BRISTLE*(1-s))))
def scrub(f,a,e,way,press,elbow):
    """Bristles on the cheek at (a, e), the end of the handle on his right glove."""
    n=turned(ball(a,e)).normalized();d=V(way);d=(d-n*d.dot(n)).normalized();rot=frame3(d,n.cross(d),n);at=world(ball(a,e));brush_at(f,at,rot,press)
    goal=at+rot@V((LONG+GLOVE+.004,0,.046-BRISTLE*.55*press));got=pip.hand('R',f,goal,elbow=elbow);assert (got-goal).length<.004,(f,'brush out of reach',(got-goal).length)

# ---- A digital timer, minutes and seconds.
timer=node('Timer');box('Timer body',(0,0,.066),(.176,.034,.132),paint('Timer coral','FF8A6B',.4,.22),timer,.012,.0042);box('Timer rim',(0,-.0165,.078),(.156,.004,.078),LETTER,timer,.003);box('Timer screen',(0,-.0190,.078),(.146,.002,.068),paint('Timer screen','D8F7DF'),timer)
for x in(-.045,0,.045):orb('Timer button',(x,-.018,.022),(.013,.006,.008),PAPER if x else TEAL,timer,ink=.002)
digit=lambda s,x:text(s,(x,-.0206,.078),.070,LETTER,timer,0)
digit(':',-.0245);cols=[{n:digit(str(n),x) for n in ns} for x,ns in((-.050,range(6)),(.006,range(6)),(.050,range(10)))];solid('timer',timer)
def timer_at(f,at=AWAY,rot=None,seconds=0,scale=1.):
    key(timer,f,at,rot or Q(),scale);n=int(seconds)
    for c,on in zip(cols,(n//60,n%60//10,n%10)):
        for d,o in c.items():key(o,f,scale=float(d==on))

# ---- Two jars, a mixer tap with a temperature lever, a month of scrubbing and the sun.
def wrapped(words_,z,size,r,root,color):
    t=text(words_,(0,0,0),size,color,depth=0);bpy.context.view_layer.update();flat=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(t)
    for v in flat.vertices:a=v.co.x/r;v.co=(r*sin(a),-r*cos(a),z+v.co.y)
    node(words_,flat,root)
def pot(name,glass,fill,label,size):
    o=node(name);lathe('Pot',[(.058,0),(.066,.006),(.066,.066),(.061,.074)],glass,o,ink=.0038);lathe('Pot label',[(.0666,.016),(.0666,.056)],PAPER,o);wrapped(label,.036,size,.0672,o,LETTER)
    lathe('Pot fill',[(.056,.070),(.054,.076),(.036,.079),(.030,.085),(.012,.087),(.002,.092)],fill,o,ink=.0026);return solid(name,o)
scrub_jar=pot('scrubjar',TEAL,PASTE,'SCRUB',.0300);cream_jar=pot('creamjar',paint('Cream jar','FFA27E',.22,.16),CREAM,'MOISTURIZER',.0186)
r=random.Random(3)
for k in range(12):orb('Grain',(.040*cos(2.4*k)*((k+1)/12)**.5,.040*sin(2.4*k)*((k+1)/12)**.5,.0800),.0028,TEAL,scrub_jar)
SINK=V((.085,-.50,COUNTER));PIPE=.160;tap=node('Tap');SPOUT=V((0,.02,.265))
solid('tap',tube('Tap pipe',[(PIPE,.02,0),(PIPE,.02,.25)]+[(PIPE/2+PIPE/2*cos(pi*k/16),.02,.275+.065*sin(pi*k/16)) for k in range(17)]+[(0,.02,.265)],.018,GOLD,tap,ink=.0035),lathe('Tap foot',[(.038,0),(.038,.016),(.025,.024)],GOLD,tap,(PIPE,.02,0),ink=.0035),lathe('Tap lip',[(.025,0),(.025,.020)],GOLD,tap,SPOUT-Z*.008,ink=.003))
solid('bowl',lathe('Bowl',[(.062,.001),(.092,.026),(.116,.078),(.108,.078),(.084,.032),(.050,.012)],paint('Porcelain','FFF1E6',.25,.2),tap,ink=.004))
def stream():
    n=24;rows=((1,0),(.86,.33),(1.08,.66),(1,1));return geom('Stream',[(a*cos(2*pi*k/n),sin(2*pi*k/n),z) for a,z in rows for k in range(n)],[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(3) for k in range(n)]+[tuple(range(n))[::-1],tuple(range(3*n,4*n))],WATER,smooth=True)
streams=[stream(),stream()]
dial_=node('Temperature');box('Plate',(0,0,.092),(.256,.022,.184),PAPER,dial_,.010,.0045);HUB=V((0,-.013,.052))
def sector(a0,a1,r0,r1,m,y):
    n=20;p=[(a0+(a1-a0)*k/n) for k in range(n+1)];v=[(r*sin(a),y,r*cos(a)) for r in(r0,r1) for a in p];o=geom('Sector',v,[(k,k+1,n+2+k,n+1+k) for k in range(n)],m,dial_,HUB);return o
sector(-1.36,1.36,.049,.101,INK,.0004)
for a0,a1,m in((-1.33,-.47,paint('Cold blue','4FA9E8')),(-.43,.43,paint('Lukewarm','FFD25E')),(.47,1.33,paint('Hot red','F2404F'))):sector(a0,a1,.052,.098,m,-.0004)
for w,x,z,s in(('COLD',-.080,.036,.0235),('HOT',.080,.036,.0235),('LUKEWARM',0,.1665,.0215)):text(w,(x,-.0125,z),s,LETTER,dial_,0)
lever=node('Lever',None,dial_,HUB+V((0,-.006,0)));box('Lever arm',(0,0,.042),(.015,.010,.090),GOLD,lever,.003,.0030);orb('Lever hub',(0,0,0),(.018,.010,.018),GOLD,lever,ink=.003);orb('Lever knob',(0,-.002,.088),(.015,.010,.015),GOLD,lever,ink=.003);solid('dial',dial_)
cal=node('Calendar');W,H=.320,.268;box('Page',(0,0,H/2),(W,.016,H),PAPER,cal,.005,.0045);box('Header',(0,-.0088,H-.029),(W-.010,.002,.050),paint('Calendar red','F2607F'),cal);text('SCRUB DAYS',(0,-.0102,H-.029),.034,WHITE,cal,0)
for x in(-.10,.10):tube('Ring',[(x,.012*cos(a),H+.014*sin(a)) for a in [2*pi*k/20 for k in range(20)]],.004,GOLD,cal,closed=True,ink=.002)
marks=[]
for k in range(28):
    x,z=(k%7-3)*.0430,H-.082-.0480*(k//7);box('Day',(x,-.0084,z),(.0385,.0012,.0430),paint('Day square','EADCD2'),cal);text(str(k+1),(x,-.0094,z),.0180,LETTER,cal,0)
    m=node('Mark',None,cal,(x,-.0108,z));box('Mark square',(0,0,0),(.0385,.0016,.0430),paint('Mark red','F2404F'),m,.0006);tube('Mark tick',[(-.0095,-.0016,.001),(-.0025,-.0016,-.0075),(.0105,-.0016,.0095)],.0024,WHITE,m);marks.append((m,m.location.copy()))
solid('calendar',cal)
FEW=(2,9,13,19,25);MANY=[k for k in range(28) if k not in(5,11,22)];LOSE=[k for k in MANY if k not in FEW];random.Random(6).shuffle(LOSE)
sun=node('Sun');orb('Sun disc',(0,0,0),(.120,.03,.120),paint('Sun yellow','FFD54A'),sun,ink=.007)
for k in range(12):
    a=2*pi*k/12;p=[V((s*sin(a)+w*cos(a),0,s*cos(a)-w*sin(a))) for s,w in((.142,-.024),(.142,.024),(.200,0))];geom('Sun ray',[q+V((0,y,0)) for y in(-.008,.008) for q in p],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],paint('Sun ray','FFB03A'),sun,ink=.006)
steamy=Bits(lambda k:orb('Steam',(0,0,0),.020,WHITE,None,.0035,.10,k),18)

# ---- Inside the skin: plump cells below, a layer of thin pale dead ones on top, and the same brush six times bigger.
under,layer=skin();layer.location.x=-40;BIG=6.;TOP=.500;tones=('FFC3A6','FFB595','FFCDB4','F9AC92')
for row,k in((0,0),(1,-1),(1,0),(2,-1),(2,1)):  # skin() leaves a way out. Close it.
    c=orb('Cell',(k*.30+(.15 if row%2 else 0),0,.10+row*.165),(.131,.17,.068),paint(f'Cell {(row+k)%4}','FFC3A6'),under,ink=.007,wobble=.05,seed=row*20+k+50);solid('cells',c)
    for v in c.data.vertices:v.co.x=.131*(abs(v.co.x)/.131)**.55*(1 if v.co.x>0 else -1);v.co.z=.068*min(1,abs(v.co.z)/.068)**.7*(1 if v.co.z>0 else -1)
living=[paint(f'Cell {k}','FFC3A6').node_tree.nodes['Principled BSDF'].inputs for k in range(4)];deep=paint('Under skin','C9506A').node_tree.nodes['Principled BSDF'].inputs;tone=lambda h:V(rgb(h)[:3])
def flush(f,red):
    for k,m in enumerate([*living,deep]):
        c=tone([*tones,'C9506A'][k]).lerp(tone(('F0404A','E8323F','F5525A','E53A46','A01832')[k]),red)
        for n in('Base Color','Emission Color'):m[n].default_value=(*c,1);m[n].keyframe_insert(data_path='default_value',frame=f)
dead=[]
for k in range(13):
    o=orb('Dead cell',(0,0,0),(.092+.008*(k%3),.115,.0175),paint('Dead cell','EFE6DC',.8,.42) if k%2 else paint('Dead cell 2','DDD0C6',.8,.38),None,.0055,.10,k)
    for v in o.data.vertices:v.co.z+=1.9*v.co.x**2+.8*v.co.y**2
    dead.append((o,SKIN+V((-.90+.150*k,-.02-.03*(k%2),TOP+.0230+.0360*(k%2))),k));solid('dead',o)
def deep_skin(f,q,x,press,red,lift=0.):
    """x is the middle of the brush. Dead cells come away just ahead of its bristles."""
    flush(f,red);brush_at(f,SKIN+V((x,0,TOP+.006+lift)),Q((0,1,0),.10)@Q(Z,pi),press,BIG)  # The handle trails to the left.
def shed(f,q,edge,speed,gone=False):
    for o,at,k in dead:
        x=at.x-SKIN.x;t=(edge-x)/speed;r=random.Random(k)
        if gone or t>1.05:key(o,f,AWAY,Q(),0);continue
        if t<0:e=ease((t+.55)/.55);key(o,f,at+Z*(.006+.030*e*(.5+.5*sin(16*q+k))*e),Q((0,1,0),-.20*e*(.5+.5*sin(16*q+k))),1);continue
        key(o,f,at+Z*(.02+.05*t)+V((r.uniform(.75,1.0),-r.uniform(1.3,1.6),r.uniform(.35,.75)))*(1-exp(-3*t))/3,Q((r.uniform(-.4,.4),1,.2),-(4+k%3)*t),(1-.35*t)*min(1,(1.05-t)*4))

def steam(f,q,at,rate=1.1,spread=.09):
    for k in range(9):a=(q*rate+k/9)%1;steamy.put(f,at+V((spread*sin(2.4*k)+.018*sin(7*a+k),.03*cos(3*k),.30*a)),Q(),(.6+1.3*a)*min(1,(1-a)*3.5,a*8))
def splash(f,t,at,rate=44,seed=2,life=.42,fast=1.,wide=.10):
    r=random.Random(seed)
    for k in range(int((t+life)*rate)+1):
        a=r.uniform(0,2*pi);v=V((cos(a)*r.uniform(.3,.9),-r.uniform(.25,.7),r.uniform(.2,1.2)))*fast;o=at+V((cos(a)*wide,-.02,r.uniform(-.05,.05)));age=t-(k/rate-life)
        if 0<=age<life and falling(o,v,age).z>COUNTER+.10:drips.put(f,falling(o,v,age),scale=1.5*min(1,(life-age)*7))
class Now:
    """What this frame uses. Everything left out is parked."""
    def __init__(self,f):self.f=f;self.k={}
    def set(self,**k):self.k.update(k)
    def done(self):
        f,g=self.f,self.k.get;park=AWAY,Q(),1.
        for n,o in dict(scrub=scrub_jar,cream=cream_jar,cal=cal,sun=sun,dial=dial_).items():key(o,f,*g(n,park))
        timer_at(f,*g('timer',()));key(lever,f,rotation=Q((0,1,0),g('lever',0.)));key(tap,f,SINK if g('tap') else AWAY)
        for o,(at,w,d,h) in zip(streams,g('water',((AWAY,1.,1.,1.),)*2)):key(o,f,V(at),scale=(w,d,h))
        for s in(-1,1):key(cream[s],f,scale=float(g('smear',(0,0))[(s+1)//2]));key(sore[s],f,scale=float(g('sore',(0,0))[(s+1)//2]));key(swirl[s],f,scale=float(g('swirl',(0,0))[(s+1)//2]))
        key(burn,f,scale=float(g('burn',0)));key(band_,f,scale=float(g('bandage',0)));days=g('days',{})
        for k,(m,at) in enumerate(marks):s,drop=days.get(k,(0.,0.));key(m,f,at+V((0,-.035*drop,-.05*drop*drop)),Q((0,1,0),1.2*drop),float(s))
        steamy.done(f)
def blush(f,left=1.,right=1.):
    for side,v in((1,left),(-1,right)):
        for o in pip.parts[side]['cheek']:key(o,f,scale=float(v))
RUB=lambda q:2*pi*1.75*q
def pose(j,t,u,f,q):
    p=pip;pts={};b=sin(2.1*q);n=Now(f);set_clock(dial,f,8*60+10+q/2);show(wall,f,False);rest=lambda:(p.hand('L',f),p.hand('R',f));brushed=False;stand=lambda lean=.02,**k:p.stand(f,q,lean=lean,**k);throb=1+.003*sin(11*q)
    inside=j in('lift','toomuch','irritates')
    if not inside:
        flush(f,0)
        for o,_,k in dead:key(o,f,AWAY,Q(),0)
    if inside:
        m=stand();p.look(f);rest();p.face(f,q);brushed=True
        if j=='lift':
            x=-.62+.42*max(0,t-.12)+.012*sin(9*q);deep_skin(f,q,x,.10,0);shed(f,q,x+.30,.42)
        elif j=='toomuch':deep_skin(f,q,.02+.20*sin(20*t-.6),.80+.10*sin(40*t),.15+.60*ease(t/.75));shed(f,q,9,1,True)
        else:
            up=ease((t-.42)/.35);deep_skin(f,q,-.02+.17*sin(20*t)*(1-ease((t-.25)/.3)),.85*(1-ease((t-.35)/.2)),.78+.18*ease(t/.6)+.04*sin(9*t),lift=.13*up+.008*sin(5*t)*up);shed(f,q,9,1,True)
    elif j in('hook','five'):
        s=sin(25*q+.4);m=stand(.02);p.look(f,.30+.022*s,-.05,.07+.018*s);first=j=='hook'
        scrub(f,-.70+.10*s,-.42+.045*sin(12.5*q),(-.74,-.42,-.50),.86+.10*sin(50*q),(-.60,-.22,1.12))
        brushed=True;n.set(sore=(throb,0));p.face(f,q,eyes='open',mouth='wobble' if first else 'sad',brow=1,glance=(-.012,-.010) if first else (.014,-.004),wide=1.02);blush(f,1,0)
        if first:p.hand('L',f)
        else:h=p.hand('L',f,(.232,-.27,1.470+.006*sin(7*t)),elbow=(.62,-.10,1.12));n.set(timer=(h+Z*(GLOVE+.005),Q((0,1,0),.03*sin(9*t)),min(300,262+int(38*t/.72)),1+.05*hop(t-.72,1,.18)))
    elif j=='sore':
        e=ease(t/.28);m=stand(.03);p.look(f,.30-.08*sin(2.4*t),-.06,.06+.05*sin(3.1*t));p.hand('L',f);near=ease((t-.45)/.35)
        p.hand('R',f,V((-.300,-.24,1.36)).lerp(p.touch(-.135,-.090,.040+.010*sin(8*t)),near*.94),elbow=(-.62,-.12,1.10));n.set(sore=(1+.007*sin(12*t),0));p.face(f,q,mouth='sad',brow=1,glance=(-.012*e,-.012*e),wide=1.03,blush=1);blush(f,1,0)
    elif j in('light','circles','thirty'):
        w=RUB(q);m=stand(.02);p.look(f,-.04+.02*sin(w*.5),-.08,.03*sin(3*q));stopped=max(0,said(34,q));away=ease((stopped-.05)/.35);gap=.004
        on=p.touch(-.102+.025*cos(w),-.082+.025*sin(w),gap+(.05*(1-ease((t+.05)/.25)) if j=='light' else 0));p.hand('R',f,on.lerp(V((-.285,-.26,1.440+.008*sin(6*t))),away),elbow=(-.62,-.12,1.10))
        h=p.hand('L',f,(.236 if j!='circles' else .222,-.27,1.462+.005*sin(5*q)),elbow=(.62,-.10,1.10));count=min(30,30*(q-starts[26])/(starts[34]-starts[26]));pop=hop(stopped,.10,.22) if stopped else 0
        n.set(timer=(h+Z*(GLOVE+.005),Q((0,1,0),.02*sin(6*q)+(.05*sin(40*stopped)*exp(-6*stopped) if stopped else 0)),count,1+pop),swirl=(1,1));p.face(f,q,eyes='happy' if stopped>.45 else 'open',mouth='smile',brow=.2,glance=(.013,-.008) if j=='thirty' else (-.008,-.008),blush=0)
    elif j=='rinse':
        w=2*pi*t/.42;up=.5+.5*cos(w);m=stand(.08);p.look(f,.04*sin(5*t),.02-.08*up,.05*sin(4*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,p.touch(g*.118,-.105,.010+.045*(1-up)))
        s=1-ease((t-.05)/.40);n.set(swirl=(s,s));p.face(f,q,eyes='shut' if t<.45 else 'happy',mouth='smile',beads=1,blush=1);splash(f,t,world((0,-HEAD-.05,-.10)))
    elif j in('lukewarm','nothot'):
        hot=j=='nothot';m=stand(.08,low=.315,at=(-.05,0));at=SINK+SPOUT;pulse=1+.10*sin(40*t);back=ease((t-.12)/.30) if hot else 0
        p.look(f,-.02,.16,.05*sin(4*t));palm=V((SINK.x-.004+.012*sin(9*t),at.y-.004,COUNTER+.158+.004*sin(7*t)));goal=palm.lerp(V((-.085,-.36,1.175)),back);p.hand('R',f,goal+V((.05,0,0)),elbow=(-.52,-.12,1.12));p.hand('L',f)
        lv=(-.90*(1-ease((t-.04)/.36))+.03*sin(8*t)) if not hot else .90*ease((t+.04)/.22)+.03*sin(8*t);low=palm.z+GLOVE-.006 if back<.25 else COUNTER+.022
        n.set(tap=1,dial=(V((-.146,-.62,COUNTER+.0015)),Q((0,1,0),.004*sin(7*t)),.88),lever=lv,water=((V((at.x,at.y,low)),.0175*pulse,.0155,at.z-low),(V((at.x,at.y-.002,COUNTER+.022)),.026*(2-pulse),.014,palm.z-GLOVE-COUNTER-.018) if back<.25 else (AWAY,1.,1.,1.)))
        splash(f,t,V((at.x,at.y-.05,palm.z+.02)) if back<.25 else V((at.x,at.y-.02,COUNTER+.10)),26,5,.34,.70,.05)
        if hot:steam(f,q,V((SINK.x,SINK.y-.02,COUNTER+.12)));pts['x']=V((SINK.x,SINK.y-.10,COUNTER+.105))
        p.face(f,q,mouth='smile' if not hot else 'flat',brow=.2 if not hot else .7,glance=(.004,-.016),beads=1,blush=1)
    elif j=='jar':
        go=ease((t-.42)/.45);m=stand(.05,low=.35);p.look(f,-.03,.06*(1-go),.04*sin(3*t));at=V((.045,-.58,COUNTER+.001));dip=V((.010,-.53,COUNTER+.125+GLOVE+.010+.012*sin(9*t)*(1-go)));p.hand('R',f,dip.lerp(p.touch(-.118,-.085,.010),go)+V((-.05,-.03,0))*sin(pi*go),elbow=(-.62,-.10,1.12));p.hand('L',f)
        n.set(cream=(at,Q(Z,.06*sin(3*t)),1.34));p.face(f,q,mouth='smile',glance=(-.004,-.016*(1-go)),beads=1,blush=1)
    elif j=='away':
        w=10*t;m=stand(.02);p.look(f,.05*sin(5*t),-.10,.05*sin(4*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,p.touch(g*(.130+.010*cos(w)),-.098+.024*sin(w+g),.012))
        p.face(f,q,eyes='happy',mouth='smile' if t<.35 else 'grin',beads=1,blush=0);n.set(smear=(1+.02*sin(w),)*2)
    elif j=='dry':
        d=ease((t-.45)/.75);m=stand(.02);p.look(f,.12*sin(2.2*t)+.02,-.08,.05*sin(3*t));w=RUB(q);off=ease((t-.25)/.40);p.hand('R',f,p.touch(-.122+.021*cos(w),-.078+.021*sin(w),.006).lerp(p.idle['R'],off)+V((-.10,-.08,0))*sin(pi*off),elbow=(-.62,-.10,1.10));p.hand('L',f)
        p.face(f,q,mouth='flat' if t<.75 else 'sad',brow=.9*d,glance=(-.006,-.010),blush=1-d,dry=d)
    elif j=='dont':
        s=ease((said(59,q)+.05)/.55);m=stand(.05,low=.35);p.look(f,-.20*s+.02*sin(3*t),.08,.05*sin(3.4*t));dx=V((-.060*s,0,0));p.hand('R',f);n.set(scrub=(V((-.095,-.58,COUNTER+.001))+dx,Q(Z,.03*sin(5*t)),1.12));brushed=True
        brush_at(f,V((.040,-.66,COUNTER+.0025))+dx,Q(Z,.90+.02*sin(4*t)),0,1.10);p.hand('L',f,V((.194,-.480,COUNTER+GLOVE+.010+.004*sin(8*t)))+dx,elbow=(.64,-.10,1.24));p.face(f,q,mouth='flat',brow=.5,glance=(-.010*s,-.015),blush=1);pts['x']=V((-.020,-.62,COUNTER+.055))+dx
    elif j=='sunburn':
        m=stand(.02);p.look(f,.06*sin(3*t),-.08,.06*sin(4*t));n.set(burn=throb,sun=(V((.232,.60,1.975)),Q((0,1,0),.5*t),1.22+.03*sin(9*t)));p.face(f,q,mouth='sad',brow=1,glance=(.010,.006),blush=0,wide=.94)
        for k,g in(('L',1),('R',-1)):p.hand(k,f,(g*(.272+.010*sin(9*t)),-.20,1.440+.010*sin(9*t+g)),elbow=(g*.62,-.05,1.12))
    elif j=='cut':
        m=stand(.02);p.look(f,.36+.05*sin(2.6*t),-.06,.07+.03*sin(3.5*t));n.set(bandage=1);p.hand('L',f);p.hand('R',f);p.face(f,q,mouth='flat',brow=.7,glance=(-.012,-.010));blush(f,1,0)
    elif j=='often':
        m=stand(.02);p.look(f,.08+.03*sin(3*t),-.06,.05*sin(3*t));n.set(sore=(throb,throb));h=p.hand('L',f,(.245,-.30,1.385+.005*sin(6*t)),elbow=(.62,-.12,1.02));p.hand('R',f);p.face(f,q,mouth='sad',brow=.9,glance=(.014,-.012),blush=0)
        k=1+int(len(MANY)*min(1,t/1.25));n.set(cal=(h+Z*(GLOVE+.005),Q((0,1,0),.02*sin(6*t)),.68),days={d:(1.,0.) for d in MANY[:k]})
    elif j in('toooften','fewer'):
        less=j=='fewer';m=stand(.03,low=.30);p.look(f,.05*sin(2.4*q),.10,.05*sin(3*q));rest();rock=Q((0,1,0),.008*sin(5*q));n.set(cal=(V((0,-.64,COUNTER+.002)),rock,.94),sore=(throb,throb) if not less else (0,0));gone={d:ease((t-.05-.026*k)/.20) for k,d in enumerate(LOSE)} if less else {}
        n.set(days={d:(1-gone.get(d,0) if d in gone else 1+(.10*max(0,sin(12*t-.5*(d%7))) if not less else 0),gone.get(d,0.)) for d in MANY});p.face(f,q,mouth='flat' if not less else 'smile',brow=.8 if not less else .1,glance=(0,-.016),blush=float(less))
    else:
        up=ease(t/.22);w=sin(11*t)*up;m=stand();p.look(f,.03,-.02,.07*sin(5.5*t));p.hand('R',f,p.idle['R'].lerp(V((-.285+.035*w,-.20,1.60+.008*abs(w))),up));h=p.hand('L',f,(.232,-.27,1.330+.006*b))
        p.face(f,q,eyes='open' if t<.55 else 'happy',mouth='smile' if t<.35 else 'grin',blush=1.12,wide=1.05);n.set(timer=(h+Z*(GLOVE+.005),Q((0,1,0),.05*w),30))
    if not brushed:brush_at(f)
    n.done();return m,pts
YEL,ICE,BAD,PEACH='#ffe183','#8fe9e0','#ff7b7b','#ffb59e'
near=((0,-1.60,1.68),(0,0,1.640),54);beside=((.045,-1.90,1.67),(.045,0,1.600),50);mid=((.02,-2.35,1.62),(.02,0,1.45),50);sink=((-.015,-1.85,1.32),(-.015,0,1.075),50);page=((0,-1.85,1.32),(0,0,1.075),50)
cells=lambda x,y,z,ax,az,lens:(SKIN+V((x,y,z)),SKIN+V((ax,0,az)),lens)
shots=[(0,'hook','TOO HARD',BAD,(-.05,-1.45,1.67),(-.05,0,1.635),52),(5,'five','FIVE MINUTES',BAD,*beside),(7,'sore','RED AND SORE',BAD,(-.03,-1.40,1.67),(-.03,0,1.640),54),
 (13,'lift','DEAD SKIN CELLS',ICE,*cells(0,-1.85,.80,0,.50,50)),(18,'toomuch','TOO MUCH',BAD,*cells(.25,-1.85,.82,0,.50,50)),(23,'irritates','IRRITATED SKIN',BAD,*cells(-.28,-1.50,.74,0,.47,50)),
 (26,'light','LIGHT PRESSURE',ICE,*beside),(28,'circles','SMALL CIRCLES',ICE,(.062,-1.66,1.665),(.062,0,1.610),50),(30,'thirty','30 SECONDS',YEL,*beside),
 (36,'rinse','RINSE',ICE,(0,-1.75,1.68),(0,0,1.625),54),(40,'lukewarm','LUKEWARM WATER',ICE,*sink),(43,'nothot','NOT HOT',BAD,*sink),(46,'jar','MOISTURIZER',PEACH,*page),(48,'away','RIGHT AWAY',PEACH,*near),
 (50,'dry','DRY SKIN',YEL,(0,-1.80,1.68),(0,0,1.625),54),(57,'dont','DO NOT EXFOLIATE',BAD,*page),(61,'sunburn','SUNBURN',BAD,(.03,-1.70,1.67),(.03,0,1.635),52),(66,'cut','OPEN CUT',BAD,(-.03,-1.38,1.67),(-.03,0,1.640),54),
 (70,'often','OFTEN RED',BAD,(.05,-1.85,1.66),(.05,0,1.585),50),(76,'toooften','TOO OFTEN',BAD,*page),(80,'fewer','LESS OFTEN',ICE,*page),(82,'follow','FOLLOW FOR MORE',PEACH,*mid)]
shoot(shots,('dry',lambda e,a,u:(e+V((0,.40*ease(u),0)),a+V((0,0,.014*ease(u))))),pose)
