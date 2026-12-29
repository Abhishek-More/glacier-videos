import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
cream=jar();tag=price(cream,(0,-.075,0));tag.scale=(1.3,)*3
pot=jar(open_=True);soup=phone();dish=bpy.data.objects[soup['soup']];bar=bpy.data.objects[soup['bar']]
towel=cloth('Towel',.21,.25,paint('Cotton','FFE9DC'),paint('Mint','8FD8D0'),fold=.010,wrap=True)
glowlamp=bpy.data.lights.new('Phone light','AREA');glowlamp.energy,glowlamp.size,glowlamp.color=2.2,.12,(1,.72,.42);lamp=node('Phone light',glowlamp)
root,layer=skin();rng=random.Random(5)
weed=node('Tumbleweed')
for k in range(15):
    a=Q((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1)),rng.uniform(0,6)).normalized();r=.030*rng.uniform(.72,1)
    tube('Twig',[a@V((r*cos(2*pi*j/20),r*sin(2*pi*j/20)*(1+.2*sin(3*j)),.006*sin(j))) for j in range(20)],.0021,paint('Twig','A9713F'),weed,closed=True)
crowd=[droplet(root,1 if k%2 else -1) for k in range(6)]
for n,o in dict(cream=cream,pot=pot,phone=soup,towel=towel,weed=weed).items():solid(n,o)
props=[cream,pot,soup,towel,weed]
JAR=V((-.20,-.54,COUNTER));PHONE=V((.20,-.60,COUNTER+.28))
stand=node('Phone stand');lathe('Foot',[(.045,0),(.042,.010),(.012,.016)],paint('Gold','F3C27A'),stand,ink=.003);tube('Post',[(0,.02,.01),(0,.02,.20)],.007,paint('Gold','F3C27A'),stand,ink=.0025)
def park(f,**at):
    """Every prop is keyed on every frame: where it is, or out of sight."""
    for n,o in dict(cream=cream,pot=pot,soup=soup,towel=towel,weed=weed).items():
        p,r=at.get(n,(AWAY,Q()));key(o,f,p,r)
    key(stand,f,at['soup'][0]-Z*.28 if 'stood' in at else AWAY);key(soup,f,scale=1.4 if 'stood' in at else 1.)
    drape=towel.data.shape_keys.key_blocks['Wrap'];drape.value=at.get('wrap',0);drape.keyframe_insert(data_path='value',frame=f)
    key(tag,f,scale=1.3 if 'tagged' in at else 0.)
    lit=at.get('soup',(AWAY,Q()));key(lamp,f,lit[0]+lit[1]@V((0,-.03,0)) if 'lit' in at else AWAY,lit[1]@Q((1,0,0),pi/2))
    key(bar,f,scale=(.004+.058*at.get('played',.3),1,1));key(dish,f,rotation=Q((0,1,0),at.get('stir',0)))
def shed(f,t,origins,rate,life=.95,speed=.22,seed=3,catch=None,towel=False):
    """Flakes that keep coming off, already falling at t=0."""
    r=random.Random(seed)
    for k in range(int((t+life)*rate)+1):
        born=k/rate-life;p=V(origins[r.randrange(len(origins))]);v=V((r.uniform(-1,1)*speed,-r.uniform(.2,1)*speed,r.uniform(0,.35)));ax=V((r.uniform(-1,1),r.uniform(-1,1),.3)).normalized();w=r.uniform(3,9);age=t-born
        if 0<=age<life:p=clear(falling(p,v,age,11),towel=towel);caught=catch and p and abs(p.x-catch.x)<.15 and abs(p.y-catch.y)<.08 and p.z<catch.z+.16;flakes.put(f,None if caught else p,Q(ax,w*age))
