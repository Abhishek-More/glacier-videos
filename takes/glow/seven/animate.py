import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
INK=paint('Face ink','0B0714');WHITE=paint('Face white','FFFFFF');PAPER=paint('Label','FFF6E8');GOLD=paint('Gold','F3C27A',.3,.16);LETTER=paint('Aubergine ink','2A1838')
def loft(name,rows,mat,root,ink=.003,n=44):
    """Stack ovals (half width, half depth, height)."""
    verts=[(a*cos(2*pi*k/n),b*sin(2*pi*k/n),z) for a,b,z in rows for k in range(n)];m=len(rows)
    faces=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(m-1) for k in range(n)]+[tuple(range(n))[::-1],tuple(range((m-1)*n,m*n))]
    return geom(name,verts,faces,mat,root,ink=ink,smooth=True)
tipped=lambda turn,half:half*abs((turn@V((1,0,0))).z)  # Lift a leaning base so its low edge stays on the counter.
class Product:
    """A bottle with shifty eyes and a plain word on it. Origin at the base, front on -Y."""
    def __init__(self,word,color,rows,cap,capmat,eyes,label,size,face=1.):
        self.root=r=node(word);self.rows=rows;loft('Body',rows,paint(word+' body',color,.3,.22),r);self.top=max(rows[-1][2],cap[-1][2])
        loft('Cap',cap,capmat,r);a,b=label;cut=[z for *_,z in rows if a<z<b]
        loft('Band',[(w+.0008,d+.0008,z) for z in (a,*cut,b) for w,d in (self.size(z),)],PAPER,r,ink=0)
        t=text(word,(0,0,0),size,LETTER,depth=0);bpy.context.view_layer.update();flat=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(t)
        for v in flat.vertices:x,z=v.co.x,(a+b)/2+v.co.y;v.co=(x,self.front(x,z)-.0018,z)
        node('Word',flat,r);self.pupils=[];self.lids=[]
        for g in (-1,1):
            x=.0135*face*g;eye=node('Eye',None,r,(x,self.front(x,eyes)-.0012,eyes));orb('White',(0,0,0),(.0105*face,.005,.0122*face),WHITE,eye,ink=.0016);self.lids.append(eye)
            p=orb('Pupil',(0,-.0042,0),(.0056*face,.0024,.0068*face),INK,eye);orb('Glint',(-.0018*face,-.0022,.0026*face),(.0018*face,.001,.0020*face),WHITE,p);self.pupils.append(p)
        self.face=face;z=eyes-.0185*face;line=lambda n,h:tube('Mouth '+n,[(x,self.front(x,z+h(x/face/.008))-.0012,z+h(x/face/.008)) for x in [face*.008*(k/8-1) for k in range(17)]],.0013*face,INK,r)
        self.lips=dict(flat=line('flat',lambda u:0),worry=line('worry',lambda u:.0016*face*sin(9*u)),smile=line('smile',lambda u:-.0036*face*(1-u*u)))
        solid(word.lower(),r)
    def size(self,z):
        for (a,b,y),(c,d,w) in zip(self.rows,self.rows[1:]):
            if z<=w:v=(z-y)/(w-y);return a+(c-a)*v,b+(d-b)*v
    def front(self,x,z):a,b=self.size(z);return -b*max(0,1-(x/a)**2)**.5
    def put(self,f,at=AWAY,turn=None,scale=1.,look=(0,0),mouth='flat'):
        turn=turn or Q();at=at+Z*tipped(turn,max(self.rows[0][0],self.rows[1][0]))
        key(self.root,f,at,turn,scale);blink=max(0,1-abs((f/fps+self.top*31)%2.3-1.1)/.09);k=self.face
        for p,l in zip(self.pupils,self.lids):key(p,f,V((.0044*k*look[0],-.0042,.0046*k*look[1])));key(l,f,scale=(1,1,1-.9*blink))
        for n,o in self.lips.items():key(o,f,scale=float(n==mouth))
