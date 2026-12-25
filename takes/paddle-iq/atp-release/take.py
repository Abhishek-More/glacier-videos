# Around the post (ATP). Blender: -P take.py [-- proof]
from pathlib import Path
erne=Path(__file__).resolve().parents[1]/'erne-silent'
exec((erne/'scene.py').read_text().split("exec((out/'take.py')")[0])
book.parent=rival['Move climber'];book.location=(0,0,-5)
helpers=(erne/'take.py').read_text();exec(helpers[helpers.index('def key'):helpers.index('def path_of_hero')])
fps=30;words=json.loads((out/'words.json').read_text());N=math.ceil(words['duration']*fps-1e-6)
W=[w['text'] for w in words['words']]
def at(phrase):
    k=phrase.split();return next(words['words'][i]['start'] for i in range(len(W)) if W[i:i+len(k)]==k)
def lin(x,keys):
    for (a,v),(b,w) in zip(keys,keys[1:]):
        if x<b:return v+(w-v)*sat((x-a)/(b-a))
    return keys[-1][1]
cuts=[(0,'hook'),(at('six inches'),'winner'),(at('Your opponent says'),'protest'),(at("He's absolutely"),'replay'),(at('You still win'),'rally'),(at('This is called'),'name'),(at('When your opponent'),'dink'),(at("don't rush"),'wait'),(at('Let it travel'),'wider'),(at('Get low.'),'low'),(at('Now'),'path'),(at('You can hit'),'below'),(at('Just clear'),'clear'),(at("You've spent"),'net'),(at('Turns out'),'around'),(N/fps,'end')]
s.frame_start=1;s.frame_end=N
# Phase: rival dink -1, bounce 0, contact 1, outgoing flight 1..1.5 (lands at 1.5).
H0=V((5.3,2.55,0));Hc=V((6.85,2.6,0));R0=V((1.5,-2.3,0));post=V((6.401,0,0))
REST=V((.33,-.33,.12));READY=V((.40,-.25,.05));BACK=V((.52,-.02,.02));HIT=V((.40,-.28,-.05));FOLLOW=V((.25,-.55,.35));CELEB=V((.42,-.15,.78))
hand_keys=[(-9,REST),(.6,REST),(.8,READY),(.94,BACK),(1,HIT),(1.22,FOLLOW),(1.6,REST),(1.95,REST),(2.25,CELEB)]
bat_keys=[(-9,.9),(.6,.9),(.8,1.8),(.94,2.0),(1,2.45),(1.22,1.4),(1.6,.9),(1.95,.9),(2.25,.15)]
def hero_state(a):
    low=ease((a-.5)/.4)*(1-ease((a-1.25)/.4));hip=.88-.42*low
    return H0.lerp(Hc,ease((a-.27)/.5)),low,hip,blend(a,hand_keys)+Z*hip,blend(a,bat_keys)
h,_,_,grip,theta=hero_state(1);S=h+grip+Q(Y,theta)@V((0,-.075,.235))
RREST=V((.30,-.30,.05))
def rival_dink(a):
    return blend(a,[(-9,RREST),(-1.18,V((.36,-.16,.10))),(-1,V((.30,-.34,.13))),(-.8,V((.30,-.38,.16))),(-.5,RREST)]),blend(a,[(-9,1.2),(-1.18,2.3),(-1,2.1),(-.8,1.5),(-.5,1.2)])
rib0=.80;hand,tilt=rival_dink(-1);P=R0+Q(Z,pi)@(hand+Z*rib0+Q(Y,tilt)@V((0,-.075,.235)))
B=V((5.75,1.15,.061));L=V((4.7,-3.3,.061));C=V((7.0,-.7,0))
def bez(x):
    xy=S.xy*(1-x)**2+C.xy*2*x*(1-x)+L.xy*x*x;return V((*xy,S.z+(L.z-S.z)*x+.06*x*(1-x)))
