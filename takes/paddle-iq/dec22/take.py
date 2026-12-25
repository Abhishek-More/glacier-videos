from pathlib import Path
import sys
batch=Path(__file__).resolve().parent
name=sys.argv[sys.argv.index('--')+1]
erne=batch.parent/'erne-silent'
exec((erne/'scene.py').read_text().split("exec((out/'take.py')")[0])
out=batch.parent/(name+'-release')
book.location=(0,0,-6)
helpers=(erne/'take.py').read_text();exec(helpers[helpers.index('def key'):helpers.index('def path_of_hero')])
shoot=name=='shoelaces';toe=name=='one-toe';nel=name=='nelson'
if nel:
    mate=add_pip(s,'pickleball',shirt='#1DBFA1');mb=paddle(mate,blue,paper);facesC=expression(mate,True)
words=json.loads((out/'words.json').read_text());N=math.ceil((words['duration']+(.63 if nel else 0))*30)
s.frame_start=1;s.frame_end=N
# Cut on spoken words. The two branches of each point use the same incoming ball.
plan={
'shoelaces':[(0,'jam',1.992,2.03),(6,'panic',1.94,2.19),(13,'laces',1.98,2.12),(16,'go',-.14,.36),(24,'rush',.36,.95),(27,'ouch',2.02,2.4),(32,'back',.98,0),(35,'steps',0,.83),(40,'opp',.83,1.08),(47,'deep',1,1.82),(55,'track',1.82,2),(60,'stuck',2,2.21),(64,'reset',2,0),(67,'hold',-.1,1),(73,'space',1,2.08),(82,'swing',2.08,2.42),(88,'third',2.42,3),(91,'safe',3,3.5)],
'one-toe':[(0,'toe',0,0),(7,'look',.86,1),(10,'after',1,1),(16,'argue',1,1),(24,'rewind',1,0),(27,'contact',0,0),(31,'strike',-.055,.028),(36,'zoom',0,0),(44,'plant',0,0),(49,'rear',0,0),(59,'illegal',0,0),(68,'adjust',0,0),(73,'clean',-.14,.12),(76,'step',.12,.62),(79,'legal',.62,1),(81,'smirk',1,1),(89,'lips',1,1),(93,'heard',1,1)],
'nelson':[(0,'bam',1,1.16),(5,'roles',0,.12),(13,'idle',-.12,-.08),(19,'coach',-.08,0),(26,'incoming',0,.89),(28,'hit',.89,1.07),(35,'name',.97,1.08),(39,'serve',-.08,1),(47,'fault',1,1.36),(51,'boxes',0,1),(61,'focus',-.14,0),(68,'line',0,.66),(74,'dodge',.66,1.11),(81,'land',1.11,1.4),(84,'wrong',1.4,1.6),(86,'rage',1.6,1.9),(88,'friend',1.9,2),(96,'listen',2,2.1)]}[name]
cuts=[(words['words'][i]['start'] if i else 0,j,a,b) for i,j,a,b in plan]+[(N/30,'end',0,0)]
for t,j,*_ in cuts:s.timeline_markers.new(j,frame=round(t*30)+1)
R=Q(Z,pi);rest=V((.335,-.285,.13));otherhand=V((-.33,-.24,.18))
def swing(x):
    return blend(x,[(-1,rest),(-.13,V((.4,-.08,.02))),(0,V((.36,-.26,.045))),(.21,V((.22,-.45,.48))),(.55,rest)]),blend(x,[(-1,1),(-.13,2.55),(0,2.4),(.21,.96),(.55,1)])
def impact(h):
    grip,theta=swing(0);return grip+Z*h+Q(Y,theta)@V((0,-.075,.235))
