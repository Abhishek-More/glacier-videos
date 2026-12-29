import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from paths import dots,put
from pickleball import netheight
# One contact point by the sideline and two dinks from it: straight into the tape, then crosscourt over the middle. The last rally is played from FIN.
SIDE=V((5.30,2.66,0));FIN=V((4.45,2.66,0));COR=V((5.25,-2.72,0));AMB=V((1.25,-2.72,0));FAR=V((.45,-2.72,0));MATE=V((1.35,2.95,0));GONE=V((40,0,0));TURN=-.80
you=add(SIDE,you=True);mate=add(MATE,rgb=GREEN);foe=add(COR,pi,True);foe2=add(AMB,pi,True,AMBER)
P=you.contact('dink');MID=3.048;TF=.85;feed=aimed(foe.contact('dink'),P,TF)
# The ball meets the top edge of the tape. Reflect it there with little spring; the rebound starts a new path on a cut.
TAPE=netheight(P.x);NORMAL=V((0,.031,.020)).normalized();CLIP=V((P.x,.011+RADIUS*NORMAL.y,TAPE+RADIUS*NORMAL.z));TC=.43
bad=hit(you,'dink',CLIP,TC,incoming=feed,arrival=TF);v=bad.outgoing.at(TC-1e-6)[1];fall=Flight(CLIP,v-1.22*v.dot(NORMAL)*NORMAL)
you.facing=Q(Z,TURN);you.origin+=P-you.contact('dink');you.origin.z=0;DIAG=you.origin.copy()
slope=(P.x-MID)/P.y;LAND=V((MID-1.25*slope,-1.25,RADIUS));TG=.82;good=hit(you,'dink',LAND,TG,incoming=feed,arrival=TF);TB=bounce(good.outgoing);lofted=aimed(P,LAND,1.22)
you.facing=Q();you.origin=FIN.copy();foe2.origin=FAR.copy();TA=1.0;wide=aimed(foe2.contact('dink'),you.contact('dink'),TA);E=you.contact('dink');OPEN=V((E.x,-1.25,RADIUS));TS=.80
last=hit(you,'dink',OPEN,TS,incoming=wide,arrival=TA);TL=bounce(last.outgoing)
def over(p):
    k=next(k for k in range(1,900) if p.at((k-1)/480)[0].y*p.at(k/480)[0].y<=0);return k/480
OG,OH,OS=over(good.outgoing),over(lofted),over(last.outgoing);G=good.outgoing.at(OG)[0]
print('info P',tuple(P),'clip',tuple(CLIP),'rebound',fall.launch[1],'floor',bounce(fall),'pace',bad.pace,good.pace,last.pace,'over middle',OG,tuple(G),'lofted',lofted.at(OH)[0].z,'last',last.outgoing.at(OS)[0].z,'diag',tuple(DIAG),flush=True)
assert abs(G.x-MID)<.05 and .06<G.z-RADIUS-netheight(G.x)<.25 and CLIP.y>0
GO=(.55,1,.04);SUN=(1,.55,.05);BAD=(1,.13,.09);PINK=(1,.10,.42);AREA=(.24,.08,.50)  # The lime ball has to show against the floor marks.
def ribbon(a,b,rgb,w=.10):
    """A flat line on the court that can grow from a to b."""
    a,b=V(a),V(b);o=zone(0,1,-w/2,w/2,rgb);m=o.data.materials[0].node_tree;n=m.nodes;e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*rgb,1)
    m.links.new(e.outputs[0],next(x for x in n if x.type=='OUTPUT_MATERIAL').inputs[0]);o.location=a;o.rotation_euler.z=atan2(b.y-a.y,b.x-a.x);o['length']=(b-a).length;return o
