fps=30
# Cut, duration implied by next cut, first/last rally phase. Impact is .79, touchdown is 1.
cuts=[(0,'impact',.702,.87),(2,'winner',.87,1.46),(4.2,'outrage',1.46,1.5),(6.4,'point',1.5,1.5),(8.4,'lecture',1.5,1.5),(10.6,'meltdown',1.5,1.5),(12.4,'rewind',1.13,.6),(14.6,'clear',.3,.83),(16.6,'erne',.18,.87),(18.6,'dink',-.64,.26),(21.4,'load',-.32,.08),(23.6,'plan',0,.85),(25.6,'land',.83,1.24),(27.8,'cross',.37,.79),(30.4,'net',.79,1.06),(32,'play',-.42,1.5),(33.8,'book',1.52,1.52),(36.4,'pages',1.52,1.52),(38.6,'end',0,0)]
s.frame_start=1;s.frame_end=round(cuts[-1][0]*fps)
for start,label,*_ in cuts:s.timeline_markers.new(label,frame=round(start*30)+1)
def key(o,prop,value):
    setattr(o,prop,value);o.keyframe_insert(data_path=prop,frame=f)
def loc(o,x):key(o,'location',x)
def ang(o,x):key(o,'rotation_euler',x)
def quat(o,q):key(o,'rotation_quaternion',q)
def sat(x):return min(1,max(0,x))
def ease(x):return sat(x)**2*(3-2*sat(x))
def blend(x,keys):
    for (a,v),(b,w) in zip(keys,keys[1:]):
        if x<b:return v+(w-v)*ease((x-a)/(b-a))
    return keys[-1][1]
def face(rig,yaw,tilt,roll,blink,frown,talk):
    sw,neutral,eyes,brows,mouth=rig
    m=eyes[0].parent.rotation_quaternion
    quat(sw,neutral@m@Q(Z,yaw-.115)@Q(X,tilt)@Q(Y,roll)@m.inverted())
    for side,eye,brow in zip((-1,1),eyes,brows):
        key(eye,'scale',(1,1,1-.92*blink));ang(brow,(0,-side*frown,side*.33))
    key(mouth,'scale',(.024,.009,.006+.027*talk))
def pose(p,hip,feet,hands):
    loc(p['Hips'],(0,0,hip))
    for k,side in enumerate('LR'):
        x,y,z,tilt=feet[k];o=p['Pivot.'+side];loc(o,(x,y,z));quat(o,Q(Z,.15 if not k else -.16)@Q(X,tilt))
        loc(p['Grip.'+side],hands[k]);loc(p['Elbow guide.'+side],(.64 if not k else -.64,.24,hip+.16))
        loc(p['Knee guide.'+side],(.37 if not k else -.37,-.73,hip-.38))
def screen(pt):
    v=world_to_camera_view(s,cam,V(pt));return (round(1080*v.x),round(1920*(1-v.y)))
def camera(center,direction,distance):
    d=V(direction).normalized();loc(cam,V(center)+d*distance*(1-.047*u));quat(cam,(-d).to_track_quat('-Z','Y'))
def path_of_hero(a):return V((.47-.98*sat(a),2.54-2.12*sat(a),0))
def position(a):
    j=sin(pi*sat(a));back=ease((a-.6)/.19);sw=ease((a-.79)/.29)
    hip=.89-.17*ease((a+.42)/.32)+.18*ease((a+.10)/.12)+.338*j-.18*ease((a-.945)/.14)+.17*ease((a-1.085)/.32)
    hand=V((.36+.12*back-.31*sw,-.285-.113*back-.055*sw,hip+.32+.13*back-.27*sw))
    angle=.38+.61*back+.42*sw
    return j,hip,hand,angle