CAP=paint('Cap white','FFF1E6',.3,.2)
cast=dict(
 cleanser=Product('CLEANSER','7FDCCB',[(.043,.027,0),(.047,.030,.006),(.047,.030,.122),(.040,.026,.140),(.017,.016,.150),(.017,.016,.156)],[(.020,.020,.154),(.020,.020,.172),(.012,.012,.176)],CAP,.104,(.026,.078),.0148),
 toner=Product('TONER','B79BEA',[(.025,.025,0),(.028,.028,.006),(.028,.028,.158),(.022,.022,.172),(.014,.014,.178)],[(.018,.018,.176),(.018,.018,.212),(.015,.015,.216)],GOLD,.144,(.076,.118),.0150,.86),
 serum=Product('SERUM','FF9A3D',[(.028,.028,0),(.031,.031,.006),(.031,.031,.082),(.024,.024,.094),(.013,.013,.100)],[(.016,.016,.099),(.016,.016,.114),(.011,.011,.117),(.012,.012,.140),(.006,.006,.150)],paint('Rubber','4B3560',.5,.1),.066,(.014,.044),.0160,.95),
 cream=Product('CREAM','FFA27E',[(.044,.044,0),(.050,.050,.006),(.050,.050,.078),(.045,.045,.084)],[(.052,.052,.084),(.053,.053,.088),(.053,.053,.108),(.047,.047,.114)],GOLD,.062,(.014,.042),.0200,1.05),
 acid=Product('ACID','F2607F',[(.029,.023,0),(.032,.026,.005),(.032,.026,.150),(.027,.022,.160),(.013,.013,.165)],[(.017,.017,.164),(.017,.017,.186),(.013,.013,.190)],LETTER,.138,(.072,.112),.0190,.94),
 mask=Product('MASK','8CCB6B',[(.033,.033,0),(.037,.037,.006),(.037,.037,.080),(.032,.032,.086)],[(.039,.039,.086),(.039,.039,.100),(.024,.024,.112),(.006,.006,.115)],CAP,.063,(.014,.042),.0180),
 spf=Product('SPF 50','FFD04D',[(.032,.025,.028),(.037,.027,.034),(.041,.022,.100),(.044,.010,.165),(.045,.004,.176),(.045,.004,.190)],[(.027,.022,0),(.028,.023,.004),(.028,.023,.029)],paint('SPF cap','FF7F4D',.3,.2),.118,(.046,.088),.0178))
solid('cleanser',tube('Pump',[(0,0,.174),(0,0,.200),(-.004,0,.206),(-.040,0,.201)],.0062,CAP,cast['cleanser'].root,ink=.0025))
# Two rows: the short ones and the three keepers never hide a face.
CROWD=dict(serum=(-.222,-.56),mask=(.222,-.56),toner=(-.047,-.53),acid=(.047,-.53),cleanser=(-.128,-.67),cream=(0,-.70),spf=(.128,-.67))
LINE=dict(zip(('toner','cleanser','serum','cream','acid','spf','mask'),(-.276,-.188,-.096,-.002,.092,.182,.277)))
# Angry patches, grown from their middles.
RED,PINK=paint('Angry','F0483F'),paint('Angry edge','FF948A');face=pip.mount;patches=[];smears=[]
for k,(x,z,r) in enumerate(((.118,-.050,.041),(-.114,-.058,.043),(-.030,.070,.030),(.050,-.124,.029),(-.052,-.128,.026),(.076,.078,.023),(.0,-.022,.018),(-.150,.022,.021),(.152,.026,.020),(-.095,.080,.017))):
    ring=lambda s,p:[(x+r*s*w*cos(a),z+r*s*.88*w*sin(a)) for a in [2*pi*j/36 for j in range(36)] for w in (1+.13*sin(3*a+p)+.08*sin(5*a+2*p),)]
    root=node('Patch',None,face,on_head(x,z));patches.append(root)
    for s,m,l in ((1,PINK,.0012),(.70,RED,.0019)):o=decal('Blotch',ring(s,2.1*k),m,face,l,(x,z));o.parent=root;o.location-=root.location
    for j in range(3):a=2.1*j+k;o=oval(x+r*.30*cos(a),z+r*.30*sin(a),.0030,.0026,paint('Angry spot','B3202B'),face,.0026);o.parent=root;o.location-=root.location
