import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
INK,WHITE,LETTER=paint('Face ink','0B0714'),paint('Face white','FFFFFF'),paint('Aubergine ink','2A1838');PAPER=paint('Label','FFF6E8');GOLD=paint('Gold','F3C27A',.3,.16);WATER=paint('Tap water','7FD0F5',.1,.45)
CREAM=paint('Thick cream','FFF3D4',.32,.50);LOTION=paint('Thin lotion','EBDCFF',.25,.45);R=.055  # Radius of a glove without its outline.
hop=lambda t,h=.03,d=.22:h*max(0,4*span(t,0,d)*(1-span(t,0,d)))
said=lambda k,q:q-starts[k]  # Seconds since a word began.
def cap(x,y,d=0.):
    """A point on a glove from a flat disc: the middle faces the way the skin is aimed, 1 is 77 degrees round."""
    r=(x*x+y*y)**.5;th=1.35*r;k=sin(th)/r if r else 0;return V((k*x,-cos(th),k*y))*(R+d)

# ---- Dry skin on each glove: red patches, cracks and flakes. Shape keys close them (Gone) or open them further (Deep).
def laid(name,make,mat,root,ink=0,body=0):
    v,faces=make(1.);o=geom(name,v,faces,mat,root,smooth=True);o.shape_key_add(name='Basis')
    for n,g in(('Gone',0.),('Deep',2.)):
        for a,b in zip(o.shape_key_add(name=n).data,make(g)[0]):a.co=b
    if body:o.modifiers.new('Body','SOLIDIFY').thickness=body
    return inked(o,ink) if ink else o
def ribbons(lines,lift):
    """lines: (points, half width). Domed, and thinner at both ends."""
    def make(g):
        v,f=[],[]
        for pts,w in lines:
            c=[cap(x,y,lift-.0040*(g==0)) for x,y in pts];k0=len(v);n=len(c)
            for i,p in enumerate(c):
                run=(c[min(n-1,i+1)]-c[max(0,i-1)]).normalized();out=p.normalized();r=w*(.55+.45*sin(pi*i/(n-1)))*(g if g<1 else 1+.75*(g-1));s=run.cross(out).normalized()*r;v+=[p+s,p+out*.0006,p-s]
            f+=[(k0+3*i+j,k0+3*i+j+1,k0+3*i+j+4,k0+3*i+j+3) for i in range(n-1) for j in(0,1)]
        return v,f
    return make
def blots(spots,grow,lift):
    def make(g):
        v,f=[],[];size=grow*(.03 if g==0 else 1+.16*(g-1))
        for x,y,rx,ry,seed in spots:
            r=random.Random(seed);n=30;ph=[r.uniform(0,6) for _ in range(3)];k=len(v);v.append(cap(x,y,lift-.004*(g==0)))
            for ring in(.25,.5,.75,1):
                for j in range(n):t=2*pi*j/n;w=size*ring*(1+.09*sin(3*t+ph[0])+.07*sin(5*t+ph[1])+.04*sin(9*t+ph[2]));v.append(cap(x+rx*w*cos(t),y+ry*w*sin(t),lift-.004*(g==0)))
            f+=[(k,k+1+j,k+1+(j+1)%n) for j in range(n)]+[(k+1+i*n+j,k+1+(i+1)*n+j,k+1+(i+1)*n+(j+1)%n,k+1+i*n+(j+1)%n) for i in range(3) for j in range(n)]
        return v,f
    return make
def curls(spots):
    """Flakes held on by one edge."""
    def make(g):
        v,f=[],[];s=max(.03,min(1.2,g))
        for x,y,size,turn,seed in spots:
            r=random.Random(seed);k=len(v);edge=[r.uniform(.75,1.2) for _ in range(5)]
            for i in range(5):
                for j in range(4):a,b=size*s*(i/2-1)*(1-.13*j),size*s*edge[i]*(j/2-.4);v.append(cap(x+a*cos(turn)-b*sin(turn),y+a*sin(turn)+b*cos(turn),.0012+.0085*s*(j/3)**2-.004*(g==0)))
            f+=[(k+4*i+j,k+4*i+j+1,k+4*i+j+5,k+4*i+j+4) for i in range(4) for j in range(3)]
        return v,f
    return make
SORE,SORE2,CRACK,CHIP=paint('Sore edge','FFD2CB'),paint('Sore','FFA39D'),paint('Hand crack','7D3B42'),paint('Hand flake','FFF1DF')
SPOTS=[(-.36,.30,.42,.31,1),(.30,.42,.32,.36,3),(-.56,-.34,.29,.35,4),(.06,-.24,.36,.30,5),(.62,-.04,.24,.36,6)];HEALS=(0,1,1,2,2)
def network(side):
    """Patches of dry skin, cracked like dried mud. They heal in three groups, one after another."""
    rng=random.Random(5+side);out=[([],[],[]) for _ in range(3)];a=.165;corner={};seen=set()
    def at(x,y):
        k=(round(x/a*2),round(y/a*1.2));return corner.setdefault(k,(x+rng.uniform(-.045,.045),y+rng.uniform(-.045,.045)))
    for s_,g in zip(SPOTS,HEALS):out[g][0].append((side*s_[0],*s_[1:]))
    for i in range(-5,6):
        for j in range(-5,6):
            cx,cy=a*3**.5*(i+.5*(j%2)),a*1.5*j;ring=[at(cx+a*sin(pi*k/3),cy+a*cos(pi*k/3)) for k in range(6)]
            for p,q in zip(ring,ring[1:]+ring[:1]):
                m=((p[0]+q[0])/2,(p[1]+q[1])/2);e=tuple(sorted((p,q)))
                if e in seen or m[0]**2+m[1]**2>1.1:continue
                seen.add(e);near=[(((side*m[0]-x)/rx)**2+((m[1]-y)/ry)**2,g) for (x,y,rx,ry,_),g in zip(SPOTS,HEALS)];d,g=min(near)
                if d>1.02:continue
                n=V((p[1]-q[1],q[0]-p[0]));w=[rng.uniform(-.13,.13) if 0<k<4 else 0 for k in range(5)];out[g][1].append(([(p[0]+(q[0]-p[0])*k/4+n.x*w[k],p[1]+(q[1]-p[1])*k/4+n.y*w[k]) for k in range(5)],rng.uniform(.0010,.0017)+.0010*(rng.random()<.42)))
                if rng.random()<.26:out[g][2].append((m[0]+rng.uniform(-.03,.03),m[1]+.05,rng.uniform(.058,.088),rng.uniform(-.9,.9),rng.random()))
    return out
