import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from mathutils import Matrix
ink,creamy=outline_flat(),paint('Cream','FFFDF6',.32,.5)
def loft(name,rows,mat,parent,n=44):
    """Flat-fronted bottle body from (half width, half depth, height) rows."""
    sq=lambda c:abs(c)**.5*(1 if c>0 else -1)
    verts=[(a*sq(cos(2*pi*k/n)),b*sq(sin(2*pi*k/n)),z) for a,b,z in rows for k in range(n)]
    faces=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(rows)-1) for k in range(n)]+[tuple(range(n))[::-1],tuple(range((len(rows)-1)*n,len(rows)*n))]
    return geom(name,verts,faces,mat,parent,ink=.0035,smooth=True)
# Sunscreen, origin at the base, label on -Y.
spf=node('Sunscreen');loft('Bottle',[(.054,.024,0),(.062,.030,.010),(.064,.032,.10),(.061,.029,.150),(.044,.022,.170),(.022,.018,.174)],paint('Sun bottle','FFB52E',.4,.2),spf)
lathe('Bottle cap',[(.021,.174),(.021,.198),(.017,.204)],paint('Coral','FF6F61'),spf,ink=.003);box('Sticker',(0,-.0295,.088),(.104,.008,.122),paint('Label','FFF6E8'),spf,.003)
text('SPF',(0,-.0345,.128),.034,ink,spf);fifty=text('50',(0,-.0345,.074),.082,paint('Burnt','E2452F'),spf)
NOZZLE=.206
def mark(body,size,mat):
    """A loose number with a thick dark edge."""
    root=node('Mark');text(body,(0,-.008,0),size,mat,root,.004);back=text(body,(0,0,0),size,ink,root,.004);back.data.offset=size*.055;return root
flying,what=mark('50',.080,paint('Butter','FFD77A')),mark('?',.150,paint('Butter','FFD77A'))
# Teaspoon: bowl opens up, handle along +X.
spoon=node('Teaspoon');steel=paint('Steel','C9D2E4',.25,.18);wide=lambda o:[setattr(v.co,'x',v.co.x*1.3) for v in o.data.vertices]
wide(lathe('Spoon bowl',[(.004,-.031),(.022,-.028),(.039,-.017),(.047,0),(.043,.001),(.036,-.014),(.021,-.0240),(.003,-.0265)],steel,spoon,ink=.003))
tube('Handle',[(.060,0,0),(.090,0,.004),(.150,0,.004),(.210,0,0)],.0075,steel,spoon,ink=.003)
fill=node('Fill',None,spoon,(0,0,-.0250));wide(lathe('Spoonful',[(.002,0),(.019,.0025),(.034,.0125),(.0405,.0245),(.037,.037),(.022,.046),(.003,.049)],creamy,fill,ink=.0025))
jet=node('Jet');lathe('Squeeze',[(.0085,0),(.0085,1)],creamy,jet,ink=.002)
UP=Matrix(((0,1,0),(0,0,-1),(-1,0,0))).to_quaternion()  # Handle down, bowl to the camera.
plates=[]
for k in range(2):
    d=node('Saucer');lathe('Plate',[(.022,0),(.032,.003),(.068,.016),(.066,.020)],paint('Saucer','4FC4BC',.4,.2),d,ink=.003)
    b=node('Blob',None,d,(0,0,.021));lathe('Dollop',[(.052,0),(.053,.010),(.040,.022),(.041,.036),(.026,.046),(.024,.062),(.012,.072),(.002,.090)],creamy,b,ink=.003);plates.append((d,b))
# The sun: a flat ball with a face on -Y.
R,D=.25,.085;sun=node('Sun');gold,amber=paint('Sun face','FFD23F'),paint('Sun ray','FF9A3C');orb('Sun ball',(0,0,0),(R,D,R),gold,sun,ink=.008)
front=lambda x,z,lift=0:V((x,-D*sqrt(max(0,1-(x*x+z*z)/R**2))-lift,z))
def patch(ring,mat,lift,steps=5):
    cx,cz=(sum(p[i] for p in ring)/len(ring) for i in (0,1));base=front(cx,cz,lift);n=len(ring)
    verts=[V()]+[front(cx+(x-cx)*j/steps,cz+(z-cz)*j/steps,lift)-base for j in range(1,steps+1) for x,z in ring]
    faces=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,steps) for i in range(n)]
    return geom('Sun patch',verts,faces,mat,sun,base)
