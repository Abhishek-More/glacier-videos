import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from paths import dots,put
# Both rivals are bunched on -X, so all of +X is empty. Coral holds the paddle on -X, so that is the hip.
YOU=V((2.0,4.7,0));FOE=V((2.05,-2.75,0));you=add(YOU,you=True);mate=add((4.9,2.9,0),rgb=GREEN);foe=add(FOE,pi,True);foe2=add((.75,-4.3,0),pi,True,AMBER)
HIP=foe.origin+foe.facing@V((.10,-.07,.80));T=.36;TF=.80
feed=aimed(foe2.contact('drive'),you.contact('drive'),TF);shot=hit(you,'drive',HIP,T,incoming=feed,arrival=TF);fly=shot.outgoing
FACE=foe.origin+foe.facing@V((.0,-.42,1.47));high=aimed(you.contact('drive'),FACE,T)
pop=aimed(HIP,(2.65,-1.35,RADIUS),.62);TP=bounce(pop)
NET=next(k/480 for k in range(1,300) if fly.at(k/480)[0].y<0)
print('info pace',shot.pace,'net',fly.at(NET)[0].z,'hip',tuple(HIP),'pop',TP,tuple(pop.at(TP)[0]),flush=True);assert .90<fly.at(NET)[0].z<1.2
OK=(.10,1,.22);NO=(1,.10,.07)
good=dots(fly,.03,T-.02,OK,.03,.27);bad=dots(high,.03,T-.01,NO,.03,.22);empty=zone(3.08,6.05,-6.65,-2.16,LIME)
def bone(p,n):
    bpy.context.view_layer.update();r=p.objects['Climber | rig'];return r.matrix_world@r.pose.bones[n].head
def hip():return bone(foe,'thigh_L')+foe.facing@V((.04,-.08,-.01))
def jam(p,f,t,w,tug=0,eyes=None):
    """Folded over the hip, hand trapped at the chest, elbow straight down on the ribs. tug is a failed swing."""
    q=f/fps*2.7;b=sin(q);c=cos(1.6*q);hips=V((-.13*w+.02*b,.13*w,.80-.07*w+.01*c));grip=READY_GRIP.lerp(V((.27+.05*tug,-.27-.05*tug,1.10+.02*c)),w);free=OFF_HAND.lerp(V((-.50,-.30,1.30+.03*b)),w)
    r=p._bake(f,STAND,hips,(-.18+.16*tug)*w+.04*b,.16+.26*w,grip,Q(Z,-.3*tug*w)@Q(Y,.55+.30*w),free,(.10+.14*tug)*w,'ready',t,eyes if eyes is not None else ball.location)
    if w>0:key(p.objects['Elbow guide.L'],f,(hips+V((.62,.22,.21))).lerp(hips+V((.24,.30,-.35)),w))
    return r