hide,stages,wets={},{},{}
for k,side in(('L',1),('R',-1)):
    root=hide[k]=node('Hand skin '+k,None,pip.o['Grip.'+k]);stages[k]=[]
    for g,(spots,cracks,chips) in enumerate(network(side)):
        stages[k].append([laid('Sore edge',blots(spots,1.,.0006+.00005*g),SORE,root),laid('Sore patch',blots(spots,.64,.0011+.00005*g),SORE2,root),laid('Cracks',ribbons(cracks,.0019),CRACK,root),laid('Hand flakes',curls(chips),CHIP,root,.0011,.0005)])
    r=random.Random(9+side);wets[k]=[]
    for n,(x,y,z) in enumerate(((.30,.34,.0088),(-.34,-.06,.0080),(.14,-.36,.0092),(-.20,.52,.0066),(.60,-.10,.0072),(-.56,-.48,.0066),(-.68,.20,.0070),(.02,.10,.0060),(.44,-.62,.0074),(-.10,-.70,.0070),(.52,.60,.0060),(-.06,.84,.0062))):o=bead(root,cap(side*x,y,.0012),z);wets[k].append((o,o.location.copy()))
def slide(o,f,name,v):k=o.data.shape_keys.key_blocks[name];k.value=v;k.keyframe_insert(data_path='value',frame=f)
def skin_on(f,k,dry=1.,deep=0.,wet=0.,peel=1.,toward=None,yaw=0.,pitch=0.,roll=0.,run=0.):
    """dry runs 1 to 0 as the cracks close, wet is the share of the beads that show. The marks face the camera, turned by yaw, pitch and roll."""
    bpy.context.view_layer.update();g=pip.o['Grip.'+k].matrix_world;d=V(toward) if toward else cam.location-g.translation
    key(hide[k],f,rotation=g.to_quaternion().inverted()@(-d).to_track_quat('Y','Z')@Q(Z,yaw)@Q((1,0,0),pitch)@Q((0,1,0),roll))
    for n,parts in enumerate(stages[k]):
        gone=1-ease(span(dry*3,n,n+1))
        for o in parts:g=max(gone,1-peel) if o is parts[-1] else gone;slide(o,f,'Gone',g);slide(o,f,'Deep',deep*(1-g));key(o,f,scale=float(g<.97))
    for n,(o,at) in enumerate(wets[k]):s=ease(wet*12-n);key(o,f,at+V((0,0,-run*(n%3==0)*.012)),scale=s)

# ---- Cream: a peak with a swirl, spread over the glove by its shape key. Out of the glove along +Z.
def lick(rb,h,turns=2.4,bend=.10,n=36,m=26):
    """Rings of a soft swirl from the rim to its tip."""
    out=[]
    for i in range(m+1):
        s=i/m;w=rb*max(.012,(1-s)**.72);off=.20*w*min(1,6*s)
        out.append([V((w*cos(t)+off*cos(2*pi*turns*s)+bend*h*s**3,w*sin(t)+off*sin(2*pi*turns*s),h*s)) for t in [2*pi*j/n for j in range(n)]])
    return out
def mound(name,root,rb,h,base=0.,spread=False):
    rings=lick(rb,h);n=len(rings[0]);m=len(rings)-1;low=(R*R-rb*rb)**.5-.003 if spread else base
    v=[p+Z*(low+(R-low)*min(1,3*i/m) if spread else low) for i,ring in enumerate(rings) for p in ring]
    o=geom(name,v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m) for j in range(n)]+[tuple(range(m*n,m*n+n))],CREAM,root,smooth=True)
    if spread:
        o.shape_key_add(name='Basis')
        for name,lift in(('Spread',.0050),('Gone',-.0050)):
            for k,q in enumerate(o.shape_key_add(name=name).data):
                i,j=divmod(k,n);s=i/m;t=2*pi*j/n;th=(1.18 if lift>0 else .16)*(1-s)*(1+.10*sin(3*t+1)+.06*sin(5*t));d=lift*min(1,5*s)+(.0016*sin(17*th+2*t)*min(1,6*s) if lift>0 else 0)-.002*(i==0);q.co=V((sin(th)*cos(t),sin(th)*sin(t),cos(th)))*(R+d)
    return inked(o,.0028)
blob={}
for k in 'LR':blob[k]=node('Dollop '+k,None,pip.o['Grip.'+k]);blob[k]['mesh']=mound('Dollop',blob[k],.034,.046,spread=True).name
def cream_on(f,k,on=0.,spread=0.,gone=0.,toward=(0,0,1),tall=1.):
    bpy.context.view_layer.update();o=blob[k];g=pip.o['Grip.'+k].matrix_world.to_quaternion();key(o,f,rotation=g.inverted()@V(toward).to_track_quat('Z','Y'),scale=(on,on,on*tall));q=bpy.data.objects[o['mesh']];slide(q,f,'Spread',spread*(1-gone));slide(q,f,'Gone',gone)