def line(points,thick,lift=.004):
    c=front(sum(p[0] for p in points)/len(points),sum(p[1] for p in points)/len(points),lift);return tube('Sun line',[front(x,z,lift)-c for x,z in points],thick,ink,sun,c)
disc=lambda x,z,w,h,a=0,b=2*pi:[(x+w*cos(a+(b-a)*k/36),z+h*sin(a+(b-a)*k/36)) for k in range(36 if b-a>6 else 37)]
rays=node('Rays',None,sun)
for k in range(12):
    a=pi*k/6;out_,side=V((sin(a),0,cos(a))),V((cos(a),0,-sin(a)));tip=.375 if k%2 else .345;pts=[out_*.268-side*.046,out_*.268+side*.046,out_*tip]
    geom('Ray',[p+Y*y for y in (-.012,.012) for p in pts],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],amber,rays,ink=.006)
white=paint('Face white','FFFFFF');brows=[];lids=[]
for g in (-1,1):
    patch(disc(.085*g,.045,.030,.044),ink,.002);patch(disc(.085*g-.010,.062,.011,.013),white,.0045);patch(disc(.150*g,-.035,.030,.019),paint('Sun cheek','FF8A5C'),.002)
    lids.append((patch(disc(.085*g,.052,.036,.044,0,pi),gold,.007),line([(.085*g-.037,.052),(.085*g+.037,.052)],.0045,.007)));brows.append(line(bow(.085*g,.118,.034,.008),.0075,.006))
grin=[patch(disc(0,-.035,.092,.098,pi,2*pi),ink,.0025),patch([(-.078,-.043),(.078,-.043),(.070,-.066),(-.070,-.066)],white,.0045),patch(disc(0,-.106,.034,.016),paint('Tongue','FF7F78'),.0045)]
sad=[line([(.050*(k/12-1),-.098+.022*(1-(k/12-1)**2)) for k in range(25)],.0075)];flat=[line([(-.045,-.075),(.045,-.075)],.0075)]
tear=bead(sun,(0,0,0),.024);tear.rotation_quaternion=Q()
arm=node('Sun arm',None,sun,(-.175,-.075,-.115));tube('Arm',[(0,0,0),(-.05,-.02,-.035),(-.12,-.03,-.02)],.013,ink,arm);orb('Sun glove',(-.145,-.032,0),.044,white,arm,ink=.006)
stem=node('Stem',None,arm,(-.145,-.084,-.050));green=paint('Leaf','4FA37A',.5,.05);tube('Stalk',[(0,0,0),(0,0,.110)],.0065,green,stem,ink=.003)
bloom=node('Bloom',None,stem,(0,0,.110));tube('Stalk',[(0,0,0),(0,0,.055)],.0065,green,bloom,ink=.003);flower((0,-.006,.085),paint('Petal pink','FF8FC0'),bloom,.040)
rest=node('Rest arm',None,sun,(.175,-.075,-.115));tube('Arm',[(0,0,0),(.05,-.02,-.05),(.075,-.02,-.105)],.013,ink,rest);orb('Sun glove',(.080,-.022,-.130),.044,white,rest,ink=.006)
# Daytime: open window, blue sky, warm light.
objs=bpy.data.objects
for o in list(objs):
    if o.name.startswith(('Glazing','Star')) or o.name=='Moon':objs.remove(o)