for (x,z,a),c in zip(((.118,-.050,.3),(-.114,-.058,-.4),(-.030,.074,.1),(.050,-.122,.5),(-.052,-.128,-.3),(.080,.080,-.2),(0,-.028,.2)),('7FDCCB','B79BEA','FF9A3D','FFF6E8','F2607F','8CCB6B','FFD04D')):
    root=node('Smear',None,face,on_head(x,z));smears.append(root)
    for l,w,m in ((.0030,1.14,INK),(.0040,1,paint('Dab '+c,c))):o=oval(x,z,.031*w,.0155*w*(1+.3*(w-1)),m,face,l,a);o.parent=root;o.location-=root.location
sun=[]
for x,z,r in ((.105,-.052,.014),(-.105,-.052,.014),(0,-.026,.012),(.0,.074,.015),(.0,-.128,.013)):
    root=node('Sunscreen dot',None,face,on_head(x,z));sun.append(root)
    for l,w,m in ((.0030,1.20,INK),(.0040,1,paint('Sunscreen','FFE9A8'))):o=oval(x,z,r*w,r*w,m,face,l);o.parent=root;o.location-=root.location
puffs=Bits(lambda k:orb('Puff',(0,0,0),.020,WHITE,None,.0035,.10,k),16)
# A height chart to stand suspects against.
TOP=.250;BY=-.475;board=node('Height chart',None,None,(0,BY,COUNTER))
box('Card',(0,0,TOP/2),(.86,.012,TOP),paint('Card','E9DDF7',.7,.12),board,ink=.004)
for k in range(1,5):
    z=.0508*k;box('Height line',(0,-.0066,z),(.86,.001,.0040 if k%2 else .0062),paint('Chart line','6F559E'),board)
    for x in (-.327,.327):text(str(2*k),(x,-.0070,z+.0165),.026,LETTER,board,0)
solid('board',board)
# Seven days.
cal=node('Calendar');box('Page',(0,0,.105),(.190,.016,.210),PAPER,cal,.006,.0045);box('Header',(0,-.0085,.180),(.184,.002,.052),paint('Calendar red','F2607F'),cal)
text('DAY',(0,-.0102,.180),.040,WHITE,cal,0);days=[text(str(k),(0,-.0092,.076),.150,LETTER,cal,0) for k in range(1,8)]
for x in (-.055,.055):tube('Ring',[(x,.012*cos(a),.210+.016*sin(a)) for a in [2*pi*k/20 for k in range(20)]],.0042,GOLD,cal,closed=True,ink=.002)
solid('calendar',cal)
# A dropper for the arm test, hung under a glove.
drop=node('Dropper');loft('Glass tube',[(.0022,.0022,0),(.0055,.0055,.014),(.0065,.0065,.060)],paint('Serum glass','FFC27A',.2,.35),drop,.0022);loft('Collar',[(.012,.012,.058),(.012,.012,.072)],GOLD,drop,.0022)
loft('Bulb',[(.010,.010,.071),(.014,.014,.084),(.014,.014,.102),(.007,.007,.116)],paint('Rubber','4B3560',.5,.1),drop,.0025);solid('dropper',drop)
AMBER=paint('Serum','FFB13D',.2,.6);bit=orb('Serum drop',(0,0,0),(.0075,.0075,.0105),AMBER,None,.0022);dab=orb('Dab',(0,0,0),(.034,.021,.011),AMBER,None,.003)
sweat=[bead(cast['serum'].root,(0,0,0),r) for r in (.0085,.0065)]
# Rolling up his left sleeve.
rig=pip.rig;sleeve=[o for o in bpy.data.objects if o.get('solid') in('foreL','armL')]
for o in bpy.data.objects:
    if o.parent==rig and o.parent_bone=='lowerarm_L':solid('foreL',o)