def grow(o,g,f):o.location.z=.005 if g>0 else -.4;o.scale.x=max(.001,g)*o['length'];o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='scale',frame=f)
K=2.134;FROM=(P.x,K,0);S1=(P.x,-K,0);D1=(MID-K*slope,-K,0);assert 0<D1[0]<MID
straight=ribbon(FROM,S1,SUN);diagonal=ribbon(FROM,D1,PINK);roomS=ribbon((P.x,-.05,0),S1,SUN,.34);roomD=ribbon((MID-.05*slope,-.05,0),D1,PINK,.34)
print('info feet',2*K/.3048,2*hypot(P.x-MID,K)/.3048,flush=True)
lane=ribbon((E.x,2.05,0),OPEN,GO,.09);opposite=zone(.06,MID,-2.08,-.06,AREA);space=zone(E.x-.85,6.04,-2.08,-.06,AREA)
lowpath=dots(good.outgoing,.04,TB-.02,GO,.045,.2);highpath=dots(lofted,.04,bounce(lofted)-.02,BAD,.045,.2)
def brows(p,f,w):
    """Inner ends up: concerned. w 0 is the resting face."""
    for o in next(o for o in p.head[0].children if o.name.startswith('Face')).children:
        if o.name.startswith('Brow'):o.rotation_euler.y=.5*w*(1 if o.location.x>0 else -1);o.location.z=.018+.016*w;o.keyframe_insert(data_path='rotation_euler',frame=f);o.keyframe_insert(data_path='location',frame=f)
NET={'whole','edge','sides','middle','mid'};HIT={'straight','into'};FELL={'clip','drop'};END={'go','moves','space','land'};SLIDE=V((-2.15,0,0))
def motion(j,t,f,u,q):
    m={};final=j in END;fix=j in HIT|FELL|NET
    you.facing=Q() if final or fix else Q(Z,TURN);you.origin=(FIN if final else SIDE if fix else DIAG).copy()
    mate.origin=(GONE if j in('low','room','whole') else V((1.95,2.95,0)) if j=='middle' else MATE).copy();foe2.origin=(GONE if j in NET|{'over','part','straight','into','drop','inside','side'} else FAR if final else AMB).copy();foe.origin=(GONE if j in NET|{'over','part','clip','into','drop','low'} else V((4.75,-2.72,0)) if final else COR).copy()
    show(opposite,j in('aim','side'),f);show(space,j in('space','land'),f);put(lowpath,j=='low',f);put(highpath,j=='low',f)
    grow(straight,ease(u*3) if j=='longer' else 0,f);grow(diagonal,ease((u-.3)*2.2) if j=='longer' else 0,f);grow(roomS,ease(u*3.5) if j=='room' else 0,f);grow(roomD,ease((u-.25)*2.5) if j=='room' else float(j=='inside'),f);grow(lane,ease(u*2.5) if j=='go' else float(j=='space'),f)
    # The clock is time since your dink. After the tape it is time since the ball touched it.
    if j in FELL|NET:
        path=fall.bake(ball,t,f);flight=(fall,t)
        if j in FELL:m.update([you.stroke('dink',TC+.6*t,f,watch=ball.location,pace=bad.pace)])
        else:m.update([stand(you,f,t)]);look(you,f,ball.location,(MID,0,.88),ease(u*3) if j=='whole' else 1)
    else:
        into,arrive,out_=(wide,TA,last) if final else (feed,TF,bad if j in HIT else good)
        path=into.bake(ball,arrive+t,f) if t<0 else out_.outgoing.bake(ball,t,f);flight=(into,arrive+t) if t<0 else (out_.outgoing,t)
        if t<.66:m.update([you.stroke('dink',t,f,watch=ball.location,pace=out_.pace)])
        if t<-.35:
            p=foe2 if final else foe;m.update([p.stroke('dink',arrive+t,f,watch=ball.location)])
    if final:
        m.pop(foe.paddle.name,None);m.update([shuffle(foe,1.15*u if j=='moves' else 1.6+t,f,SLIDE,3,1.05)])
    if flight[1]<=0:flight=(None,0)
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    brows(you,f,.9 if j in FELL|NET else 0);props.mouth(you,f,'open',.55 if j in FELL else 0)
    for n in('Toe edge.L','Toe edge.R'):assert you.objects[n].matrix_world.translation.y>2.134,(j,n)
    return m,path,*flight