for m,c in (('Night','6CC4F5'),):bpy.data.materials[m].node_tree.nodes['Emission'].inputs[0].default_value=rgb(c)
for n,e,c in (('Moonlight',48,'FFDFA0'),('Fill',28,'FFD2BE')):bpy.data.lights[n].energy,bpy.data.lights[n].color=e,rgb(c)[:3]
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.42,.29,.36,1);WIN=V((.98,1.35,2.2));solid('window',objs['Window frame'])
for x,z,r in ((.76,2.36,.055),(.83,2.38,.07),(.91,2.36,.05),(1.10,2.03,.05),(1.17,2.05,.065),(1.24,2.03,.045)):orb('Cloud',(x,1.488,z),(r,.004,r*.75),white)
for q in [wall,*wall.children_recursive]:q.hide_render=True
# The beach.
OUT=V((-20,0,0));beach=node('Beach',None,None,OUT)
box('Sky',(0,7,3),(16,.05,12),paint('Day sky','74CBF7'),beach);box('Sea',(0,6.6,.55),(16,.05,1.5),paint('Sea','2F9FD0'),beach);box('Foam line',(0,6.5,-.16),(16,.05,.14),white,beach)
sand=paint('Sand','FFDD9E',.9,.35);box('Sand',(0,2.4,-.05),(16,8.2,.1),sand,beach)
for x,z,r in ((-1.9,3.6,.34),(-1.5,3.75,.46),(-1.05,3.6,.32),(1.7,2.35,.30),(2.1,2.45,.40),(2.5,2.35,.28)):orb('Cloud',(x,6.8,z),(r,.05,r*.62),white,beach)
shade=node('Parasol',None,beach,(-1.05,2.6,0));tube('Pole',[(0,0,0),(0,0,2.0)],.025,white,shade,ink=.008)
n=16;verts=[V((0,0,2.32))]+[V((r*cos(2*pi*k/n),r*sin(2*pi*k/n),z)) for r,z in ((.42,2.20),(.78,1.86)) for k in range(n)]
top=geom('Canopy',verts,[(0,1+k,1+(k+1)%n) for k in range(n)]+[(1+k,17+k,17+(k+1)%n,1+(k+1)%n) for k in range(n)],paint('Coral','FF6F61'),shade,smooth=True,ink=.010);top.data.materials.append(white)
for k,f_ in enumerate(top.data.polygons):f_.material_index=2 if k%n//2%2 else 0
CLOCK=V((.40,.34,1.78));dial2=clock(OUT+CLOCK);dial2.scale=(1.25,)*3;tube('Clock post',[(0,.03,0),(0,.03,1.60)],.022,paint('Walnut','7A4634',.55),beach,(CLOCK.x,CLOCK.y,0),ink=.006)
for n_,at,aim,e,c in (('Beach key',(-.6,-1.8,2.7),(0,.1,1.4),70,'FFE2B8'),('Beach fill',(1.4,-1.5,1.7),(0,.2,1.3),30,'FFD0C0'),('Beach rim',(1.2,1.6,2.8),(0,.1,1.4),45,'FFF0B0')):area(n_,OUT+V(at),OUT+V(aim),e,.7,c)
# Pip: a head that can burn, a dot, the coat of sunscreen and shades.
head=pip.o['Pip | head'];m=pip.mount;skin_=[]
for k,burnt in ((0,'F0503F'),(1,'C93A35')):
    mat=head.data.materials[k]=head.data.materials[k].copy();e=mat.node_tree.nodes['Emission'].inputs[0];skin_.append((e,V(e.default_value[:3]),V(rgb(burnt)[:3])))