def pour(f,t,origins,rate,life=.42,speed=.12,seed=9,up=0,lean=0):
    r=random.Random(seed)
    for k in range(int((t+life)*rate)+1):
        born=k/rate-life;p=V(origins[r.randrange(len(origins))]);v=V((r.uniform(-1,1)*speed,-r.uniform(.3,1)*speed,up*r.uniform(.5,1)));age=t-born
        if 0<=age<life:drips.put(f,clear(falling(p,v,age),.02,lean),scale=r.uniform(.8,1.5))
def cheeks(gap=.012):
    return [pip.around(0,0,0)+(pip.on_face(x,z)-pip.around(0,0,0))*((HEAD+gap)/HEAD) for x,z in ((.12,-.06),(-.12,-.06),(.08,-.11),(-.08,-.12),(0,-.15),(.03,.03))]

# The way out runs up between the cells: x and height inside the block.
ROUTE=[(0,-.62),(0,-.20),(0,.12),(.15,.265),(.30,.43),(.33,.62),(.36,1.35)]
def route(d,side):
    d=max(0,min(len(ROUTE)-1.001,d));k=int(d);v=d-k;(ax,az),(bx,bz)=ROUTE[k],ROUTE[k+1];return V((side*(ax+(bx-ax)*v),-.30,az+(bz-az)*v))
def inside(j,t,u,f,q):
    """The drops under and in the skin."""
    key(layer,f,V((-3,0,.545)) if j=='leave' else V((-1.0+2.45*ease(u*1.35),0,.545)) if j=='layer' else V((1.45,0,.545)))
    for k,d in enumerate(crowd):
        side=1 if k%2 else -1;wob=sin(9*q+1.7*k);bag=[c for c in d.children if c.name.startswith('Suitcase')][0]
        if j=='leave':
            at=route(5.4-.86*k+.85*t,side);fade=1-ease((at.z-.80)/.42);key(d,f,at+V((.012*sin(5*q+k),0,.010*abs(wob))),Q((0,1,0),.13*wob),.86*fade);mood(d,f,at.z<.5)
        else:
            home=[(-.15,.27),(.15,.27),(0,.09),(-.30,-.10),(.30,-.10),(0,-.15)][k];low=k>2
            if j=='layer':
                # They jump at the way out, then find it closed.
                b=abs(sin(4.6*q+1.1*k))*(1-.7*ease(u*1.2-.2));z=home[1]+(.10 if not low else .05)*b;grow=1 if not low else 0
            else:
                b=abs(sin(5*q+k))*.02;z=home[1]+b;grow=1 if not low else ease((t-.10-.20*(k-3))*4)*(1+.18*sin(pi*span(t-.10-.20*(k-3),0,.45)))
            key(d,f,V((home[0],-.30,z)),Q((0,1,0),.07*wob),.86*grow);mood(d,f,j=='give' or u>.75)
        key(bag,f,scale=1. if j=='leave' or (j=='layer' and u<.45) else 0.)
    if j!='leave':return
    r=random.Random(2)
    for k in range(26):  # Vapour above the surface.
        a=(q*.55+k/26)%1;drips.put(f,SKIN+V((r.uniform(-.62,.62)+.02*sin(6*a+k),-.13,.54+.75*a)),scale=1.5*(1-a)*min(1,8*a))