def flight(a):
    if a<-1:return P+V((.8,2.6,.5))*(-1-a)*4
    if a<=0:x=a+1;return P.lerp(B,x)+Z*3.4*x*(1-x)
    if a<=1:x=a;return B.lerp(S,x)+Z*1.3*x*(1-x)
    if a<=1.5:return bez((a-1)/.5)
    x=(a-1.5)/.5;d=(L-bez(.97)).normalized();d.z=0;return L+d*5.5*x+Z*1.2*x*(1-x) if x<1 else V((2,-9,-1))
# The whole point of the video: the outgoing shot stays outside the post and below the tape.
near=[bez(k/400) for k in range(401) if abs(bez(k/400).y)<.25]
assert near and min((q-post).xy.length for q in near)>.037+.061+.15 and all(q.x>post.x for q in near),'ball must pass outside the post'
cross=min(near,key=lambda q:abs(q.y));print('Post crossing',tuple(round(c,3) for c in cross),flush=True)
assert cross.z<.5 and flight(-1+(P.y/(P.y-B.y))).z>.98
over=[(h+V((.3,-.3,.6))).lerp(V((5.2,-3.0,.06)),k/12)+Z*2.4*(k/12)*(1-k/12) for k in range(13)]
d=post-R0-V((.55,0,0));yaw_post=math.atan2(d.x,-d.y)
def phase(shot,u,t):
    return {'hook':lin(u,[(0,1.165),(1,1.235)]),'winner':lin(u,[(0,1.235),(.35,1.5),(1,1.9)]),'protest':1.9,'replay':lin(u,[(0,1.08),(1,1.34)]),
        'rally':lin(u,[(0,1.9),(.6,2.3),(1,2.3)]),'name':2.3,'dink':lin(u,[(0,-1.25),(.28,-1),(1,0)]),'wait':lin(u,[(0,0),(1,.25)]),'wider':lin(u,[(0,.25),(1,.75)]),
        'low':lin(u,[(0,.75),(1,.9)]),'path':lin(u,[(0,.9),(1,.95)]),'below':lin(u,[(0,.95),(.12,1),(1,1.38)]),'clear':lin(u,[(0,1.32),(.46,1.5),(1,1.85)]),
        'net':2.3,'around':lin(u,[(0,.9),(.55,1.55),(1,1.62)])}[shot]