def motion(j,t,f,u,q):
    m={};foe.origin=FOE.copy();foe2.origin=V((.2,-6.3,0)) if j in('low','face') else V((.75,-4.3,0));mate.origin=V((4.9,2.9,0));show(empty,j in('open','swing'),f);put(good,j in('low','target','face'),f);put(bad,j=='face',f)
    # The clock is time since your drive. After it lands on the hip a new clip shows the ball popping off.
    popped=j in('good','legal','shot','stuck','cant','smart','end')
    if popped:path=pop.bake(ball,t-T,f);flight=(pop,t-T)
    elif t<0:path=feed.bake(ball,TF+t,f);flight=(feed,TF+t)
    else:path=fly.bake(ball,t,f);flight=(fly,t)
    if flight[1]<=0:flight=(None,0)
    if j in('open','swing','hip','low','target','aim'):m.update([you.stroke('drive',t,f,watch=ball.location,pace=shot.pace)])
    if j in('open','hip'):m.update([jam(foe,f,t,.55*ease((t-T+.07)/.07))])
    elif j=='legal':m.update([jam(foe,f,t,.55+.45*ease(u*3))])
    elif j=='shot':m.update([jam(foe,f,t,1-.35*ease((u-.5)*2),0)]);look(foe,f,ball.location,HIP,ease((u-.35)*4))
    elif j=='stuck':m.update([jam(foe,f,t,1,sin(7*q))]);look(foe,f,bone(foe,'lowerarm_L'))
    elif j=='cant':m.update([jam(foe,f,t,1,1.5*sin(9*q))]);look(foe,f,ball.location)
    elif j=='face':m.update([jam(foe,f,t,.35)]);look(foe,f,(2.4,1,1.6),nod=-.12)
    elif j=='smart':
        m.update([stand(foe,f,t,'protest',ease(u*4+.3)),stand(foe2,f,t,'shrug',ease((u-.4)*3))]);look(foe,f,YOU+Z*1.4);look(foe2,f,foe.origin+Z*1.4,YOU+Z*1.4,ease((u-.45)*4))
    if j=='shot':m.update([stand(foe2,f,t,'slack',.8)]);look(foe2,f,ball.location,head(foe),ease((u-.4)*4))
    if j=='good':
        eye=V(camera(j,t,u)[0]);m.update([stand(you,f,t,'slack',.7)]);look(you,f,FOE+Z,eye,ease(u*4-.2),nod=.20*sin(pi*max(0,min(1,(u-.3)/.6)))**2)
    if j=='end':
        w=ease((u-.12)*3);eye=V(camera(j,t,u)[0]);mate.origin=YOU+V((1.25,.25,0));m.update([stand(you,f,t,'shrug',w)]);look(you,f,FOE+Z,eye,ease((u-.05)*4))
        m.update([stand(mate,f,t,'slack',.85)]);look(mate,f,head(you),eye,ease((u-.6)*4))
    for p in players:
        if p.paddle.name not in m:m.update([stand(p,f,t)])
    props.mouth(foe,f,'open',{'legal':.5,'cant':.8,'face':.8,'smart':.35+.6*abs(sin(9*q))}.get(j,0))
    return m,path,*flight
def camera(j,t,u):
    if j=='open':return (3.35,1.5,2.4),(2.78,-3.4,.62),23.5
    if j=='swing':return YOU+V((-1.5,-3.3,1.1)),YOU+V((.30,-.5,.93)),30
    if j=='hip':return FOE+V((-1.25,2.7,1.05)),FOE+V((-.05,0,.93)),38
    if j=='good':return YOU+V((.2,-2.7,1.35)),YOU+V((.02,0,1.12)),42
    if j=='legal':return FOE+V((-1.5,3.0,1.2)),FOE+V((.02,.1,.95)),40
    if j=='shot':return (2.7,1.2,1.75),(1.75,-3.0,.35),29
    if j=='aim':  # The only moving camera: it closes in on the hip.
        e=ease(u);return (FOE+V((-.5,4.0,1.2))).lerp(FOE+V((-.45,2.85,1.05)),e),(FOE+V((0,0,.92))).lerp(FOE+V((-.03,0,.97)),e),42
    if j=='stuck':return FOE+V((-1.9,1.3,1.2)),FOE+V((-.05,.05,1.07)),39
    if j=='cant':return FOE+V((.25,4.2,1.8)),FOE+V((-.16,.1,.66)),39
    if j=='low':return (6.8,-.7,1.35),(2.4,-1.3,.80),27
    if j=='target':return (2.75,1.3,1.5),(2.0,-2.75,.80),46
    if j=='face':return (1.2,2.3,1.6),(1.83,-2.75,1.02),58
    if j=='smart':return (1.9,1.3,1.4),(1.55,-3.0,1.0),36
    return YOU+V((.7,-3.8,1.3)),YOU+V((.46,0,.98)),32
def marks(j,t,u):
    if j=='open':return dict(open=[V((4.2,-4.2,.0))],hip=[hip()])
    if j in('hip','aim','target'):return dict(hip=[hip()])
    if j=='stuck':return dict(elbow=[bone(foe,'lowerarm_L')])
    return {}
shots=[(0,'open',T-.08,T-.006),(6,'swing',-.05,.07,[0]),(11,'hip',T-.09,T+.0001,[T]),(14,'good',T+.12,T+.3),(15,'legal',T+.004,T+.26),(17,'shot',T+.30,T+TP+.18,[T+TP]),
 (24,'aim',-.45,-.05),(32,'stuck',T+.3,T+.6),(39,'cant',T+.24,T+TP+.08,[T+TP]),(43,'low',.09,T-.02),(46,'target',T-.17,T-.012),(51,'face',.02,.07),
 (55,'smart',T+TP+.1,T+TP+.35),(60,'end',T+TP+.1,T+TP+.35)]
shoot(shots,motion,camera,marks)