# ---- Lotion: pump bottles, runny streaks and drops.
def wrapped(words_,z,size,r,root,color,up=False):
    t=text(words_,(0,0,0),size,color,depth=0);bpy.context.view_layer.update();flat=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(t)
    for v in flat.vertices:x,y=(-v.co.y,v.co.x) if up else v.co[:2];a=x/r;v.co=(r*sin(a),-r*cos(a),z+y)
    node(words_,flat,root)
def pump(name,hue):
    o=node(name);lathe('Bottle body',[(.024,0),(.028,.004),(.028,.098),(.022,.112),(.012,.118),(.012,.124)],paint('Pump '+hue,hue,.35,.22),o,ink=.0032);lathe('Collar',[(.0145,.118),(.0145,.134),(.009,.137)],WHITE,o,ink=.0024)
    wrapped('LOTION',.051,.0195,.0284,o,WHITE,True);h=node('Pump head',None,o,(0,0,.137));lathe('Stem',[(.0045,-.012),(.0045,.020)],WHITE,h,ink=.0016)
    lathe('Button',[(.0125,.018),(.0145,.021),(.0145,.030),(.011,.034)],WHITE,h,ink=.0024);tube('Nozzle',[(0,0,.026),(0,-.052,.026),(0,-.060,.018)],.0052,WHITE,h,ink=.0022);o['head']=h.name;return solid(name,o)
PUMPS=[pump(f'pump{k}',h) for k,h in enumerate(('E2557B','2FB8A6','7C5BD0','F08A3C','3E8FE0'))];ROW=[(-.128,-.505),(-.064,-.515),(0,-.510),(.064,-.515),(.128,-.505)];TOP=.171;DOWN=.014
def nozzle(at,yaw,scale=1.,press=0.):return V(at)+(Q(Z,yaw)@V((0,-.062,.137+.012))-Z*DOWN*press)*scale
def pump_at(f,o,at=AWAY,yaw=.7,press=0.,scale=1.,rot=None):key(o,f,at,rot or Q(),scale);key(bpy.data.objects[o['head']],f,V((0,0,.137-DOWN*press)),Q(Z,yaw))
tears=Bits(lambda k:lathe('Lotion drop',[(.0062*sin(a)*abs(cos(a/2))**.7+.0002,.002-.0085*cos(a)) for a in [pi*i/14 for i in range(15)]],LOTION,None,ink=.0016,n=18),34)
puddle=lathe('Puddle',[(1.,0),(1.,.10),(.90,.20),(.5,.26),(.02,.28)],LOTION,None,ink=.0);puddle.data.materials.append(outline());m=puddle.modifiers.new('Outline','SOLIDIFY');m.thickness,m.offset,m.use_flip_normals,m.material_offset,m.material_offset_rim=.055,1,True,1,1
STEPS=8
def streaks():
    """Runny lotion over the top of a glove and down the front, longer with each shape key. Straight up is +Z."""
    rows=((-.95,.72,.0050),(-.42,1.0,.0072),(.10,.86,.0056),(.62,1.0,.0066),(1.15,.66,.0048));n,m=26,8
    def make(L):
        v,f=[],[]
        for a,reach,w in rows:
            k0=len(v)
            for i in range(n+1):
                s=i/n;th=.05+2.30*reach*L*s;az=a+.10*sin(4*th+a*5);c=V((sin(th)*sin(az),-sin(th)*cos(az),cos(th)));side=V((cos(az),sin(az),0));tip=(1-max(0,(s-.93)/.07)**2)**.5 if s<1 else .02
                r=w*(1.25-.55*s+.75*exp(-((s-.95)/.07)**2)*min(1,3*L))*tip*min(1,.25+4*L)
                for j in range(m):t=2*pi*j/m;v.append(c*(R+.0010+r*.62*sin(t))+side*r*cos(t))
            f+=[(k0+i*m+j,k0+i*m+(j+1)%m,k0+(i+1)*m+(j+1)%m,k0+(i+1)*m+j) for i in range(n) for j in range(m)]
        return v,f
    v,f=make(0);o=geom('Runny lotion',v,f,LOTION,None,smooth=True);o.shape_key_add(name='Basis')
    for s in range(1,STEPS+1):
        for a,b in zip(o.shape_key_add(name=str(s)).data,make(s/STEPS)[0]):a.co=b
    return inked(o,.0018)
runny=streaks()
def run_at(f,at=AWAY,L=0.):
    key(runny,f,at,scale=float(L>0));x=L*STEPS
    for s in range(1,STEPS+1):slide(runny,f,str(s),max(0,1-abs(x-s)))

# ---- Tubs of cream and ointment.
def pot(name,glass,label,size,fill):
    o=node(name);lathe('Pot',[(.058,0),(.066,.006),(.066,.066),(.061,.074)],glass,o,ink=.0038);lathe('Pot label',[(.0666,.014),(.0666,.058)],PAPER,o);wrapped(label,.036,size,.0672,o,LETTER);lathe('Pot fill',[(.057,.070),(.055,.077),(.030,.080),(.002,.081)],fill,o,ink=.0026);return solid(name,o)