tracks=[];err=set()
for i in range(0,N,2):
    t=i/fps;f=i+1
    (start,shot),(end,_)=next((v,w) for v,w in zip(cuts,cuts[1:]) if v[0]<=t<w[0]);u=(t-start)/(end-start);a=phase(shot,u,t)
    h,low,hip,grip,theta=hero_state(a);loc(hero['Move climber'],h)
    step=ease((a-.27)/.5);lift=.07*max(0,sin(step*6*pi))*(0<step<1)
    feet=[(.2+.22*low,.02,lift,0),(-.2-.2*low,-.02,.07*max(0,-sin(step*6*pi))*(0<step<1),0)]
    quat(hero['Hips'],Q(X,.1+.38*low)@Q(Z,-.2*low))
    pose(hero,hip,feet,[grip,V((-.36-.06*low,-.22+.07*low,hip+.25-.1*low))])
    ang(bat,(0,theta,0))
    bpos=flight(a);loc(ball,bpos);ang(ball,(a*9,.4,a*5))
    cheer=ease((a-1.95)/.3)
    face(facesA,.12+.25*low-.3*(shot=='net'),-.12-.1*low+.25*(shot=='net'),0,max(0,1-abs((t+.7)%2.4-1.2)*9),.28*low,.12+.4*cheer)
    # Rival: dinks at -1, lunges late at the ATP, then argues about the net.
    lunge=ease((a-1.25)/.3);q=R0+V((.55,0,0))*lunge
    mad={'protest':ease((t-start-.1)/.35),'rally':1,'name':1,'net':1,'around':ease((t-30.05)/.3)}.get(shot,0)
    melt=shot in ('rally','name');wave=sin(t*9)*mad;talk=mad*abs(sin(t*10))
    loc(rival['Move climber'],q);quat(rival['Move climber'],Q(Z,pi-.35*lunge+(yaw_post-pi+.35*lunge)*mad*(not melt)))
    hand,tilt=rival_dink(a);dip=1-ease((a+.6)/.3);rib=rib0+.06*(1-dip)-.13*lunge*(1-ease((a-1.75)/.2))
    paddle=hand.lerp(V((.2,-.42,.08)),lunge*(1-ease((a-1.75)/.2)))+Z*rib;off=V((-.33,-.25,rib+.25))
    if mad:
        paddle=paddle.lerp(V((.49,-.25,rib+.68+.09*wave)) if melt else V((.24,-.44,rib+.45+.05*wave)),mad)
        off=off.lerp(V((-.473,-.214,rib+.742-.085*wave)) if melt else V((-.45,-.2,rib+.62-.12*wave)),mad)
        tilt=tilt+(.44+.28*wave-tilt)*mad
    ang(other,(0,tilt,0));pose(rival,rib,[(.315,.016,0,0),(-.315,-.024,0,0)],[paddle,off])
    face(facesB,-.1+.12*wave+.3*lunge*(1-mad),-.1+.14*mad,.12*wave,max(0,1-abs((t+.2)%2.14-1.05)*9),.54*mad,max(talk,.9*lunge*(1-mad)*(a<1.9)))
    head=q+Z*(rib+.79)
    key(cam.data,'lens',30 if shot in ('winner','around','rally','clear','dink') else 60 if shot=='protest' else 44)
    if shot=='hook':camera((6.7,.5,.45),(.12,-1,.2),3.5)
    if shot=='winner':camera((4.6,-.8,.2),(.45,.45,.75),6.0)
    if shot=='protest':camera(q+V((0,0,.9)),(.884,.467,.12),7.5)
    if shot=='replay':camera((6.6,0,.45),(1,-.12,.03),2.7)
    if shot=='rally':camera((5.2,0,.8),(.6,.8,.22),5.4)
    if shot=='name':camera((5.9,-.4,0),(.04,.3,1),9.0)
    if shot=='dink':camera((3.4,-.4,.4),(-.6,-.45,.75),7.0)
    if shot=='wait':camera((5.6,1.6,.55),(.75,-.6,.35),3.6)
    if shot=='wider':camera((6.4,1.4,.3),(-.15,1,1.3),5.4)
    if shot=='low':camera(h+V((.25,0,.5)),(1,.2,.18),2.5)
    if shot=='path':camera((7.0,.6,.3),(.15,1,.5),5.0)
    if shot=='below':camera((6.75,.7,.4),(.18,-1,.12),3.4)
    if shot=='clear':camera((5.6,-2.0,0),(-.2,-1,1.1),5.4)
    if shot=='net':camera((6.4,.8,.85),(-.05,-1,.12),3.6)
    if shot=='around':camera((3.9,-.5,0),(-.5,-.5,1),7.4)
    s.frame_set(f)
    for name,p in [('hero',hero),('rival',rival)]:
        try:check_reach(p,f)
        except ValueError as e:err.add((name,shot,str(e).split(': ')[1]))
    row=dict(frame=f,shot=shot,phase=a,cut=start,ball=screen(bpos),post=screen((6.401,0,.94)),base=screen((6.401,0,.03)),tapeA=screen((4.4,0,.914)),tapeB=screen((7.8,0,.914)),
        land=screen(L),B=screen(B),S=screen(S),path=[screen(bez(k/16)) for k in range(17)],inc=[screen(flight(-1+k/12)) for k in range(13)],over=[screen(o) for o in over],
        head=screen(head),hhead=screen(h+Z*(hip+.85)),hip=screen(h+Z*hip),feet=[screen(h+V(k[:3])+Z*.062) for k in feet])
    tracks.extend([row]*2)
tracks=tracks[:N]
print('Unreachable targets:',sorted(err),flush=True)
proof='proof' in sys.argv
if not proof:assert not err
(out/'motion.json').write_text(json.dumps(tracks))
samples=[0,.7,1.6,2.5,3.6,5.6,7.4,9.0,10.6,12.0,13.4,14.6,16.4,18.0,19.6,21.8,22.6,24.4,27.0,30.6]
if proof:s.eevee.taa_render_samples=3;tracks=[tracks[round(t*30)] for t in samples]
(out/'tracks.json').write_text(json.dumps(tracks));s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('angles.blend' if proof else 'ATP.blend')),compress=True)
render_poses()