def pose(j,t,u,f,q):
    p=pip;pts={};b=sin(2.1*q);show(wall,f,j in('soup','wash'));late=7*60+2
    set_clock(dial,f,late+(0 if starts[31]>q else 47*ease((q-starts[31])/(starts[37]-starts[31]))))
    if j in('leave','layer','give'):
        m=p.stand(f,q);p.look(f);p.hand('L',f);p.hand('R',f);p.face(f,q);park(f);inside(j,t,u,f,q);return m,pts
    key(layer,f,V((-3,0,.545)))
    for d in crowd:key(d,f,V((0,0,-20)),Q(),1.);mood(d,f,True)
    if j=='hook':
        m=p.stand(f,q,lean=.03);e=ease((u-.42)*5);p.look(f,.20-.16*e,.10-.06*e,.07+.02*b)
        h=p.hand('L',f,(.205,-.21,1.555+.006*b));p.hand('R',f,p.touch(-.150,-.075))
        p.face(f,q,mouth='wobble',brow=1,glance=(.012*(1-e),-.006*(1-e)),wide=1+.10*e,dry=1,blush=1);shed(f,t,cheeks(),13)
        park(f,cream=(h+Z*.062,Q()),tagged=1);key(tag,f,rotation=Q((0,1,0),.16*sin(6.5*t)*exp(-.7*t)))
    elif j=='lake':
        m=p.stand(f,q,lean=.03);p.look(f,-.06,.02,-.03);poke=max(0,sin(2*pi*span(t,.15,1.55)));p.hand('L',f);p.hand('R',f)
        az=-1.15+2.3*u;x=.239*sin(az);hop=abs(sin(8*u*pi/2.2));p.face(f,q,mouth='flat' if u<.62 else 'sad',brow=.8,glance=(max(-.015,min(.015,.09*x)),.007),wide=1.06,dry=1);shed(f,t,cheeks(),9,seed=6)
        at=V((x,-.239*cos(az)-.02*hop,.030+.045*hop-.06*abs(az/1.15)**3));w=p.mount.matrix_world@at;park(f,weed=(w,Q((0,1,0),x*30)))
    elif j=='fine':
        m=p.stand(f,q);p.look(f,.30,.05,.06);p.hand('R',f);p.face(f,q,mouth='smile',brow=.3,glance=(.012,-.004),dry=1);h=p.hand('L',f,(.195,-.27,1.50+.012*abs(sin(9*t))))
        shake=.10*sin(16*t)*exp(-3*t);park(f,cream=(h+Z*.064,Q((0,1,0),shake)))
    elif j=='late':
        w=ease(u*2.6);m=p.stand(f,q,lean=-.02);p.look(f,.52*w*(1-ease((u-.62)*4)),-.30*w*(1-ease((u-.62)*4)),.05)
        for k,g in(('L',1),('R',-1)):p.hand(k,f,(g*(.30+.10*w),-.20,1.08+.17*w))
        p.face(f,q,mouth='oh' if u>.25 else 'flat',brow=.9,wide=1+.12*w,dry=1);park(f,cream=(JAR,Q()));pts['clock']=dial.location
    elif j=='wash':
        dip=.5+.5*sin(13*t);m=p.stand(f,q,lean=.20+.03*dip);p.look(f,0,.12,.03*sin(13*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,p.touch(g*(.10+.02*dip),-.085+.05*dip,.004))
        p.face(f,q,eyes='happy',mouth='smile',beads=1);pour(f,t,cheeks(.03),44,speed=.75,up=1.1,lean=.23);park(f,cream=(JAR+V((-.12,0,0)),Q()))
    elif j=='rub':
        off=ease((t-1.12)/.14);w=sin(25*t)*(1-off);m=p.stand(f,q,lean=.03);p.look(f,.16*w,.05,.10*w)
        az=.24*w;z=-.045+.018*cos(25*t);away=.10*sin(pi*off);low=V((.02,-.32,1.24));at=(p.around(az,z,WRAP)-Y*away).lerp(low,off)
        for k,g in(('L',1),('R',-1)):p.hand(k,f,(p.around(az+g*.40,z,WRAP+.082)-Y*away).lerp(low+V((g*.080,-.080,.0)),off))
        p.face(f,q,eyes='shut' if off<.4 else 'open',mouth='wobble' if off<.4 else 'oh',brow=.8,wide=1.12,dry=1);shed(f,t,cheeks(.055),19,speed=.9,life=.8,catch=at if off else None,towel=not off)
        park(f,towel=(at-Z*.13,Q(Z,az*(1-off))),wrap=1-ease(off*2.5),cream=(JAR,Q()))
    elif j=='watch':
        m=p.stand(f,q,lean=.05);p.look(f,-.02+.02*b,.24,.04);h=p.hand('L',f,(.055,-.335,1.375+.004*b));p.hand('R',f,(-.30,-.12,1.02))
        p.face(f,q,mouth='smile',glance=(0,-.010),wide=1.12,dry=1);park(f,soup=(h+V((-.030,.090,.085)),Q(Z,pi)@Q((1,0,0),-.22)),lit=1,played=.1+.5*u)
        pts['clock']=dial.location
    elif j=='soup':
        m=p.stand(f,q);p.look(f);at=V((0,-.44,1.42))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,at+V((g*.111,-.004,-.050+.006*sin(6*t+g))))
        p.face(f,q,dry=1);park(f,soup=(at,Q(Z,pi)@Q((0,1,0),.03*b)),played=.62+.3*u,stir=2.6*t)
    elif j in('pat','stop'):
        lift=0 if j=='pat' else ease((t-.42)/.42);press=max(0,sin(2*pi*t/.52))*(1-lift);m=p.stand(f,q,lean=.02);p.look(f,-.10-.03*press,.03,-.05-.03*press)
        az=.62;off=.034*(1-press)*(1-lift)+.09*sin(pi*lift);end=V((.27,-.26,1.36));at=p.around(az,-.060,WRAP+off).lerp(end,lift);turn=az*(1-lift)
        p.hand('L',f,p.around(az,-.060,WRAP+off+.078).lerp(end+V((.088,-.074,0)),lift)+V((.10,-.02,0))*sin(pi*lift));p.hand('R',f);e=ease((t-.75)*4)
        p.face(f,q,eyes='shut' if j=='pat' else 'open',mouth='smile',glance=(.012*(1-e),-.004*(1-e)),beads=1,peel=0,dry=.0);park(f,towel=(at-Z*.125,Q(Z,turn)),wrap=(.55+.45*press)*(1-ease(lift*1.8)),cream=(JAR,Q()))
        pts['cheek']=p.mount.matrix_world@on_head(.105,-.06)
    elif j=='not':
        m=p.stand(f,q);p.look(f,.05,.0,.03);p.hand('L',f);p.hand('R',f);p.face(f,q,mouth='flat',brow=-.35,beads=1);tops=[p.on_face(x,z,.014) for x,z in ((.13,-.02),(-.13,-.02),(.10,-.12),(-.10,-.12),(0,-.165),(.06,-.15),(-.06,-.15))]
        pour(f,t,tops,72,life=.5,speed=.05);park(f,cream=(JAR,Q()))
    elif j=='damp':
        m=p.stand(f,q);p.look(f,.05-.05*ease(u*3),.0,.03-.09*ease(u*3));p.hand('L',f);p.hand('R',f);p.face(f,q,mouth='smile',beads=1,wide=1.04);park(f,cream=(JAR,Q()))
        pts['cheek']=p.mount.matrix_world@on_head(.105,-.06);pts['other']=p.mount.matrix_world@on_head(-.108,-.06)
    elif j=='on':
        a=ease((t-.20)/.30);bth=ease((t-.72)/.30);w=t*13;m=p.stand(f,q,lean=.02);p.look(f,.0,.02,.05*sin(w*.5))
        rub=lambda g,on:p.touch(g*(.112+.014*cos(w)),-.064+.022*sin(w),.010+.05*(1-on))
        off=ease((t-1.25)/.22);low={k:p.idle[k] for k in 'LR'};p.hand('L',f,rub(1,a).lerp(low['L'],off));p.hand('R',f,rub(-1,bth).lerp(low['R'],off))
        p.face(f,q,eyes='happy' if t>.55 else 'open',mouth='smile' if t<.9 else 'grin',beads=1-ease((t-.35)/.8),cream=(a,bth));park(f,pot=(JAR+V((.0,.03,0)),Q()))
    elif j=='soft':
        w=ease(t*3);m=p.stand(f,q,lean=-.01);p.look(f,.12*sin(2.4*t),-.03,.09*sin(3.1*t))
        for k,g in(('L',1),('R',-1)):p.hand(k,f,p.touch(g*.128,-.100))
        p.face(f,q,eyes='happy',mouth='grin',blush=1+.16*w);park(f,pot=(JAR,Q()))
        for n,x,z in(('a',.18,.09),('b',-.17,.02),('c',.12,-.05)):pts[n]=p.mount.matrix_world@V((x,-.16,z))
    elif j=='follow':
        up=ease(t/.22);w=sin(11*t)*up;m=p.stand(f,q,lean=.02);p.look(f,.03,.02,.07*sin(5.5*t))
        p.hand('R',f,p.idle['R'].lerp(V((-.285+.035*w,-.20,1.60+.008*abs(w))),up));h=p.hand('L',f,(.215,-.27,1.36+.006*b))
        p.face(f,q,eyes='open' if t<.55 else 'happy',mouth='grin',blush=1.12,wide=1.05);park(f,cream=(h+Z*.064,Q((0,1,0),.05*w)))
    else:  # The soup is still playing.
        e=ease((t-.42)/.16);m=p.stand(f,q);p.look(f,.02+.14*ease((t-.75)*3),.02+.10*ease((t-.75)*3),.03)
        p.hand('L',f);p.hand('R',f,p.touch(-.118,-.075+.012*sin(12*t)*(1-e)))
        p.face(f,q,mouth='smile' if t<.62 else 'flat',glance=(.021*e,-.016*e),wide=1+.06*e,blush=1.1);park(f,pot=(JAR,Q()),soup=(PHONE+Z*.004*abs(sin(20*t))*(t<.4),Q((1,0,0),-.10)@Q(Z,-.10)),played=.93+.03*u,stir=2.6*t,stood=1)
        pts['phone']=PHONE
    return m,pts