tub=pot('creamtub',paint('Cream jar','FFA27E',.22,.16),'CREAM',.0330,CREAM);balm=pot('ointment',paint('Ointment jar','6FC7B8',.22,.16),'OINTMENT',.0220,paint('Ointment fill','FFF3C4',.12,.5))
peak=node('Peak',None,tub,(0,0,.076));solid('creamtub',mound('Cream peak',peak,.047,.062));dab=node('Ointment peak',None,balm,(0,0,.076));o=lathe('Ointment dab',[(.044,0),(.043,.010),(.034,.019),(.020,.024),(.003,.026)],paint('Ointment fill','FFF3C4'),dab,ink=.0026);solid('ointment',o)

# ---- A tap over a bowl, and a hand towel.
SINK=V((0,-.500,COUNTER));PIPE=.185;tap=node('Tap');SPOUT=V((0,.02,.335))
solid('tap',tube('Tap pipe',[(PIPE,.02,0),(PIPE,.02,.31)]+[(PIPE/2+PIPE/2*cos(pi*k/16),.02,.345+.065*sin(pi*k/16)) for k in range(17)]+[(0,.02,.335)],.018,GOLD,tap,ink=.0035),lathe('Tap foot',[(.038,0),(.038,.016),(.025,.024)],GOLD,tap,(PIPE,.02,0),ink=.0035),lathe('Tap lip',[(.025,0),(.025,.020)],GOLD,tap,SPOUT-Z*.008,ink=.003))
solid('bowl',lathe('Bowl',[(.066,.001),(.100,.026),(.132,.080),(.124,.080),(.092,.032),(.054,.012)],paint('Porcelain','FFF1E6',.25,.2),tap,ink=.004))
def stream():
    n=24;rows=((1,0),(.86,.33),(1.08,.66),(1,1));return geom('Stream',[(a*cos(2*pi*k/n),sin(2*pi*k/n),z) for a,z in rows for k in range(n)],[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(3) for k in range(n)]+[tuple(range(n))[::-1],tuple(range(3*n,4*n))],WATER,smooth=True)