short=node('Short sleeve');lathe('Sleeve',[(.001,.005),(.039,.005),(.049,.016),(.057,.170),(.050,.180)],paint('Robe','FFB09A'),short,ink=.0045)
lathe('Rolled cuff',[(.050,.148),(.062,.151),(.069,.163),(.069,.190),(.062,.202),(.040,.204),(.030,.196)],paint('Robe trim','FFF3EA'),short,ink=.0045);solid('armL',short)
joint=lambda b:rig.matrix_world@pip.bones[b].head
def bare(f,on):
    for o in sleeve:key(o,f,scale=float(not on));o.hide_render=on;o.keyframe_insert(data_path='hide_render',frame=f)
    a,b=joint('upperarm_L'),joint('lowerarm_L');key(short,f,a if on else AWAY,(b-a).to_track_quat('Z','Y'))
def forearm(u,up=Z,r=.0215):
    """A spot on the bare forearm, u of the way from the elbow, and which way it faces."""
    a,b=joint('lowerarm_L'),joint('hand_L');d=(b-a).normalized();n=(V(up)-d*V(up).dot(d)).normalized();return a+(b-a)*u+n*r,Matrix((d,n.cross(d),n)).transposed().to_quaternion()
show(wall,1,False)
class Now:
    """What this frame uses. Everything left out is parked."""
    def __init__(self,f):self.f=f;self.here=set();self.kept={}
    def put(self,n,at,**k):self.here.add(n);cast[n].put(self.f,V((at[0],at[1],at[2] if len(at)>2 else COUNTER)),**k)
    def set(self,**k):self.kept.update(k)
    def done(self):
        f,g=self.f,self.kept.get
        for n,o in cast.items():
            if n not in self.here:o.put(f)
        for group,name in ((patches,'red'),(smears,'smear'),(sun,'sun')):
            v=g(name,0)
            for k,o in enumerate(group):key(o,f,scale=float(v(k) if callable(v) else v))
        key(board,f,V((0,BY,COUNTER)) if g('board') else AWAY);key(cal,f,*g('cal',(AWAY,Q())))
        for k,o in enumerate(days):key(o,f,scale=float(k==g('day',0)))
        key(drop,f,g('drop',AWAY));key(bit,f,g('bit',AWAY));key(dab,f,*g('dab',(AWAY,Q(),1.)))
        for o,p in zip(sweat,g('sweat',(None,None))):key(o,f,p or V((0,0,-30)),scale=1. if p else 0.)
        bare(f,bool(g('bare')));puffs.done(f)