def flight(v,w,x,k):return v.lerp(w,x)+Z*(k*x*(1-x))
H=V((1.53,7.29,0));O=V((4.65,-7.18,0));B=V((1.53,6.18,.061));D=V((3.84,-5.4,.061));P=O+R@impact(.82);T=H+V((-.47,0,0))+impact(.76);L=V((3.86,-1.45,.061));J=V((1.53,6.21,0))
def rally(a,correct):
    start=H+impact(.82)
    if a<0:return start+V((0,0,-a*2.4))
    if a<.7:return flight(start,D,a/.7,3.8)
    if a<1:return flight(D,P,(a-.7)/.3,.92)
    if a<2:return flight(P,B,a-1,4.0)
    if not correct:return flight(B,V((1.15,8.8,.061)),min(1,(a-2)*2.1),3.05)
    if a<2.3:return flight(B,T,(a-2)/.3,.7)
    return flight(T,L,sat((a-2.3)/.7),5.65)
N0=V((1.68,2.52,0));server=V((2.29,-7.18,0));receiver=V((4.58,7.15,0));launch=server+R@impact(.82);land=V((1.67,5.99,.061))
def nb(a):return flight(launch,land,a/1.4,4.58)
assert abs(nb(1).y-2.34)<.06 and 1.04<nb(1).z<1.39 and nb(.74).z>1
tracks=[];errors=set();samples=[]
for i in range(0,N,2):
    f=i+1;t=i/30
    (start,j,a0,a1),(end,*_)=next((a,b) for a,b in zip(cuts,cuts[1:]) if a[0]<=t<b[0]);u=(t-start)/(end-start);a=a0+(a1-a0)*u
    if not tracks or tracks[-1]['shot']!=j:samples.append(i)
    h=H.copy();o=O.copy();yaw=0;oy=pi;hh=.82;oh=.82;le=ri=0;ly=ry=0;arm=rest;free=otherhand;theta=1;op=rest;ot=1;off=otherhand;nod=.11;turn=.13;roll=0;talk=.13;mad=.19;otalk=.08;fury=.13;wave=sin(10*t);camd=44;route=[];tags=[];mark=None
    def view(center,direction,dist,lens=44):
        key(cam.data,'lens',lens);camera(center,direction,dist)
    if shoot:
        good=start>=words['words'][67]['start'];step=ease((a-.08)/.71) if not good else 0
        h=H.lerp(J,step);le=.115*max(0,sin(2*pi*step));ri=.115*max(0,-sin(2*pi*step));ly=-.19*sin(pi*step);ry=-ly
        low=ease((a-1.61)/.36)*(1-ease((a-2.21)/.28)) if not good else 0
        hh-=.28*low;nod+=.47*low;mad+=.36*low;talk+=.83*low
        arm,theta=swing(a);op,ot=swing(a-1);arm=arm.lerp(V((.32,-.31,.105)),low);theta+=1.58*low
        if good:
            prep=ease((a-1.74)/.45);h.x-=.47*prep;hh-=.06*prep;le=.085*sin(pi*prep)
            if a>1.63:arm,theta=swing(a-2.3)
        b=rally(a,good);mark=B
        if j=='jam':view(h+V((0,-.02,.71)),(.22,-1,.42),3.28)
        if j=='panic':view(h+Z*.69,(-.45,-1,.18),3.3)
        if j in ('laces','stuck'):view(B+Z*.055,(.1,-1,1.4) if j=='laces' else (.03,-1,.25),1.78)
        if j in ('go','hold','steps','back','reset'):view(V((1.7,6.79,.53)),(.56,-1,.6) if j in ('go','hold') else (-.33,-.7,1.55),4.4)
        if j=='rush':view(h+Z*.73,(-.64,-1,.45),3.5)
        if j=='ouch':nod=.07+.14*wave;roll=.15;talk=.68;view(h+Z*(hh+.62),(.03,-1,.17),1.8)
        if j=='opp':view(o+Z*.78,(-.32,1,.23),3.85)
        if j in ('deep','third'):view((2.9,.8,.2),(.075,1,1.94),16.9,30);route=[rally((1+k/20) if j=='deep' else (2.3+.7*k/20),good) for k in range(21)]
        if j=='track':view(B+Z*.3,(1,-.48,.38),3.35)
        if j=='space':view((1.5,6.42,.47),(.92,-.32,.78),5.2)
        if j=='swing':view(h+V((.33,-.12,.77)),(.52,-1,.26),3.68)
        if j=='safe':nod=.4*ease(u*2);turn=.15-.28*u;arm=V((.37,-.27,.51));theta=.23;view(h+Z*.77,(-.25,-1,.54),3.17)
    elif toe:
        good=j in ['clean','step','legal','smirk','lips','heard'];adj=ease(u) if j=='adjust' else float(good);back=ease((a-.25)/.48) if not good else 0
        h=V((1.65,7.019+.17*adj,0));ly=-.158+.19*back-.31*ease((a-.14)/.44)*good;ry=.09;le=.09*(sin(pi*back)+sin(pi*adj)+good*sin(pi*ease((a-.14)/.44)));hh=.798-.08*good*ease((a-.14)/.44)
        arm,theta=swing(a);toept=h+V((.265,ly-.195,le+.02));mark=toept
        c=h+impact(.798);b=flight(c,D,a,3.95) if a>=0 else c-Z*a*2.6
        if j in ('toe','zoom','illegal'):view((1.899,6.731,.055),(.35,-1,1.4) if j=='toe' else (-.25,-.47,1.85) if j=='zoom' else (.72,-1,.55),1.02 if j!='illegal' else 1.43)
        if j=='look':nod=.67*ease(u);view(h+Z*1.32,(.18,-1,.28),1.97)
        if j in ('after','adjust','step','plant','rear'):view((1.65,6.949,.14),(.12,-.55,1.78) if j not in ['rear','step'] else (-.65,-1,.66),2.64)
        if j in ('argue','lips'):talk=abs(wave);turn=.31;mad=.54;free=V((-.32,-.41,.48));view(h+Z*1.43,(-.1,-1,.055),1.91 if j=='argue' else 1.5)
        if j in ('rewind','contact','clean','legal'):view(h+V((.11,-.16,.64)),(.47,-1,.49),3.77)
        if j=='strike':view(c+V((-.17,.1,.016)),(.72,-1,.18),1.86)
        if j in ('smirk','heard'):fury=.09 if j=='smirk' else .64;otalk=.2+.55*(j=='heard');off=V((-.31,-.32,.56+.05*wave));view(o+Z*1.46,(.22,1,.1),1.74 if j=='smirk' else 1.35)
    else:
        avoid=j in ['focus','line','dodge','land','wrong','rage','friend','listen'];shift=ease((a-.66)/.3)*avoid;shock=ease((a-.975)/.065)*(1-avoid)
        o=server;op,ot=swing(a);h=N0+X*.98*shift;le=.14*sin(pi*shift);ri=.055*sin(pi*shift);hh=.84-.14*sin(pi*shift);yaw=.21*shift;roll=-.17*shock;nod=.03+.36*shock;talk=.18+.73*shock;mad=.18+.39*shock
        arm=V((.39,-.18,.07+.35*shock));free=V((-.37,-.15,.16+.43*shock));theta=1.15-.7*shock
        if j in ('coach','idle','listen'):yaw=1.89;turn=.78;talk=abs(wave) if j=='coach' else .2;free=V((-.29,-.36,.4+.085*wave));arm=V((.315,-.29,.14))
        if j=='focus':turn=.13-.16*u;mad=.38
        if j=='rage':off=V((-.42,-.31,.61+.08*wave));op=V((.35,-.28,.59-.08*wave));ot=.42;otalk=abs(wave);fury=.65
        b=nb(a) if a>=0 else launch-Z*a*2.2
        if not avoid and a>1:b=flight(nb(1),V((.83,1,.061)),sat((a-1)*2.9),.52)
        if avoid and a>1.4:b=flight(land,V((1.64,8.9,.061)),sat((a-1.4)*2),1.8)
        mark=land if avoid else nb(1)
        loc(mate['Move climber'],receiver);quat(mate['Move climber'],Q(Z,-.42));ang(mb,(0,.97,0));pose(mate,.837,[(.23,0,0,0),(-.23,0,0,0)],[rest+Z*.837,V((-.33,-.32,1.27+.055*wave))]);face(facesC,-.06,.08,.08,0,.27,abs(wave) if j=='friend' else .11)
        if j in ('bam','hit','name','fault'):view(N0+Z*(1.34 if j!='fault' else .93),(-.32,-1,.19) if j in ('bam','name') else (.95,-.58,.19),2.18 if j=='bam' else 2.78 if j!='fault' else 3.92)
        if j in ('roles','serve','boxes','wrong'):view((3.04,1.3,.1),(.008,-.17,1),18.25,30);route=[nb(k*1.4/20) for k in range(21)]
        if j=='idle':view(N0+Z*.79,(1,-.36,.36),3.85)
        if j=='coach':view(N0+Z*1.32,(.75,.92,.19),2.32)
        if j=='incoming':view((1.67,-2.1,.8),(.24,-1,.72),9,32)
        if j=='focus':view(N0+Z*1.5,(-.09,-1,.05),1.47)
        if j=='line':view(server+Z*.86,(.34,1,.3),4.3)
        if j=='dodge':view((2.1,2.52,.91),(.09,-1,.34),4.35)
        if j=='land':view((1.7,4.73,.28),(.72,1,.85),5.68)
        if j=='rage':view(o+Z*1.18,(.05,1,.24),2.88)
        if j=='friend':view(receiver+Z*1.25,(-.52,-1,.11),2.55)
        if j=='listen':turn=.69-.84*ease(u);mad=.57;talk=.075;view(h+Z*1.54,(.79,.76,.15),1.63)
    for group,pos,bearing,hip,feet,hands,pad,angle,rig,expr in [(hero,h,yaw,hh,[(.23,ly,le,0),(-.23,ry,ri,0)],[arm+Z*hh,free+Z*hh],bat,theta,facesA,(turn,nod,roll,mad,talk)),(rival,o,oy,oh,[(.23,0,0,0),(-.23,0,0,0)],[op+Z*oh,off+Z*oh],other,ot,facesB,(.14,.09,0,fury,otalk))]:
        loc(group['Move climber'],pos);quat(group['Move climber'],Q(Z,bearing));ang(pad,(0,angle,0));pose(group,hip,feet,hands);face(rig,*expr[:3],max(0,1-abs((t+.53)%2.73-1.36)*10),*expr[3:])
    loc(ball,b);ang(ball,(a*15,.24,a*7));s.frame_set(f)
    for p in [hero,rival]+([mate] if nel else []):
        try:check_reach(p,f)
        except ValueError as e:errors.add((j,str(e).split(': ')[-1]))
    row=dict(frame=f,shot=j,u=u,a=a,ball=screen(b),mark=screen(mark),feet=[screen(h+V((.258,ly-.06,le+.045))),screen(h+V((-.25,ry-.06,ri+.045)))],path=[screen(v) for v in route],goal=screen((1.53,2.34,0)),h=screen(h+Z*.13),near=screen((1.53,6.68,0)),zones=[[screen((x,y,.01)) for x,y in [(x0,2.15),(x0+3,2.15),(x0+3,6.65),(x0,6.65)]] for x0 in (.03,3.07)] if nel else [])
    tracks.extend([row]*2)
tracks=tracks[:N];print('Reach:',errors,flush=True);proof='proof' in sys.argv
(out/'motion.json').write_text(json.dumps(tracks));(out/'samples.json').write_text(json.dumps(samples))
if not proof:assert not errors
s.eevee.taa_render_samples=2 if proof else 5
if proof:
    tracks=[tracks[k] for k in samples];r.resolution_percentage=40
(out/'tracks.json').write_text(json.dumps(tracks));s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
render_poses()