streams=[stream() for _ in range(3)]
PAT=V((-.90,-.16,.40)).normalized();PATQ=PAT.to_track_quat('Z','Y')@Q(Z,.42)
def towel_():
    """A square hand towel pressed on one side of a glove. The glove is at the origin, the towel is on +Z and its loose edge hangs down."""
    n,m=72,18;v=[];down=PATQ.inverted()@V((0,0,-1));hold=1.02
    for lift in(0,.010):
        for i in range(m+1):
            for j in range(n):
                t=2*pi*j/n;c=max(abs(cos(t)),abs(sin(t)));s=.098/c*i/m;th=min(s/R,hold);out=V((cos(t),sin(t),0));over=max(0,s-hold*R);p=(out*sin(th)+Z*cos(th))*(R+.0050+lift);fall=(out*.9-Z*.30+down*1.1*max(0,out.dot(down)+.25)).normalized()
                v.append(p+fall*over+out*.0045*sin(8*t)*min(1,over/.03))
    a=(m+1)*n;f=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(m) for j in range(n)];f+=[tuple(a+x for x in q[::-1]) for q in f]+[(m*n+j,a+m*n+j,a+m*n+(j+1)%n,m*n+(j+1)%n) for j in range(n)]
    o=geom('Towel',v,f,paint('Towel lilac','B79BEA',.9,.25),None,smooth=True);o.data.materials.append(paint('Cotton','FFE9DC'))
    for k,p in enumerate(o.data.polygons):p.material_index=int(k<2*m*n and (k%(m*n))//n in(13,15))
    return solid('towel',inked(o,.0040))
towel=towel_()
def splash(f,t,at,rate=44,seed=2,life=.42,fast=1.,wide=.10):
    r=random.Random(seed)
    for k in range(int((t+life)*rate)+1):
        a=r.uniform(0,2*pi);v=V((cos(a)*r.uniform(.3,.9),-r.uniform(.25,.7),r.uniform(.2,1.2)))*fast;o=at+V((cos(a)*wide,-.02,r.uniform(-.03,.05)));age=t-(k/rate-life)
        if 0<=age<life and (p:=clear(falling(o,v,age),.016)) and p.z>COUNTER+.12:drips.put(f,p,scale=1.3*min(1,(life-age)*7))
def shed(f,t,rate,floor=COUNTER+.02,seed=5,size=.62):
    """Flakes that keep coming off both gloves, already falling at t=0."""
    for n in range(int((t+.8)*rate)+1):
        age=t-(n/rate-.8);r=random.Random(31*n+seed);k='LR'[n%2]
        if 0<=age<.8:
            p=falling(pip.o['Grip.'+k].matrix_world.translation+V((r.uniform(-.045,.045),-R-.012,r.uniform(-.045,.01))),V((r.uniform(-.12,.12),-.20,.10)),age,7)
            flakes.put(f,p if p.z>floor else None,Q((1,r.uniform(-1,1),.3),5*age+n),size*min(1,(.8-age)*6))
class Now:
    """What this frame uses. Everything left out is parked."""
    def __init__(self,f):self.f=f;self.k={}
    def set(self,**k):self.k.update(k)
    def done(self):
        f,g=self.f,self.k.get
        for n,o in enumerate(PUMPS):pump_at(f,o,**g('pumps',{}).get(n,{}))
        for n,o in dict(tub=tub,balm=balm,towel=towel).items():key(o,f,*g(n,(AWAY,Q(),1.)))
        key(peak,f,rotation=Q(Z,g('turn',0.)),scale=g('peak',(1.,1.,1.)));key(tap,f,SINK if g('tap') else AWAY);key(puddle,f,*g('puddle',(AWAY,Q(),0.)))
        for n,o in enumerate(streams):at,w,d,h=(g('water',())+((AWAY,1.,1.,1.),)*3)[n];key(o,f,V(at),scale=(w,d,h))
        run_at(f,*g('run',()));tears.done(f)
        for k in 'LR':skin_on(f,k,**{**g('skin',{}),**g('skin'+k,{})});cream_on(f,k,**g('cream'+k,{}))
FLOOR=COUNTER+.001;OUT=.0615  # Radius of a glove with its outline.
def held(f,q,L,R_,sway=.004,out=.60,drop=.25):
    """Both palms, never quite still."""
    for k,g,at in(('L',1,V(L)),('R',-1,V(R_))):pip.hand(k,f,at+V((sway*sin(5.1*q+g),sway*.6*sin(4.3*q-g),sway*sin(6.3*q+2*g))),elbow=(g*out,-.06,at.z-drop))
def polar(a,out=0.):return V((cos(a),-out,sin(a))).normalized()
def rubbing(f,q,c,rate=2.3,reach=.62,gap=.004,out=.30):
    """His right glove works round the left one and back. Returns the direction from left to right."""
    w=2*pi*rate*q;d=polar(pi-.25+reach*sin(w),out*cos(w));half=d*(R+.0075+gap/2);c=V(c)+V((.010*sin(w*.5),0,.008*cos(w)));got=[pip.hand('L',f,c-half,elbow=(.62,-.06,c.z-.25)),pip.hand('R',f,c+half,elbow=(-.62,-.06,c.z-.22))];return d,w
def washing(f,t,q,n,c=None):
    """Two gloves side by side in the stream, one sliding over the other."""
    w=2*pi*2.7*q;x,y=SINK.x,SINK.y+SPOUT.y;z=COUNTER+.198;s=.020*sin(w)
    for k,g in(('L',1),('R',-1)):pip.hand(k,f,(x+g*.0640,y-.006+.016*g*sin(w),z+g*s),elbow=(g*.58,-.04,1.16))
    top=z+.036+.006*sin(2*w);pulse=1+.10*sin(40*t);spout=SPOUT.z+COUNTER-.006
    n.set(tap=1,water=((V((x,y,top)),.0165*pulse,.0150,spout-top),(V((x-.010,y-.034,COUNTER+.022)),.021*(2-pulse),.012,z-.030-COUNTER-.022),(V((x+.014,y-.030,COUNTER+.022)),.013*pulse,.010,z-.036-COUNTER-.022)))
    splash(f,t,V((x,y-.070,z+.015)),40,5,.36,.72,.070)
show(wall,1,False)
def pose(j,t,u,f,q):
    p=pip;pts={};b=sin(2.1*q);n=Now(f);stand=lambda lean=.02,**k:p.stand(f,q,lean=lean,**k);minutes=8*60+10+q/2
    if q>=starts[28]:minutes+=38*ease((q-starts[28]-.10)/1.25)
    set_clock(dial,f,minutes);turn=lambda a=1.:dict(yaw=.16*a*sin(4.2*q),pitch=.10*a*sin(3.3*q+1),roll=.14*a*sin(3.7*q));idle=lambda:(p.hand('L',f),p.hand('R',f))
    if j in('hook','heal'):
        well=j=='heal';m=stand(.08,low=.362);p.look(f,.05*sin(3*t),-.02,.05*sin(4*t+.5));x=.108+.004*sin(3*t)
        held(f,q,(x,-.50,1.202+(.010*max(0,sin(9*t)) if well else .003*sin(31*t))),(-x,-.50,1.202+(.010*max(0,sin(9*t+pi)) if well else .003*sin(31*t+1))),.003,.42,.42);wave=dict(yaw=.24*sin(5*t+.3),pitch=.08*sin(4*t),roll=.20*sin(4.4*t))
        if well:
            n.set(skin=dict(dry=0),tub=(V((0,-.52,FLOOR)),Q(Z,.05*sin(4*t)),1.),turn=.2*t);p.face(f,q,eyes='happy' if t>.20 else 'open',mouth='smile' if t<.30 else 'grin',blush=1.1)
            for k,g,s in(('a',.122,.034),('b',-.128,.040),('c',.066,-.030),('d',-.075,-.028)):pts[k]=V((g,-.56,1.235+s))
        else:
            n.set(skin=wave,pumps={k:dict(at=V((x,y,FLOOR)),yaw=.75*(-1 if k<2 else 1),press=0,rot=Q(Z,.03*sin(5*q+k)),scale=.90) for k,(x,y) in enumerate(ROW)});p.face(f,q,mouth='wobble',brow=1,glance=(.006*sin(5*t),-.010),wide=1.06,blush=0);shed(f,t,9,1.148)
    elif j=='five':
        T=.21;s=(t-.06)/T;i=max(0,min(4,round(s)));a=max(0,min(4,s));lo=min(3,int(a));e=ease(a-lo);xs=[x for x,_ in ROW];x=xs[lo]+(xs[lo+1]-xs[lo])*e;press=max(0,1-abs(s-i)/.26);done=ease((s-4.15)/1.2)
        m=stand(.10,low=.40);p.look(f,-.22+.40*a/4,.14,.05*sin(6*t));up=.040*abs(sin(pi*min(4,max(-.5,s))));p.hand('R',f,(x-.24*done,-.510,FLOOR+TOP-DOWN*press+OUT+.003+up+.015*done+.004*sin(7*t)),elbow=(-.50,-.12,1.30));p.hand('L',f,(.218,-.40,1.300+.006*sin(6*t)),elbow=(.62,-.05,1.05))
        n.set(skin=turn(),pumps={k:dict(at=V((*ROW[k],FLOOR)),yaw=.35,press=press if k==i else 0) for k in range(5)});p.face(f,q,mouth='flat' if t<.7 else 'sad',brow=.8,glance=(-.012+.024*a/4,-.014),blush=0,wide=1.04);pts['count']=V((-.195,0,1.265))
        for k in range(5):
            for c in range(3):
                age=t-(.06+T*k)-.035*c
                if 0<=age<.35 and (q_:=falling(nozzle((*ROW[k],FLOOR),.35,press=1),V((.10+.05*c,-.42-.05*c,.10)),age)).z>COUNTER+.012:tears.put(f,q_,Q(),1.15-.15*c)
    elif j=='still':
        w=ease(span(t,.32,.52));m=stand(.02);p.look(f,-.34+.68*w,.12,-.08+.16*w);held(f,q,(.155,-.34,1.405+.030*w),(-.155,-.34,1.435-.030*w),.006);n.set(skin=dict(yaw=.35*sin(7*t),pitch=.12*sin(5*t),roll=.2*sin(6*t)));p.face(f,q,mouth='sad' if t<.45 else 'oh',brow=1,glance=(-.014+.028*w,-.012),wide=1.08,blush=0);shed(f,t,12)
    elif j in('crack','dryout','helps'):  # The same close view each time: cracked, drying out, healing.
        m=stand(.02,low=.135);p.look(f,.10+.03*sin(3*t),.10,.05*sin(3*t));p.hand('L',f,(.028+.004*sin(4*t),-.380,1.420+.004*sin(5*t)),elbow=(.52,-.02,1.12));p.hand('R',f);swing=dict(yaw=.16*sin(4*t),pitch=.06*sin(3*t),roll=.10*sin(3.6*t))
        if j=='crack':n.set(skin=dict(swing,deep=.10));p.face(f,q,mouth='sad',brow=1,glance=(.002,-.012),wide=1.06,blush=0);shed(f,t,9)
        elif j=='dryout':
            e=ease(t/1.0);n.set(skin=dict(swing,dry=1,deep=1.0*e,wet=1-ease(t/.62)));p.face(f,q,mouth='sad' if t<.6 else 'wobble',brow=1,glance=(.002,-.012),wide=1.0+.12*e,blush=0);c=pip.o['Grip.L'].matrix_world.translation
            for k in range(18):  # The water leaves.
                a=t/.9-k/20;r=random.Random(k)
                if 0<a<1:drips.put(f,c+V(((1 if k%2 else -1)*(r.uniform(.045,.075)+.030*a)+.006*sin(9*a+k),-R-.010,-.040+.013*(k%5)+.10*a)),scale=.90*min(1,6*a)*(1-a)**.6)
        else:n.set(skin=dict(swing,dry=.70*(1-ease((t-.04)/.74))));p.face(f,q,mouth='smile',brow=.2,glance=(.002,-.012),wide=1.04,blush=.6)
    elif j=='lotion':
        beat=(t-.05)/.62;press=max(0,sin(pi*min(1,(beat%1)*1.35)))**.7 if beat>0 and beat<2 else 0;m=stand(.08,low=.37);p.look(f,.10,.20,.05*sin(3*t));S=1.20;at=V((-.060,-.545,FLOOR));tip=nozzle(at,pi/2,S,press);p.hand('R',f,(at.x-.004,at.y,at.z+(TOP-DOWN*press)*S+OUT+.003),elbow=(-.54,-.10,1.36))
        g=p.hand('L',f,(at.x+.103,-.545,COUNTER+.092+.003*sin(5*t)),elbow=(.60,-.04,1.22));L=.10+.90*ease((t+.10)/1.15);n.set(pumps={1:dict(at=at,yaw=pi/2,press=press,scale=S)},run=(g,L),puddle=(V((g.x+.010,g.y-.045,COUNTER+.0005)),Q(),(.030+.045*ease((t-.35)/1.1),.020+.024*ease((t-.35)/1.1),.012)),skinL=dict(deep=.1,pitch=.05*sin(4*t),yaw=.10*sin(3*t)))
        top=g.z+.047
        for k in range(24):  # Thin and fast out of the nozzle.
            age=t+.30-.055*k;z=tip.z-.006-.35*age-4.9*age*age
            if age>=0 and z>top and (((age and t-age)-.05)/.62%1)<.8:tears.put(f,V((tip.x+.002*sin(9*k),tip.y,z)),Q(),1.05)
        for k in range(12):  # And off the bottom of his hand.
            age=t-.42-.10*k;x=(-.42,.62)[k%2]
            if 0<=age and (z:=g.z-.040-4.9*age*age)>COUNTER+.006:tears.put(f,V((g.x+.040*sin(x),g.y-.040*cos(x)-.012,z)),Q(),1.2)
        p.face(f,q,mouth='flat' if t<.8 else 'sad',brow=.8,glance=(.008,-.018),blush=0)
    elif j=='thick':
        m=stand(.02);p.look(f);S=1.12;p.hand('L',f,(.36,.02,.98));p.hand('R',f,(-.36,.02,.98));at=V((-.100,-.60,FLOOR));tip=nozzle(at,1.2,S);n.set(pumps={1:dict(at=at,yaw=1.2,scale=S,press=.35+.35*sin(7*t))},puddle=(V((tip.x-.002,tip.y-.004,COUNTER+.0005)),Q(),(.020+.012*u,.014+.008*u,.010)))
        for k in range(14):
            age=t+.35-.12*k;z=tip.z-.008-.10*age-3.2*age*age
            if age>=0 and z>COUNTER+.008:tears.put(f,V((tip.x,tip.y,z)),Q(),1.15)
        grow=ease((t+.42)/.95);n.set(tub=(V((.078,-.60,FLOOR)),Q(),1.),turn=5.2*grow-3.0+.10*sin(4*t),peak=(.70+.30*grow,.70+.30*grow,.30+.78*grow+.05*sin(9*t)*(1-u)));p.face(f,q);pts.update(thin=V((-.086,-.60,COUNTER+.228)),thick=V((.072,-.60,COUNTER+.172)))
    elif j=='more':
        m=stand(.05,low=.375);a=ease((t-.10)/.4);p.look(f,-.20+.34*a,.16,.05*sin(3*t));held(f,q,(.262,-.375,COUNTER+.075),(-.262,-.375,COUNTER+.075),.006,.64,-.18)
        n.set(pumps={1:dict(at=V((-.150,-.60,FLOOR+hop(t-.02,.02))),yaw=.6,scale=1.02)},tub=(V((.010,-.60,FLOOR+hop(t-.42,.03))),Q(Z,.04*sin(4*t)),1.),balm=(V((.158,-.60,FLOOR+hop(t-.42,.03))),Q(Z,.04*sin(4*t+1)),1.),turn=.3*t);p.face(f,q,mouth='flat' if t<.5 else 'smile',brow=.3,glance=(-.012+.020*a,-.014),blush=.6)
        pts.update(one=V((-.150,-.60,COUNTER+.215)),two=V((.010,-.60,COUNTER+.185)),three=V((.158,-.60,COUNTER+.185)))
    elif j=='timing':
        e=ease(t/.55);m=stand(.02);p.look(f,.34*e,-.22*e,.06*sin(3*t));held(f,q,(.150,-.31,1.470),(-.150,-.31,1.470),.006);n.set(skin=dict(turn(),wet=.95-.35*u));p.face(f,q,mouth='flat' if t<.7 else 'oh',brow=.7,glance=(.014*e,.012*e),wide=1.06,blush=0)
        for k in range(16):  # Drips off both hands.
            age=t+.3-.12*k;g=pip.o['Grip.'+'LR'[k%2]].matrix_world.translation
            if 0<=age<.42:drips.put(f,clear(g+V((.02*sin(5*k),-.02,-R-.020-4.9*age*age)),.012),scale=.8*min(1,(.42-age)*8))
    elif j in('wash','wash1','wash2'):
        m=stand(.09,low=.345);p.look(f,.04*sin(5*t),.20,.05*sin(6*t));washing(f,t,q,n);d={'wash':(1,.25),'wash1':(.62,0),'wash2':(.40,0)}[j];n.set(skin=dict(turn(2),dry=d[0],deep=d[1],wet=.7));p.face(f,q,mouth='flat' if j=='wash' else 'smile',brow=.4 if j=='wash' else 0,glance=(0,-.016),blush=.5)
    elif j=='pat':
        beat=.5+.5*cos(2*pi*t/.46);up=ease((t-.98)/.36);gap=.004+.030*(1-beat)*(1-up)+.075*up;m=stand(.04,low=.285);p.look(f,.02,.16-.02*beat,.05*sin(4*t));d=PAT;c=p.hand('L',f,(.088,-.420,1.335-.006*beat),elbow=(.60,-.05,1.08));side=V((-.05*up,-.03*up,.02*up))
        at=c+d*gap+side;p.hand('R',f,at+d*(2*R+.030),elbow=(-.66,-.02,1.14));n.set(towel=(at,PATQ@Q(Z,.04*sin(5*t)),1.),skin=dict(turn(),dry=.85,wet=1-.50*ease(t/1.05)));p.face(f,q,mouth='smile',glance=(.004,-.016),blush=.7)
    elif j=='beads':
        m=stand(.04,low=.285);p.look(f,.06*sin(3*t),.10,.06*sin(3.4*t));held(f,q,(.092,-.44,1.345),(-.092,-.44,1.345),.005);n.set(skin=dict(yaw=.26*sin(4.6*t),pitch=.08*sin(4*t),roll=.12*sin(4*t),dry=.80,wet=.50,run=.6*u));p.face(f,q,mouth='smile',glance=(0,-.014),blush=.8)
        for k in range(3):
            age=t-.25-.42*k
            if 0<=age<.40 and (z:=1.345-R-.020-4.9*age*age)>COUNTER+.014:drips.put(f,V((.092*(1 if k%2 else -1),-.46,z)),scale=.85*min(1,(.40-age)*8))
    elif j=='cream':
        go=ease(t/.34);back=ease((t-.44)/.42);d=V((-.62,-.10,.78)).normalized();m=stand(.05,low=.02);p.look(f,.02,.3,.0);c=p.hand('L',f,(.040,-.430,1.200-.008*hop(t-.30,1,.25)),elbow=(.60,-.02,1.02));near=2*R+.016;far=near+.080*(1-go)+.150*back
        p.hand('R',f,c+d*far+V((-.035,.0,-.010))*(1-go+back),elbow=(-.62,-.02,1.20));put=t>=.38;squash=1-.62*ease((t-.20)/.16) if not put else .38+.62*ease((t-.40)/.22)+.22*sin(16*(t-.40))*exp(-6*(t-.40))*(t>.40)
        n.set(skin=dict(turn(),dry=.80),skinL=dict(wet=.50,toward=(0,-.62,.78)),skinR=dict(wet=.33,toward=(0,-.62,.78)),**({'creamL':dict(on=1.12,toward=d,tall=squash)} if put else {'creamR':dict(on=1.12,toward=-d,tall=squash)}));p.face(f,q)
    elif j=='now':
        go=ease((t-.06)/.30);m=stand(.02);p.look(f,.06,.14,.05*sin(6*t));c=p.hand('L',f,(.060,-.36,1.385),elbow=(.60,-.06,1.12));d=V((-.62,-.30,.72)).normalized();w=9*t;d=(d+V((.10*sin(w),0,.10*cos(w)))*go).normalized();p.hand('R',f,c+d*(2*R+.016+.13*(1-go)),elbow=(-.62,-.06,1.15))
        n.set(skin=dict(turn(),dry=.78,wet=.42),skinL=dict(peel=1-go),creamL=dict(on=1.12-.12*go,toward=d*(1-.6*go)+V((.10,-.90,.30))*.6*go,tall=1-.5*go*(1-go),spread=.62*go));p.face(f,q,eyes='open',mouth='smile',glance=(.0,-.014),blush=1)
    elif j in('rub','cream1','cream2'):
        quick=j!='rub';m=stand(.04,low=.285 if not quick else .43);p.look(f,.05*sin(6*t),.13,.07*sin(5*t));d,w=rubbing(f,q+.2*quick,(.0,-.44,1.340) if not quick else (.0,-.455,1.215),2.2 if not quick else 3.0,gap=.006)
        if not quick:done=ease((t-.55)/.85);sp=.30+.70*ease(t/.45);dry=.78-.16*u;wet=.36*(1-ease(t/.7))
        else:done=.15+.45*u;sp=1;dry=(.58,.36)[j=='cream2']-.14*u;wet=0
        face_=V((.34*sin(w*.5),-.92,.28)).normalized();peel=0 if quick else 1-sp;n.set(skinL=dict(dry=dry,wet=wet,peel=peel,yaw=.5*sin(w*.5),pitch=.2*cos(w*.5),roll=.4*sin(w*.5)),skinR=dict(dry=dry,wet=wet,peel=peel,yaw=-.5*sin(w*.5),roll=.5*cos(w*.5)),creamL=dict(on=1,spread=sp,gone=done,toward=(d*(1-sp)+face_*sp+V((.0,0,.12)))),creamR=dict(on=1,spread=1,gone=max(done,1-ease((t+quick)/.35)),toward=face_+V((-.25,0,-.10))))
        if quick:n.set(tub=(V((0,-.60,FLOOR)),Q(Z,.05*sin(5*t)),1.),turn=.3*t,peak=(.9,.9,.62 if j=='cream1' else .45))
        p.face(f,q,eyes='happy' if (t>.5 or quick) else 'open',mouth='smile',glance=(0,-.014),blush=1)
    else:
        up=ease(t/.22);w=sin(11*t)*up;m=stand();p.look(f,.03,-.02,.07*sin(5.5*t));p.hand('R',f,p.idle['R'].lerp(V((-.285+.035*w,-.20,1.60+.008*abs(w))),up));h=p.hand('L',f,(.225,-.27,1.345+.006*b))
        p.face(f,q,eyes='open' if t<.55 else 'happy',mouth='smile' if t<.35 else 'grin',blush=1.12,wide=1.05);n.set(skin=dict(dry=0),tub=(h+Z*(OUT+.004),Q((0,1,0),.05*w),1.),peak=(.9,.9,.7))
    n.done();return m,pts
YEL,ICE,BAD,PEACH='#ffe183','#8fe9e0','#ff7b7b','#ffb59e'
hero=((0,-1.23,1.069),(0,0,1.172),45);macro=((.010,-.86,1.445),(.010,-.38,1.428),50);desk=((0,-1.60,1.36),(0,0,1.060),50);sink=((-.30,-1.20,1.36),(0,-.48,1.165),45);front=((0,-1.15,1.500),(0,-.35,1.360),45);work=((0,-1.60,1.34),(0,-.60,1.134),50)
shots=[(0,'hook','CRACKED HANDS',BAD,*hero),(5,'five','5 TIMES TODAY',YEL,(.035,-1.62,1.47),(.035,0,1.017),52),(8,'still','STILL CRACKED',BAD,(0,-1.75,1.64),(0,0,1.530),57),(12,'crack','STILL CRACKED',BAD,*macro),
 (14,'lotion','THIN LOTION',BAD,(.0,-1.42,1.30),(.0,-.50,1.106),50),(20,'thick','THIN OR THICK?',YEL,(.004,-1.28,1.155),(.004,-.60,1.082),45),(24,'more','MORE MOISTURE',ICE,(.004,-1.66,1.36),(.004,0,1.014),46),
 (28,'timing','TIMING',YEL,(0,-1.80,1.64),(0,0,1.560),50),(33,'wash','WASHING A LOT',BAD,*desk),(38,'dryout','DRIES THEM OUT',BAD,*macro),(42,'pat','PAT GENTLY',ICE,*front),(48,'beads','A LITTLE DAMP',ICE,(0,-1.12,1.44),(0,-.44,1.335),42),
 (52,'cream','THICK CREAM',PEACH,(-.005,-.86,1.66),(-.005,-.42,1.225),46),(57,'now','RIGHT AWAY',PEACH,(.03,-1.75,1.64),(.03,0,1.505),58),(59,'rub','RUB IT ALL OVER',PEACH,*front),
 (65,'wash1','WASH',ICE,*sink),(67,'cream1','CREAM',PEACH,*work),(69,'wash2','WASH',ICE,*sink),(71,'cream2','CREAM',PEACH,*work),(72,'helps','HEALING',ICE,*macro),(75,'heal','SMOOTH HANDS',ICE,*hero),(78,'follow','FOLLOW FOR MORE',PEACH,(.02,-2.35,1.62),(.02,0,1.45),50)]
shoot(shots,('timing',lambda e,a,u:(e.lerp(V((.130,-1.62,1.86)),ease(u*1.5)),a.lerp(V((.135,0,1.800)),ease(u*1.5)))),pose)