YEL,ICE,RED,PEACH='#ffe183','#8fe9e0','#ff7b7b','#ffb59e'
near=((.045,-1.86,1.70),(.045,0,1.630),54);face=((0,-1.55,1.70),(0,0,1.680),56);mid=((.02,-2.35,1.62),(.02,0,1.45),50)
shots=[(0,'hook','STILL DRY?',YEL,*near),(6,'lake','STILL DRY?',YEL,(0,-1.45,1.70),(0,0,1.690),61),
 (16,'fine','NOT THE CREAM',ICE,*near),(19,'late','YOU\'RE LATE',RED,(.05,-2.35,1.60),(.07,0,1.58),46),
 (22,'wash','WASHED',ICE,(1.30,-.86,1.62),(-.02,-.10,1.52),40),(26,'rub','BONE DRY',RED,*face),
 (31,'watch','40 MINUTES LATER',YEL,(.05,-2.05,1.62),(.09,0,1.60),48),(37,'soup','SOUP?',YEL,(0,-.10,1.445),(0,-.44,1.404),40),
 (39,'leave','WATER LEAVING',RED,SKIN+V((0,-2.55,.55)),SKIN+V((0,0,.26)),46),(47,'layer','CREAM = LID',ICE,SKIN+V((0,-2.55,.55)),SKIN+V((0,0,.26)),46),
 (52,'give','WATER FIRST',ICE,SKIN+V((0,-2.2,.42)),SKIN+V((0,0,.08)),46),(59,'pat','PAT',ICE,*face),(62,'stop','STOP HERE',ICE,*face),
 (70,'not','DRIPPING',RED,*mid),(72,'damp','DAMP',ICE,*face),(73,'on','CREAM NOW',PEACH,*near),(80,'soft','SOFT',PEACH,*face),(86,'end','THE SOUP CAN WAIT',YEL,(.01,-2.15,1.56),(.01,0,1.38),38),(91,'follow','FOLLOW FOR MORE',PEACH,*mid)]
shoot(shots,('layer',lambda e,a,u:(e.lerp(SKIN+V((0,-2.2,.42)),ease(u)),a.lerp(SKIN+V((0,0,.08)),ease(u)))),pose)