contact=.79
_,_,grip,theta=position(contact)
strike=path_of_hero(contact)+grip+Q(Y,theta)@V((0,-.075,.235))
feed=V((.605,-1.90,.813))
def flight(a):
    if a<-.42:return feed+V((.03,-.9,.4))*(-.42-a)*3
    if a<=contact:
        x=(a+.42)/(contact+.42);return feed.lerp(strike,x)+Z*(2.4*x*(1-x))
    x=(a-contact)/.54
    if x<=1:return strike.lerp(V((2.28,-3.36,.068)),x)+Z*(.37*x*(1-x))
    return V((2.28+1.61*(x-1),-3.36-3*(x-1),.068+2.4*(x-1)*(1.86-x)))
tracks=[];err=set()
for i in range(0,s.frame_end,2):
    t=i/fps;f=i+1
    (start,shot,first,last),end=next((v,w[0]) for v,w in zip(cuts,cuts[1:]) if v[0]<=t<w[0]);u=(t-start)/(end-start)
    a=first+(last-first)*u
    if shot=='impact':a=blend(u,[(0,.708),(.54,.785),(.59,.79),(1,.89)])
    if shot=='winner':a=blend(u,[(0,.87),(.61,1.33),(1,1.48)])
    if shot=='play':a=blend(u,[(0,-.42),(.17,-.065),(.79,1.25),(1,1.5)])
    h=path_of_hero(a);j,hip,hand,angle=position(a);air=sat(a);land=ease((a-.83)/.17)
    loc(hero['Move climber'],h)
    feet=[(.21+.124*j,.06+.31*j,.64*j,.8*j),(-.21-.106*j,-.05-.287*j,.57*j,.22*j)]
    quat(hero['Hips'],Q(X,.115+.117*j)@Q(Z,-.28*j))
    pose(hero,hip,feet,[hand,(-.35-.23*j,-.22+.44*j,hip+.235+.19*j)])
    ang(bat,(0,angle,0));bpos=flight(a);loc(ball,bpos if a<1.51 else (2,-6,.061));ang(ball,(a*5,.4,a*3))
    face(facesA,.28+.77*j-.25*land,-.19+.128*j,.12*j,0,.28,.15*j)
    # The orange player faces up court. Stage the book on the same hand controls.
    q=V((1.195,-2.43,0));loc(rival['Move climber'],q);quat(rival['Move climber'],Q(Z,pi-.57 if shot=='point' else pi))
    angry=ease((t-3.55)/.86)*(1-ease((t-11.9)/.44));reach=sin(angry*pi/2);wave=sin(t*9)*angry
    panic=ease((a-.82)/.35);read=shot in ('book','pages');talk=angry*abs(sin(t*10));blink=max(0,1-abs((t+.2)%2.14-1.05)*9)
    low=1-ease((a+.42)/.67);lift=ease((a+.64)/.22);rib=.878-.18*low+.026*sin(7*t)*angry-.084*panic*(1-reach)
    paddle=V((.295+.105*low,-.277-.085*low,rib+.222-.109*low+.37*panic))
    off=V((-.355,-.255,rib+.28+.35*panic))
    tilt=.62+.87*low+.31*(1-lift)
    if angry:
        paddle=paddle.lerp(V((.49,-.25,rib+.68+.09*wave)),angry);off=off.lerp(V((-.473,-.214,rib+.742-.085*wave)),angry)
        tilt=.44+.28*wave
    if shot=='point':off=V((-.20,-.422,rib+.26+.055*sin(u*13)))
    if shot=='lecture':off=V((-.30-.082*wave,-.346,rib+.53+.129*wave))
    liftbook=ease((t-33.8)/.58);page=abs(sin(7.2*t))
    if read:
        rib=.877;z=1.015+.257*liftbook+.018*sin(6*t);loc(book,(0,-.385,z));ang(book,(.31+.64*ease((t-35.96)/.64),.06*sin(t*6),.035*sin(t*5)))
        ang(sheet,(0,0,.43+2.24*((t*2.3)%1)));key(sheet,'scale',(1,)*3 if t<37.4 else (.001,)*3);paddle=V((.312,-.287,z-.015));off=V((-.312,-.277,z-.015+.057*page))
    else:loc(book,(0,0,-4))
    key(other,'scale',(.001,)*3 if read else (1,)*3);ang(other,(0,tilt,0))
    pose(rival,rib,[(.315,.016,0,0),(-.315,-.024,0,0)],[paddle,off]);yaw=-.16+.215*panic+.126*wave
    face(facesB,.215*sin(t*5) if read else yaw,.43*liftbook if read else (-.111+.14*angry+.085*wave),.117*wave,blink,.54*angry-.21*panic,.14 if read else max(talk,.93*panic*(1-angry)))
    if shot=='impact':camera(h+V((.163,-.06,1.26)),(.56,-1,.32),3.89)
    if shot=='winner':camera((1.31,-2.34,1.11),(.43,1,.29),4.36)
    if shot=='outrage':camera(q+V((0,0,1.45)),(-.27,1,.14),2.74)
    if shot=='point':camera((1.23,-2.04,1.012),(.58,1,.61),4.55)
    if shot=='lecture':camera(q+V((0,0,1.406)),(.36,1,.17),2.04)
    if shot=='meltdown':camera(q+V((0,.035,1.634)),(-.13,1,.115),1.135)
    if shot=='rewind':camera(h+V((0,0,.42)),(-1,-.39,.49),2.94)
    if shot=='clear':camera(h+V((0,0,.59)),(.35,-.83,.71),3.46)
    if shot=='erne':camera(h+V((.13,0,1.14)),(-.39,-1,.43),4.19)
    if shot=='dink':camera(V((.77,-2.23,.94)).lerp(V((.43,-.57,1.2)),u),(-.72,1,.53),4.39)
    if shot=='load':camera((.45,2.27,.256),(-.21,-1,.705),2.78)
    if shot=='plan':camera((0,1.45,.38),(0,.025,1),6.5)
    if shot=='land':camera((-.344,.46,.303),(-.49,.94,.78),2.84)
    if shot=='cross':camera((.29,.36,1.31),(1,-.05,.114),4.2)
    if shot=='net':camera((-.037,.33,1.11),(.83,-.87,.46),3.16)
    if shot=='play':camera((.17,.97,1.03),(.35,-1,.72),5.93)
    if shot=='book':camera(q+V((0,.12,1.36)),(.225,1,.1),2.28)
    if shot=='pages':camera(q+V((0,.39,1.30)),(-.28,-.214,1),1.57)
    s.frame_set(f)
    for name,p in [('hero',hero),('rival',rival)]:
        try:check_reach(p,f)
        except ValueError as e:err.add((name,shot,str(e).split(': ')[1]))
    row=dict(frame=f,shot=shot,phase=a,cut=start,ball=screen(bpos),line=screen((.41,2.135,.016)),edge=screen((0,.57,.008)),goal=screen((-.53,.42,.04)),origin=screen((.47,2.54,.035)),post=screen((-.305,0,.94)),plane=screen((.2,0,1.59)),head=screen(q+Z*(rib+.79)),feet=[screen(h+V(k[:3])+Z*.062) for k in feet]);tracks.extend([row]*2)
print('Unreachable targets:',sorted(err),flush=True)
proof='proof' in sys.argv
if not proof:assert not err
(out/'motion.json').write_text(json.dumps(tracks))
samples=[0,1.19,2.83,3.87,5.53,7.22,9.6,11.4,13.4,15.15,17.86,19.28,20.95,22.44,24.55,26.75,27.97,30.3,31.18,32.32,33.04,34.51,36.54,38.45]
if proof:
    r.resolution_percentage=25;s.eevee.taa_render_samples=3
    tracks=[tracks[round(t*30)] for t in samples]
(out/'tracks.json').write_text(json.dumps(tracks));s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('angles.blend' if proof else 'Erne.blend')),compress=True)
render_poses()