def camera(j,t,u):
    if j=='clip':return (5.30,-1.05,1.13),(5.60,.6,.98),30
    if j=='straight':return (6.75,5.2,2.3),(5.42,.7,.55),32
    if j in('into','drop'):return (7.35,.62,1.10),(5.7,.20,.80),27
    if j in('whole',):return (-2.6,-3.0,1.5),(2.2,.1,.70),28
    if j=='edge':return (5.75,-3.0,.95),(5.70,0,.60),34
    if j in('sides','mid'):return (MID,-9.5,3.7),(MID,0,.80),26
    if j=='middle':return (MID,-3.0,.95),(MID,0,.60),34
    if j=='cross':return DIAG+V((-2.0,-2.3,1.1)),DIAG+V((-.05,-.2,.80)),30
    if j=='over':return (2.3,-4.2,1.35),(3.72,.6,.90),27
    if j=='part':return (3.6,-1.75,1.10),(MID,0,.88),32
    if j=='longer':return (3.45,7.4,10.4),(3.45,.15,0),35
    if j=='room':return (3.15,3.4,8.0),(3.15,-.9,0),31
    if j=='inside':return (3.7,-5.0,2.1),(1.95,-.8,.25),30
    if j=='aim':return DIAG+V((1.7,1.6,2.7)),(3.1,-.4,.25),28
    if j=='side':return (-2.4,-.55,1.25),(1.5,-1.0,.35),30
    if j=='low':return (-1.1,5.4,1.05),(3.2,.18,1.05),29
    if j=='go':return FIN+V((1.5,-2.7,1.15)),FIN+V((.1,-.2,.82)),32
    if j=='moves':e=ease(u);return (6.2,7.2-.5*e,2.6),(4.98,-1.6,.65),32  # The only moving camera: a slow push in.
    if j=='space':return (5.6,6.9,4.7),(4.88,-1.0,.30),32
    return (4.7,-6.8,2.2),(5.92,-1.3,.5),27
def marks(j,t,u):
    r={};h=netheight(0)
    if j in NET:
        r['level']=[V((0,0,h)),V((6.096,0,h))];r['sag']=[V((x*6.096/40,0,netheight(x*6.096/40))) for x in range(41)]
        r['left'],r['right'],r['mid']=[[V((x,0,.01)),V((x,0,netheight(x)))] for x in (0,6.096,MID)]
    if j in('over','part'):r['mid']=[V((MID,0,.01)),V((MID,0,netheight(MID)))];r['sag']=[V((MID-.9+.045*k,0,netheight(MID-.9+.045*k))) for k in range(41)]
    if j=='longer':r['s']=[V((P.x,-1.1,0))];r['d']=[V((MID-1.1*slope,-1.1,0))]
    if j=='room':r['s']=[V((P.x,-1.1,0))];r['d']=[V((MID-1.1*slope,-1.1,0))]
    if j=='low':r['lo']=[good.outgoing.at(OG)[0]];r['hi']=[lofted.at(OH)[0]];r['tape']=[V((MID,0,netheight(MID)))]
    if j=='moves':r['gap']=[V((E.x,-1.1,0))]
    return r
F=bounce(fall)
shots=[(0,'clip',0,.13),(2,'straight',-.09,TC-.07,[0]),(4,'into',TC-.145,TC-.012),(7,'drop',0,.45),
 (10,'whole',.46,F+.10,[F]),(14,'edge',F+.11,F+.30),(18,'sides',F+.31,F+.40),(21,'middle',F+.41,F+.46),(24,'mid',F+.47,F+.54),
 (27,'cross',-.30,.16,[0]),(31,'over',.14,OG+.10),(36,'part',OG-.07,OG+.07),
 (38,'longer',-.80,-.30),(43,'room',-.29,-.10),(48,'inside',OG+.02,TB+.16,[TB]),
 (55,'aim',-.10,.22,[0]),(58,'side',OG+.04,TB+.20,[TB]),(63,'low',.13,TB-.02),
 (68,'go',-.20,.10,[0]),(71,'moves',-TA+.02,-.22),(79,'space',-.05,TL-.18,[0]),(83,'land',TL-.20,TL+.24,[TL])]
shoot(shots,motion,camera,marks)