scorch=node('Scorch',None,m)
for x,z,w,h in ((.112,-.058,.044,.032),(-.112,-.058,.044,.032),(0,.028,.032,.018),(.03,-.130,.040,.016)):oval(x,z,w,h,paint('Scorch','D63A30'),scorch,.0014)
dot=node('Dot',None,m);oval(0,-.030,.028,.027,paint('Spared skin','FFC4B4'),dot,.0018);orb('Dab',on_head(0,-.029,.004),(.0135,.008,.0130),white,dot,ink=.0036)
blobs=[oval(x,z,w,h,paint('Wet cream','D3E6FA'),m,.0016+.00004*k) for k,(x,z,w,h) in enumerate(((.115,-.055,.042,.038),(-.115,-.055,.042,.038),(.080,-.108,.040,.034),(-.080,-.108,.040,.034),(0,-.120,.044,.036),(0,.020,.042,.034),(.078,.028,.042,.030),(-.078,.028,.042,.030),(.140,.005,.030,.040),(-.140,.005,.030,.040),(0,-.040,.040,.040),(.066,-.035,.036,.036),(-.066,-.035,.036,.036)))]
smears=[]
for x,z,w,h,n,thick in ((0,.040,.036,.0050,1.5,.0068),(.112,-.062,.030,.0085,1.5,.0078),(-.112,-.062,.030,.0085,1.5,.0078),(0,-.128,.036,.0055,1.5,.0070),(0,-.030,.011,.0030,.5,.0062)):
    c=on_head(x,z,.003);smears.append(tube('Smear',[on_head(x+w*(k/12-1),z+h*sin(n*pi*k/12),.003)-c for k in range(25)],thick,paint('Smear','E4F2FF'),m,c,ink=.0032))
shades=node('Shades',None,m)
for g in (-1,1):
    oval(.068*g,-.010,.050,.040,ink,shades,.012);oval(.068*g,-.010,.044,.034,paint('Lens','3A2A63'),shades,.0135);oval(.068*g-.016,.006,.012,.006,paint('Lens shine','B79BEA'),shades,.0150,.5)
    stroke([(.112*g,.002),(.145*g,.006),(.172*g,.008)],.0055,ink,shades,.008)
stroke([(-.022,-.002),(0,.004),(.022,-.002)],.0060,ink,shades,.012)
puffs=Bits(lambda k:tube('Heat',[(.013*sin(2*pi*i/11),0,-.052+.104*i/22) for i in range(23)],.0075,paint('Heat','FFF1DC'),ink=.0035),12)
for n_,o in dict(bottle=[spf],number=[flying,what],spoon=[spoon],plateL=[plates[0][0]],plateR=[plates[1][0]],sun=[sun],steam=puffs.all).items():solid(n_,*o)
for o in (jet,fill):solid('lotion',o)
OPEN=9*60
def minutes(q):return OPEN+15*ease((q-starts[59])/(starts[61]+.10-starts[59]))+120*ease((q-starts[70]-.08)/(starts[73]-.08-starts[70]-.08))
def park(f,**at):
    """Every prop is keyed on every frame: where it is, or out of sight."""
    for n_,o in dict(spf=spf,spoon=spoon,left=plates[0][0],right=plates[1][0]).items():key(o,f,*at.get(n_,(AWAY,Q())))
    for (_,b),size in zip(plates,at.get('sizes',(1.,1.))):key(b,f,scale=size)
    key(fifty,f,scale=at.get('pulse',1.));key(fill,f,scale=at.get('full',0.))
    for n_,o in (('jet',jet),('flying',flying),('what',what)):p,r,k=at.get(n_,(AWAY,Q(),0.));key(o,f,p,r,k)
def skin(f,burn,coat=0,spots=0,shaded=0):
    """burn reddens the whole head and shows the dot. spots is cream going on, coat is the streaks it leaves."""
    for e,pale,red in skin_:e.default_value=(*pale.lerp(red,burn),1) if burn<1 else (*red,1);e.keyframe_insert(data_path='default_value',frame=f)
    key(scorch,f,scale=float(burn>.55));key(dot,f,scale=float(burn==1));key(shades,f,scale=float(shaded))
    for k,o in enumerate(blobs):key(o,f,scale=ease(spots*len(blobs)*1.15-k))
    for k,o in enumerate(smears):key(o,f,scale=ease(coat*6-k))