def steam(f,q,rate=5.5):
    for k in range(10):
        g=1 if k%2 else -1;a=(q*rate/6+(k//2)/5+.1*(k%2))%1;puffs.put(f,pip.around(g*1.35,.085,HEAD+.035+.055*a)+V((g*.018*sin(7*a+k),0,.21*a)),Q(),(.55+1.25*a)*min(1,(1-a)*3.5))
hop=lambda t,h=.03,d=.22:h*max(0,4*span(t,0,d)*(1-span(t,0,d)))
def crouch(f,q,low=.43,lean=.10,**k):return pip.stand(f,q,lean=lean,low=low,**k)
def fists(f,q,x=.308,y=-.47):
    for k,g in(('L',1),('R',-1)):pip.hand(k,f,(g*x,y,COUNTER+GLOVE+.004+.012*max(0,sin(9*q+g))),elbow=(g*.62,-.05,1.36))
def kilroy(f,x=.30):
    """Peering over the chart, gloves on its top edge."""
    for k,g in(('L',1),('R',-1)):pip.hand(k,f,(g*x,BY,COUNTER+TOP+GLOVE+.004),elbow=(g*.60,-.05,1.20))
pulse=lambda q,k:1+.09*sin(8*q+1.3*k)

def pose(j,t,u,f,q):
    p=pip;pts={};b=sin(2.1*q);n=Now(f);set_clock(dial,f,(22*60+48 if j=='night' else 8*60+5)+q/2)
    if j=='hook':
        m=crouch(f,q);p.look(f,.10*sin(2.6*q),.12,.07*sin(5.2*q));fists(f,q);p.face(f,q,mouth='sad',brow=-1,glance=(.010*sin(2.6*q),-.010),blush=0);n.set(red=lambda k:pulse(q,k));steam(f,q)
        for k,(w,at) in enumerate(CROWD.items()):n.put(w,(*at,COUNTER+hop((q*1.6+.37*k)%1.6-.3,.012)),turn=Q((0,1,0),.05*sin(7*q+k)),look=(-.8*at[0]/.22,1),mouth='worry')
    elif j=='night':
        m=p.stand(f,q,lean=.03);w=15*t;p.look(f,.10*sin(w*.5),.03,.08*sin(w*.5))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,p.touch(g*(.128+.012*cos(w)),-.080+.034*sin(w+g),.008))
        p.face(f,q,eyes='happy',mouth='grin',blush=1);n.set(smear=lambda k:ease((t+.55-.17*k)*6))
    elif j=='see':
        e=ease((t-.40)*5);m=p.stand(f,q,lean=.03+.08*e);p.look(f,.16*sin(3*t)*(1-e),.02,.05*sin(4*t));p.hand('L',f,p.idle['L'].lerp(V((.265,-.22,1.52)),e));p.hand('R',f,p.idle['R'].lerp(V((-.265,-.22,1.52)),e))
        p.face(f,q,mouth='oh' if e>.3 else 'flat',brow=.9,wide=1+.20*e,blush=0);n.set(red=lambda k:ease((t+.30-.09*k)*5)*pulse(q,k))
    elif j=='mad':
        m=p.stand(f,q,lean=.05);p.look(f,.045*sin(31*t),.10,.05*sin(23*t));p.hand('L',f);p.hand('R',f);p.face(f,q,mouth='wobble',brow=-1.15,glance=(0,-.004),blush=0);n.set(red=lambda k:1.08*pulse(2*q,k));steam(f,q,11)
    elif j in('lineup','quiet','add','busted'):
        m=crouch(f,q,low=.36 if j=='quiet' else .285,lean=.02);kilroy(f,.215 if j in('add','busted') else .30);n.set(board=1);x0=-.15+.30*ease(u)
        if j=='lineup':
            p.look(f,-.30+.60*u,.22,.03*b);p.face(f,q,mouth='sad',brow=-1,glance=(-.012+.024*u,-.014),blush=0);n.set(red=lambda k:pulse(q,k))
            for k,(w,x) in enumerate(LINE.items()):n.put(w,(x,-.62,COUNTER+hop(t-.05*k,.02)),look=(.9*(-1 if k<3 else 1) if t>.62+.03*k else 0,.7 if t<.62 else .1),mouth='flat')
        elif j=='quiet':
            p.look(f,-.34+.68*ease(u),.26,0);p.face(f,q,mouth='flat',brow=-1,glance=(-.012+.024*u,-.014),blush=0);n.set(red=lambda k:pulse(q,k))
            for k,(w,x) in enumerate(LINE.items()):n.put(w,(x,-.62),turn=Q((0,1,0),.03*sin(6*q+2*k)),look=(1 if x>x0-.02 else -1,.25*sin(3*q+k)),mouth='worry' if k%3==1 else 'flat')
        elif j=='add':
            e=ease((t-.18)/.45);p.look(f,-.06,.24,.03*b);p.face(f,q,mouth='smile',glance=(-.004,-.014),blush=1);at=V((-.075,-.58,COUNTER)).lerp(V((-.01,-.73,COUNTER)),e)
            for k,(w,x) in enumerate((('toner',-.180),('acid',.085),('mask',.195))):n.put(w,(x,-.56,COUNTER),turn=Q((0,1,0),.03*sin(5*q+k)),look=(-1 if x>0 else 1,-.3),mouth='flat')
            n.put('serum',at+Z*abs(sin(2*pi*e))*.022,turn=Q((0,1,0),.10*sin(2*pi*e)+.04*sin(6*q)),look=(0,.2),mouth='smile' if e>.9 else 'flat')
        else:
            p.look(f,.02*sin(9*t),.30,0);p.face(f,q,mouth='sad',brow=-1.1,glance=(0,-.015),blush=0);n.set(red=lambda k:.9*pulse(q,k))
            n.put('serum',(.004*sin(38*t),-.66),turn=Q((0,1,0),.03*sin(31*t)),look=(-1 if (t*2.4)%2<1 else 1,.35),mouth='worry');sweating(n,q)
    elif j=='pile':
        gap=.165;at=lambda k:-.11+gap*k;m=crouch(f,q);hit=max([exp(-14*(t-at(k)-.10)) for k in range(7) if t>=at(k)+.10] or [0]);p.look(f,.05*sin(5*t),.10-.06*hit,.04*sin(9*t));fists(f,q)
        p.face(f,q,mouth='wobble' if t>.3 else 'smile',brow=.9*ease(t*2),wide=1+.14*hit,glance=(0,-.010),blush=0);n.set(red=lambda k:ease((t-at(min(6,k*.75))-.10)*9)*pulse(q,k))
        for k,w in enumerate(('cream','cleanser','spf','toner','acid','serum','mask')):
            s=t-at(k);fall=.62*(1-span(s,0,.12)**2)
            if s>-.04:x,y=CROWD[w];n.put(w,(x,y,COUNTER+fall),turn=Q((0,1,0),(.25 if k%2 else -.25)*fall),scale=(1,1,1-.16*exp(-13*(s-.12))) if s>=.12 else 1.,look=(0,.8),mouth='smile')
    elif j=='itch':
        w=24*t;m=p.stand(f,q,lean=.03);p.look(f,-.10+.03*sin(w),.03,-.10+.03*sin(w));p.hand('L',f,p.touch(.150+.006*sin(w),-.075+.020*sin(w),.006));p.hand('R',f)
        p.face(f,q,eyes='open',mouth='wobble',brow=1,glance=(.012,-.006),blush=0);n.set(red=lambda k:(.85+.42*ease(u*1.3))*(1+.10*sin(13*t+1.7*k)))
    elif j=='three':
        e=ease((t-.10)/.55)*.5;g=ease((t-.62)/.35);m=crouch(f,q);p.look(f,.0,.16,.02*b);p.hand('L',f);p.hand('R',f);p.face(f,q,mouth='flat' if t<.7 else 'smile',brow=.3,glance=(0,-.013),blush=0);n.set(red=lambda k:.85*pulse(q,k))
        for w,(x,y) in CROWD.items():
            side=1 if x>0 else -1
            if w in('serum','mask','toner','acid'):n.put(w,(x+side*(e+.0),y),turn=Q((0,1,0),-side*.16*sin(pi*min(1,2*e))),look=(-side,.3),mouth='worry')
            else:n.put(w,(x*(1-.10*g),y,COUNTER+hop(t-.66-.09*(x>0)-.05*(x==0),.030,.26)),look=(0,.2),mouth='smile' if t>.6 else 'flat')
    elif j in('wash','moist','block'):
        who=dict(wash='cleanser',moist='cream',block='spf')[j];w=(17 if j=='wash' else 12)*t;m=crouch(f,q,low=.44,lean=.06);p.look(f,.05*sin(w*.5),.06,.05*sin(w*.5))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,p.touch(g*(.140+.012*cos(w)),-.080+.028*sin(w+(g if j=='wash' else 0)),.012))
        p.face(f,q,eyes='happy' if j!='block' or t>.6 else 'open',mouth='smile' if j=='wash' else 'grin',beads=float(j=='wash'),cream=(ease(t*4),)*2 if j=='moist' else (0,0),blush=0 if j=='wash' else .9)
        n.set(red=dict(wash=.62,moist=.44,block=0)[j],sun=(lambda k:ease((t+.2-.10*k)*7)) if j=='block' else 0)
        n.put(who,(.0,-.80,COUNTER+hop(t+.04,.030,.26)+hop(t-.42,.016,.24)),turn=Q((0,1,0),.05*sin(6*t)),look=(0,.1),mouth='smile')
    elif j=='calm':
        e=ease(t/1.15);d=sin(pi*span(t,.1,1.3));m=p.stand(f,q,lean=.03-.05*d);p.look(f,.02,.04-.10*d,.04*sin(2*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,(g*.122,-.27,1.555-.022*e+.018*d))
        p.face(f,q,eyes='shut' if t<1.05 else 'happy',mouth='flat' if t<.5 else 'smile',brow=.2,blush=ease((t-.7)*3));n.set(red=lambda k:.62*(1-ease((t-.06*k)/.75)))
    elif j in('test','clear'):
        m=p.stand(f,q,lean=.02);low=.004*sin(3*q);p.look(f,.14 if j=='test' else .10*sin(3*t),.20 if j=='test' else .10,.07 if j=='test' else .08*sin(5*t))
        p.hand('L',f,(-.02,-.30,1.355+low),elbow=(.62,-.22,1.10));at,turn=forearm(.38);n.set(bare=1);pts['arm']=at
        if j=='test':
            away=ease((t-.72)/.30);tip=at+V((.0,0,.034+.012*sin(3*t)+.03*away));fell=span(t,.12,.30);land=ease((t-.30)/.12)
            n.set(drop=tip);p.hand('R',f,tip+Z*(.116+GLOVE+.003),elbow=(-.52,-.36,1.52));p.face(f,q,mouth='flat' if t<.4 else 'smile',brow=.3,glance=(.010,-.014))
            if t<.30:n.set(bit=(tip-Z*.006).lerp(at,fell*fell))
        else:land=1;p.hand('R',f);p.face(f,q,eyes='open' if t<.45 else 'happy',mouth='smile' if t<.45 else 'grin',glance=(.006,-.012))
        n.set(dab=(at,turn,max(.001,land)))
    elif j=='week':
        m=crouch(f,q,low=.44,lean=.04);p.look(f,.22*(1-ease(t*2-1)),.10,.05*sin(6*t));p.hand('L',f,(.265,-.25,1.330+.008*sin(8*t)),elbow=(.62,-.10,.70));p.hand('R',f);p.face(f,q,mouth='flat' if t<.75 else 'smile',glance=(.012*(1-u*2),-.008))
        at,turn=forearm(.42,(0,-1,.0));day=min(6,int(t/.145));rock=Q((0,1,0),.05*sin(20*t)*exp(-2.5*max(0,t-.8)));n.set(bare=1,dab=(at,turn,1.),cal=(V((-.030,-.72,COUNTER))+Z*tipped(rock,.096),rock),day=day)
    elif j=='face':
        w=13*t;m=p.stand(f,q,lean=.02);p.look(f,-.05,.02,-.05+.04*sin(w*.5));p.hand('R',f,p.touch(-.122+.012*cos(w),-.066+.020*sin(w),.008));h=p.hand('L',f,(.215,-.26,1.440+.006*b))
        p.face(f,q,eyes='open' if t<.45 else 'happy',mouth='smile' if t<.45 else 'grin',blush=1.1);n.put('serum',h+Z*(GLOVE+.003),turn=Q((0,1,0),.07*sin(w*.5)),look=(-1,.5),mouth='smile');pts['glow']=p.mount.matrix_world@V((.125,-.16,.05))
    elif j=='again':
        e=ease((t-.30)/.30);m=p.stand(f,q,lean=.02+.03*e);p.look(f,.06*sin(2*t)+.03*e*sin(30*t),.02+.08*e,.04*sin(3*t));p.hand('L',f);p.hand('R',f)
        p.face(f,q,mouth='smile' if t<.32 else('oh' if t<.72 else 'sad'),brow=.7*e if t<.72 else -1.1,wide=1+.12*e*(t<.72),blush=1-e);n.set(red=lambda k:ease((t-.06-.085*k)*6)*pulse(q,k))
        if t>.72:steam(f,q,8)
    elif j=='stare':
        e=ease(t/.6);m=crouch(f,q,low=.42+.04*e,lean=.06+.10*e);p.look(f,.0,.16+.10*e,.03*sin(5*t));p.hand('L',f);p.hand('R',f);p.face(f,q,mouth='flat',brow=-1.1,glance=(0,-.015),wide=.86,blush=0);n.set(red=lambda k:.95*pulse(q,k))
        n.put('serum',(.004*sin(34*t),-.80),turn=Q((0,1,0),.02*sin(29*t)),look=(1 if t>.45 else 0,.0 if t>.45 else .9),mouth='worry');sweating(n,q)
    else:
        up=ease(t/.22);w=sin(11*t)*up;m=p.stand(f,q,lean=.02);p.look(f,.03,.02,.07*sin(5.5*t))
        p.hand('R',f,p.idle['R'].lerp(V((-.285+.035*w,-.20,1.60+.008*abs(w))),up));h=p.hand('L',f,(.215,-.27,1.36+.006*b))
        p.face(f,q,eyes='open' if t<.55 else 'happy',mouth='grin',blush=1.12,wide=1.05);n.put('cream',h+Z*(GLOVE+.003),turn=Q((0,1,0),.05*w),look=(0,.1),mouth='smile')
    n.done();return m,pts
def sweating(n,q):
    s=cast['serum'];out=[]
    for k,x in enumerate((.0268,-.0272)):a=(q*.85+.5*k)%1;z=.084-.060*a*a;out.append(V((x,s.front(x,z)-.002,z)))
    n.set(sweat=out)
YEL,ICE,BAD,PEACH='#ffe183','#8fe9e0','#ff7b7b','#ffb59e'
near=((.045,-1.86,1.70),(.045,0,1.630),54);close=((0,-1.55,1.70),(0,0,1.680),56);mid=((.02,-2.35,1.62),(.02,0,1.45),50)
row=((0,-1.95,1.34),(0,0,1.10),48);chart=((0,-2.14,1.33),(0,0,1.145),45);macro=((0,-1.95,1.27),(0,0,1.083),49);test=((.07,-1.75,1.62),(.07,0,1.475),60)
shots=[(0,'hook','7 PRODUCTS',YEL,*row),(5,'night','LAST NIGHT',PEACH,*near),(10,'see','UH OH',BAD,*near),(15,'mad','SO MAD',BAD,*close),
 (18,'lineup','WHO DID IT?',YEL,*chart),(23,'quiet','NOT TALKING',YEL,(-.15,-1.62,1.24),(-.15,0,1.075),49),(29,'pile','TOO MANY',BAD,*row),(36,'itch','IRRITATED',BAD,(.05,-1.55,1.70),(.05,0,1.680),54),
 (40,'three','BACK TO 3',ICE,*row),(45,'wash','1. CLEANSER',ICE,*macro),(48,'moist','2. CREAM',PEACH,*macro),(50,'block','3. SUNSCREEN',YEL,*macro),
 (52,'calm','LET IT CALM DOWN',ICE,*close),(57,'add','ONE AT A TIME',YEL,(0,-2.14,1.33),(0,0,1.145),48),(64,'test','TEST YOUR ARM',YEL,*test),(70,'week','7 DAYS OR MORE',YEL,(.080,-1.95,1.27),(.080,0,1.083),49),
 (75,'clear','ALL CLEAR',ICE,*test),(79,'face','NOW YOUR FACE',PEACH,*near),(85,'again','MAD AGAIN?',BAD,*close),(92,'stare','IT WAS YOU',BAD,*macro),(95,'busted','BUSTED',BAD,(0,-2.14,1.33),(0,0,1.145),48),(98,'follow','FOLLOW FOR MORE',PEACH,*mid)]
shoot(shots,('quiet',lambda e,a,u:(e+V((.30*ease(u),0,0)),a+V((.30*ease(u),0,0)))),pose)