def shine(f,q,at=AWAY,tilt=0,size=1.,mood_='grin',offer=0.,wilt=0.,arms=1.,smug=1.,cry=None):
    """The sun and everything on it."""
    key(sun,f,at,Q((0,1,0),tilt),size);key(rays,f,rotation=Q((0,1,0),.5*q),scale=1+.035*sin(9*q)*(1-wilt)-.10*wilt)
    for n_,parts in (('grin',grin),('sad',sad),('flat',flat)):
        for o in parts:key(o,f,scale=float(n_==mood_))
    for (lid,edge),b,g in zip(lids,brows,(-1,1)):
        for o in (lid,edge):key(o,f,scale=smug)
        key(b,f,front(.085*g,.122+.012*wilt+.007*sin(7*q)*(1-wilt),.006),Q((0,1,0),g*(-.24*smug+.50*wilt)))
    key(arm,f,rotation=Q((0,1,0),-.35+.45*offer),scale=arms);key(rest,f,scale=arms);key(stem,f,scale=1.,rotation=Q((0,1,0),.10*sin(6*q)*(1-wilt)));key(bloom,f,rotation=Q((0,1,0),-2.80*wilt))
    c=0 if cry is None else cry;key(tear,f,front(.092,-.012-.115*c,.012),scale=0. if cry is None else min(1,8*c))
def steam(f,t,at=V()):
    for k in range(int((t+1)*5)+1):
        age=t+1-k/5
        if 0<=age<1:g=1 if k%2 else -1;puffs.put(f,at+V((g*(.262+.045*(k//2%2)),.10,1.76+.26*age)),Q((0,1,0),.12*sin(9*age+k)),1.25*min(1,5*age,3.2*(1-age)))
def rubbing(p,f,t,gap=.012,speed=17,r=.024):
    for k,g in (('L',1),('R',-1)):p.hand(k,f,p.touch(g*(.105+r*cos(speed*t)),-.055+r*1.25*sin(speed*t+(g>0)),gap))
HOLD=Z*.0635;STAND,FRONT=V((.27,-.54,COUNTER+.0015)),V((.08,-.54,COUNTER+.0015));SKY=dict(more=V((-.80,5.2,3.15)),two=V((-.15,5.2,3.45)),there=V((-.80,5.2,3.15)))
def pose(j,t,u,f,q):
    p=pip;pts={};b=sin(2.1*q);tock=minutes(q);set_clock(dial,f,tock);set_clock(dial2,f,tock);outside=j in ('more','two','there');at=(OUT.x,OUT.y) if outside else (0,0)
    if j=='hook':
        w=sin(15*t);p_=p.stand(f,q,at,lean=.03);p.look(f,.03*b,.02,.05*sin(3*t));h=p.hand('L',f,(.215,-.25,1.500+.006*b));p.hand('R',f,(-.205+.020*w,-.31,1.495+.012*w))
        p.face(f,q,mouth='wobble',brow=.9,glance=(-.013,-.012),wide=1.08,blush=0,peel=1);skin(f,1);shine(f,q);steam(f,t);park(f,spf=(h+HOLD,Q((0,1,0),.05*sin(4*t))))
    elif j=='day':
        w=sin(17*t);p_=p.stand(f,q,at,lean=-.02);p.look(f,.06*b,-.05,.07*sin(5*t))
        for k,g in (('L',1),('R',-1)):p.hand(k,f,(g*.068,-.33,1.36+g*.035*w))
        p.face(f,q,eyes='happy',mouth='smile',brow=.2,blush=0,peel=1);skin(f,1);shine(f,q);steam(f,t);park(f,spf=(STAND,Q()))
    elif j=='sun':
        p_=p.stand(f,q,at);p.look(f);p.hand('L',f);p.hand('R',f);p.face(f,q,blush=0);skin(f,1);park(f);e=ease(t*4)
        shine(f,q,WIN+V((.02*sin(4*t),0,-.05*(1-e)+.015*sin(8*t))),.09*sin(5*t),smug=1.,offer=.5*e)
    elif j=='thanks':
        e=ease(t*4);p_=p.stand(f,q,at);turn=ease(t*5)*(1-ease((t-.55)*6));p.look(f,.50*turn,-.12*turn,.04);p.hand('L',f);p.hand('R',f)
        p.face(f,q,mouth='flat',brow=-.5 if t>.55 else .3,glance=(.012*turn,.006*turn),blush=0,peel=1);skin(f,1);park(f,spf=(FRONT,Q()))
        shine(f,q,WIN+V((-.03*e,0,.01*sin(9*t))),-.10*e+.03*sin(8*t),offer=e)
    elif j=='half':
        see=1 if t>starts[30]-starts[24] else -1;p_=p.stand(f,q,at,lean=.02);p.look(f,.14*see,.03,.04*see);grow=ease(t*5+.35)
        hl=p.hand('R',f,(-.205,-.27,1.51+.008*sin(6*t)));hr=p.hand('L',f,(.205,-.27,1.51-.008*sin(6*t)));p.face(f,q,mouth='flat',brow=.5,glance=(.014*see,-.008),blush=0,peel=1);skin(f,1);shine(f,q);steam(f,t)
        park(f,left=(hl+HOLD,Q()),right=(hr+HOLD,Q()),sizes=(.60*grow,1.15*(1+.04*sin(8*t))));pts['used'],pts['need']=hl,hr
    elif j=='less':
        drop=ease((t-(starts[34]-starts[33])+.03)*7);p_=p.stand(f,q,at,lean=.05);p.look(f,-.22,.16,-.05);h=p.hand('R',f,(-.10,-.40,1.465+.004*b));p.hand('L',f)
        p.face(f,q,mouth='oh' if drop>.5 else 'flat',brow=.9,glance=(-.008,-.013),wide=1+.12*drop,blush=0,peel=1);skin(f,1);shine(f,q)
        park(f,left=(h+HOLD,Q()),sizes=(.60*(1-.72*drop)+.10*sin(pi*span(t,.30,.46)),1.));pts['used']=h
    elif j=='number':
        p_=p.stand(f,q,at,lean=.04);p.look(f,.03*b,.20,.03*sin(3*t));c=V((0,-.46,1.38+.004*sin(5*t)));e=span(t,starts[37]-starts[35],starts[39]-starts[35])
        for k,g in (('L',1),('R',-1)):p.hand(k,f,c+V((g*.131,.0,.075)))
        p.face(f,q,mouth='smile',brow=.3,glance=(0,-.012),wide=1.08,blush=0,peel=1);skin(f,1);shine(f,q);park(f,spf=(c,Q((0,1,0),.05*sin(4*t))),pulse=1+.16*sin(pi*e))
    elif j=='isnt':
        p_=p.stand(f,q,at,lean=.03);p.look(f,.05*b,.02,.03*b);h=p.hand('L',f,(.215,-.25,1.45+.004*b));p.hand('R',f);a=h+HOLD+V((0,-.045,.074));z=p.on_face(0,.030,.055);go=ease((t-.05)/.72);end=ease((t-.90)*7)
        p.face(f,q,mouth='flat' if end<.5 else 'oh',brow=.8*end,glance=(.013*(1-go),.004+.008*go),wide=1+.10*end,blush=0,peel=1);skin(f,1);shine(f,q);steam(f,t)
        fly=a.lerp(z,go)+V((0,-.10,.10))*sin(pi*go);park(f,spf=(h+HOLD,Q()),flying=(fly,Q((0,1,0),-.25*sin(2*pi*go)),(1.3-.85*go)*(1-end)),what=(z+Z*.012,Q((0,1,0),.10*sin(9*t)),end*(1+.25*sin(pi*span(t,.95,1.2)))))
    elif j=='face':
        e=ease(t*5+.3);p_=p.stand(f,q,at,lean=.02);p.look(f,.07,.02,.05);h=p.hand('L',f,(.235,-.24,1.44-.10*(1-e)));tap=abs(sin(8*t));p.hand('R',f,p.touch(-.135,-.075,.004+.030*tap))
        p.face(f,q,mouth='smile',brow=.3,glance=(.013,.002),blush=1);skin(f,0);shine(f,q);park(f,spoon=(h+Z*(.210+.0705),UP@Q((1,0,0),.12*sin(5*t))))
    elif j=='spoon':
        p_=p.stand(f,q,at,lean=.05);p.look(f,-.02,.22,.03*b);c=V((-.010,-.44,1.335));amount=.30+.70*ease(t/1.40);on=t<1.40;nose=c+Z*.125;turn=Q((0,1,0),2.45+.03*sin(12*t)*on);axis=turn@Z
        p.hand('L',f,c+V((.2805,0,0)));base=nose-axis*NOZZLE;p.hand('R',f,base-axis*.0645);top=-.025+.049*amount
        p.face(f,q,mouth='oh' if on else 'smile',brow=.5,glance=(0,-.013),wide=1.12,blush=1);skin(f,0);shine(f,q)
        park(f,spf=(base,turn),spoon=(c,Q()),full=amount,jet=(c+Z*(top-.004),Q(),(1+.12*sin(30*t),1+.12*sin(30*t),.121-top)) if on else (AWAY,Q(),0.))
    elif j=='rub':
        go=ease(u*1.15);p_=p.stand(f,q,at,lean=.02);p.look(f,.10,.0,.06*sin(8*t));rubbing(p,f,t);p.face(f,q,eyes='happy',mouth='smile' if u<.5 else 'grin',blush=1-ease(u*3))
        skin(f,0,coat=go,spots=go);shine(f,q);park(f);pts['clock']=dial.location
    elif j=='out':
        e=ease(t*4);p_=p.stand(f,q,at,tilt=.02*b);p.look(f,.16*e,.0,.05*sin(4*t));p.hand('L',f,(.30,-.17,1.40+.03*e+.010*sin(9*t)));p.hand('R',f)
        p.face(f,q,mouth='smile',blush=0);skin(f,0,1,shaded=1);park(f,spf=(FRONT,Q()));shine(f,q,WIN+V((.02*sin(6*t),0,.030*abs(sin(8*t)))),.08*sin(6*t),offer=.5+.5*sin(9*t))
    elif j=='more':
        fade=ease(u*1.4);p_=p.stand(f,q,at,lean=.02);p.look(f,.0,.0,.06*sin(8*t));rubbing(p,f,t,.020);p.face(f,q,mouth='grin',blush=0)
        skin(f,0,coat=.15+.85*fade,spots=fade,shaded=1);shine(f,q,OUT+SKY[j],.06*sin(4*q),2.2,arms=0.);park(f)
    elif j=='two':
        p_=p.stand(f,q,at,lean=.02);p.look(f,.34,-.02,.05);p.hand('L',f);p.hand('R',f);p.face(f,q,mouth='oh',blush=0);skin(f,0,1,shaded=1);shine(f,q,OUT+SKY[j],.06*sin(4*q),2.2,arms=0.);park(f);pts['clock']=dial2.location.copy()
    elif j=='there':
        up=ease(t*5+.3);w=sin(9*t);p_=p.stand(f,q,at,tilt=.05*w,lean=-.02);p.look(f,.04,-.04,.08*w);h=p.hand('L',f,(.235,-.27,1.42+.03*w*up));p.hand('R',f,(-.31,-.16,1.62+.03*w));p.face(f,q,mouth='grin',blush=0);skin(f,0,1,shaded=1)
        shine(f,q,OUT+SKY[j],.05*sin(6*q),2.2,'flat',arms=0.);park(f,spf=(h+HOLD,Q((0,1,0),.04*w)))
    elif j=='covered':
        w=ease(t*4);p_=p.stand(f,q,at,lean=-.01);p.look(f,.13*sin(3.4*t),-.03,.08*sin(4*t))
        for k,g in (('L',1),('R',-1)):p.hand(k,f,(g*(.185+.010*sin(6*t)),-.27,1.43+.03*w))
        p.face(f,q,eyes='happy' if t>.35 else 'open',mouth='grin',blush=0);skin(f,0,1);shine(f,q);park(f)
        for n_,x,z in (('a',.165,.08),('b',-.165,.0),('c',.10,-.13)):pts[n_]=m.matrix_world@V((x,-.16,z))
    elif j=='hurt':
        t0,t1=starts[83]-starts[80],starts[85]-starts[80];d=ease((t-t0)*5);w=ease((t-t1)*3.2);p_=p.stand(f,q,at);p.look(f);p.hand('L',f);p.hand('R',f);p.face(f,q);skin(f,0,1);park(f)
        shine(f,q,WIN+V((.010*sin(3*t),0,-.035*d+.008*sin(5*t))),.07*sin(3*t)*(1-d)+.10*d,mood_='grin' if d<.35 else 'flat' if t<t1 else 'sad',offer=.5*(1-.6*d),wilt=w,smug=1-ease(d*2),cry=(t-t1-.10)/.95 if t>t1+.10 else None)
    else:
        up=ease(t/.22);w=sin(11*t)*up;p_=p.stand(f,q,at,lean=.02);p.look(f,.03,.02,.07*sin(5.5*t));p.hand('R',f,p.idle['R'].lerp(V((-.285+.035*w,-.20,1.60+.008*abs(w))),up));h=p.hand('L',f,(.215,-.27,1.36+.006*b))
        p.face(f,q,eyes='open' if t<.55 else 'happy',mouth='grin',blush=1.12,wide=1.05);skin(f,0);park(f,spf=(h+HOLD,Q((0,1,0),.05*w)));shine(f,q,WIN+Z*(-.03+.01*sin(3*t)),.10,mood_='sad',wilt=1.,smug=0.,offer=.2)
    puffs.done(f);return p_,pts
YEL,ICE,RED,PEACH='#ffe183','#8fe9e0','#ff7b7b','#ffb59e'
near=((.045,-1.86,1.70),(.045,0,1.630),54);face=((0,-1.55,1.70),(0,0,1.680),56);mid=((.02,-2.35,1.62),(.02,0,1.45),50);both=((-.28,-2.2,1.62),(.095,0,1.74),39);close=((.90,-.35,2.14),(.90,1.35,2.14),35)
o_=lambda e,a,l:(OUT+V(e),OUT+V(a),l)
shots=[(0,'hook','ONE TINY DOT',YEL,*near),(10,'day','ALL DONE?',YEL,*mid),(15,'sun','THE SUN SAYS',YEL,*close),(20,'thanks','THANK YOU!',YEL,*both),
 (24,'half','HALF AS MUCH',RED,(0,-1.86,1.72),(0,0,1.625),50),(33,'less','OR LESS',RED,(-.06,-1.42,1.86),(-.06,-.2,1.56),50),(35,'number','SPF 50',YEL,(0,-1.40,1.60),(0,-.46,1.475),48),(42,'isnt','NOT 50',RED,*near),
 (48,'face','TRY AGAIN',ICE,*near),(51,'spoon','1 FULL TEASPOON',ICE,(.02,-1.40,1.72),(.02,-.44,1.44),46),(57,'rub','15 MINUTES FIRST',ICE,(.35,-1.5,1.35),(.155,0,1.65),40),(62,'out','THEN GO OUT',PEACH,*both),
 (66,'more','PUT ON MORE',PEACH,*o_((.12,-2.0,1.66),(.12,0,1.63),41)),(70,'two','EVERY 2 HOURS',YEL,*o_((.30,-1.25,1.72),(.235,.2,1.72),37)),(73,'there','STILL OUT? MORE',YEL,*o_((0,-2.75,1.50),(0,0,1.60),45)),
 (77,'covered','COVERED',ICE,(0,-1.55,1.70),(0,0,1.665),51),(80,'hurt','SORRY, SUN',YEL,*close),(87,'follow','FOLLOW FOR MORE',PEACH,*both)]
shoot(shots,('hurt',lambda e,a,u:(e.lerp(V((.91,-.14,2.15)),ease(u*1.2-.2)),a.lerp(V((.91,1.35,2.16)),ease(u*1.2-.2)))),pose)
