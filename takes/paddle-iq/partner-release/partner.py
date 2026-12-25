# Partner kitchen fault. Builds the shared Erne court and cast, then animates this take.
from pathlib import Path
exec((Path(__file__).resolve().parent.parent/'erne-silent'/'scene.py').read_text().split("exec((out/'take.py')")[0])
book.location.z=-5  # Rulebook stays parented to the partner, out of frame.
fps=30;proof='proof' in sys.argv
words=json.loads((out/'words.json').read_text());w=[x['start'] for x in words['words']]
N=math.ceil(round(words['duration']*fps,6))
cuts=[(0,'hook'),(w[9],'volley'),(w[18],'fall'),(w[23],'grab'),(w[28],'reflex'),(w[30],'feet'),(w[41],'his'),(w[46],'rule'),(w[63],'dead'),(w[70],'fix'),(w[83],'save'),(w[87],'string'),(N/fps,'end')]
s.frame_start=1;s.frame_end=N
def key(o,prop,value):
    setattr(o,prop,value);o.keyframe_insert(data_path=prop,frame=f)
def loc(o,x):key(o,'location',x)
def ang(o,x):key(o,'rotation_euler',x)
def quat(o,q):key(o,'rotation_quaternion',q)
def sat(x):return min(1,max(0,x))
def ease(x):return sat(x)**2*(3-2*sat(x))
def blend(x,keys):
    for (a,v),(b,u) in zip(keys,keys[1:]):
        if x<b:return v+(u-v)*ease((x-a)/(b-a))
    return keys[-1][1]
def face(rig,yaw,tilt,roll,blink,frown,talk):
    sw,neutral,eyes,brows,mouth=rig
    m=eyes[0].parent.rotation_quaternion
    quat(sw,neutral@m@Q(Z,yaw-.115)@Q(X,tilt)@Q(Y,roll)@m.inverted())
    for side,eye,brow in zip((-1,1),eyes,brows):
        key(eye,'scale',(1,1,1-.92*blink));ang(brow,(0,-side*frown,side*.33))
    key(mouth,'scale',(.024,.009,.006+.027*talk))
def reach(base,target,most=.5):
    d=V(target)-base;return base+d*min(1,most/max(d.length,1e-6))
def pose(p,hip,lean,side,feet,hands):
    # hip: local hip vector. lean tips the torso toward the net, side rolls it toward +x.
    loc(p['Hips'],hip);quat(p['Hips'],Q(Y,side)@Q(X,lean))
    for k,sd in enumerate('LR'):
        x,y,z,tilt=feet[k];o=p['Pivot.'+sd];loc(o,(x,y,z));quat(o,Q(Z,.15 if not k else -.16)@Q(X,tilt))
        loc(p['Grip.'+sd],hands[k]);loc(p['Elbow guide.'+sd],(.64 if not k else -.64,hip[1]+.24,hip[2]+.16))
        loc(p['Knee guide.'+sd],(.37 if not k else -.37,hip[1]-.73,hip[2]-.38))
def shoulder(hip,lean,side,sign):return V(hip)+Q(Y,side)@Q(X,lean)@V((sign*.2,0,.47))
def screen(pt):
    v=world_to_camera_view(s,cam,V(pt));return (round(1080*v.x),round(1920*(1-v.y)))
def camera(center,direction,distance):
    d=V(direction).normalized();loc(cam,V(center)+d*distance*(1-.047*u));quat(cam,(-d).to_track_quat('-Z','Y'))
def center(o):return o.matrix_world@(sum(map(V,o.bound_box),V())/8)
# Fabric tents: stretched shirt and stretched waistband, each with an inverted-hull outline.
outline=hero['Pip | kit'].data.materials[5]
def tent(name,mat,r0,r1):
    rings=[(0,r0),(.18,r0*.78),(1,r1)];parts=[]
    for m,grow,flip in ((mat,0,False),(outline,.011,True)):
        v=[(cos(2*pi*k/16)*(r+grow),sin(2*pi*k/16)*(r+grow),z) for z,r in rings for k in range(16)]+[(0,0,1+grow)]
        fs=[(j*16+k,j*16+(k+1)%16,(j+1)*16+(k+1)%16,(j+1)*16+k) for j in range(2) for k in range(16)]+[(32+k,32+(k+1)%16,48) for k in range(16)]
        if flip:fs=[tuple(reversed(x)) for x in fs]
        o=geom(name,v,fs,m);o.rotation_mode='QUATERNION';parts.append(o)
    return parts
shirt=tent('Stretched shirt',rival['Pip | kit'].data.materials[3],.1,.034)
shorts=tent('Stretched waistband',hero['Pip | kit'].data.materials[0],.085,.032)
def stretch(parts,a,b,on):
    d=V(b)-V(a);a=V(a)-d.normalized()*.06;d=V(b)-a
    for o in parts:
        loc(o,a);quat(o,d.to_track_quat('Z','Y'));key(o,'scale',(1,1,d.length) if on else (.001,)*3)
bow=node('Drawstring',None,hero['Hips'],(0,-.14,.07));bow.scale=(1.5,)*3
for sign in (-1,1):
    bpy.ops.mesh.primitive_torus_add(major_radius=.03,minor_radius=.0085,major_segments=20,minor_segments=8)
    lp=bpy.context.object;lp.data.materials.append(paper);lp.parent=bow;lp.location=(sign*.032,0,.006);lp.rotation_euler=(pi/2,0,0);lp.scale=(1,.75,1)
    box('Cord',(sign*.017,-.004,-.05),(.011,.011,.085),paper,bow).rotation_euler.y=sign*.25
orb('Knot',(0,-.004,0),.013,paper,bow)
H=V((2.4,2.5,0));P=V((1.2,2.62,0));P2=V((2.85,3.25,0))
B_rest=V((1.05,-5.7,.061))
def hero_state(a,fix):
    # a: 0 ready, .3 volley contact, 1 tipped over the line, 2 full lean. In the fix the waistband holds a=2.
    tip=ease((a-.32)/.68);more=ease((a-1.25)/.75);wob=.025*sin(7.3*f/fps)*more
    lean=.1+.42*tip+.14*more+wob;hip=V((0,-.03-.36*tip-.1*more,.87-.08*tip-.03*more))
    side=-.05*more if not fix else 0
    sL=shoulder(hip,lean,side,1);sR=shoulder(hip,lean,side,-1)
    swing=blend(a,[(0,-1),(.3,0),(.45,.6),(1,1)])
    paddle=reach(sL,sL+V((.22+.12*abs(swing),-.2-.3*(1-abs(swing)),-.1+.32*max(0,swing)))+V((.06*sin(f*.42),0,.08*sin(f*.37)))*tip)
    flail=reach(sR,sR+V((-.3-.1*sin(f*.5),-.25,.22+.15*sin(f*.55))),.42)
    return hip,lean,side,sL,sR,paddle,flail,tip,more
row=None;tracks=[];err=set()
for i in range(0,N,2):
    t=i/fps;f=i+1
    (start,shot),end=next((v,x[0]) for v,x in zip(cuts,cuts[1:]) if v[0]<=t<x[0]);u=(t-start)/(end-start)
    fix=shot in ('fix','save','string')
    # Fault timeline
    if shot=='hook':a=1.9+.1*ease(t/2)
    elif shot=='volley':a=blend(t,[(w[9],0),(w[11],.3),(w[16],.36),(w[18],.5)])
    elif shot=='fall':a=blend(t,[(w[18],.5),(w[23],1)])
    elif shot=='grab':a=blend(t,[(w[23],1),(w[25]+.3,1.3),(w[28],1.55)])
    elif shot=='reflex':a=blend(t,[(w[28],1.55),(w[29],2)])
    elif not fix:a=2
    else:a=blend(t,[(w[73],0),(w[78],.95),(w[81]+.1,1.25),(w[82]+.2,2)])
    hip,lean,side,sL,sR,paddle,flail,tip,more=hero_state(a,fix)
    # Fault: partner anchor on his +x flank. Fix: partner behind, both feet outside.
    if not fix:
        Pm=P;grabbed=ease((a-1.05)/.25);pull=ease((a-1.2)/.8)
        phip=V((.03*pull,-.28,.8-.02*pull));plean=.2+.18*pull;pside=-.2*pull
        pfeet=[(.22,-.72,0,0),(-.2,.05,0,.25*pull)]
        anchorL=phip+Q(Y,pside)@Q(X,plean)@V((.2,-.02,.33));A=Pm+anchorL
        sRw=H+sR;target=reach(sRw,A,.5);free=flail+H
        hand=(free.lerp(target,grabbed))-H
        pps=shoulder(phip,plean,pside,1);ppaddle=reach(pps,pps+V((.15,-.25,.25+.15*pull)))
        pps=shoulder(phip,plean,pside,-1);pfree=reach(pps,pps+V((-.25-.15*pull,-.1,.05+.3*pull*abs(sin(f*.5)))),.42)
        hhands=[paddle,hand];phands=[ppaddle,pfree]
    else:
        Pm=P2;caught=ease((a-1.05)/.3)
        phip=V((0,-.3*ease((a-.6)/.6),.85-.06*caught));plean=.15+.45*ease((a-.6)/.6);pside=0
        pfeet=[(.2,-.05,0,0),(-.2,.12,0,.2*caught)]
        W=H+hip+Q(X,lean)@V((0,.13,.06))
        pR=shoulder(phip,plean,pside,-1)+Pm;grip=reach(pR,W+V((0,.1,0)),.5)
        hold=grip-Pm;idle=shoulder(phip,plean,pside,-1)+V((-.1,-.3,-.15))
        pfree=idle.lerp(hold,caught)
        pps=shoulder(phip,plean,pside,1);ppaddle=reach(pps,pps+V((.25,-.15,.1)))
        hand=flail
        if shot in ('save','string'):
            c=blend(t,[(w[83],0),(w[85],.25),(w[86],1)]);paddle=reach(sL,sL+V((.15+.2*c,-.4,.15+.25*c)))
        hhands=[paddle,hand];phands=[ppaddle,pfree]
    loc(hero['Move climber'],H);loc(rival['Move climber'],Pm)
    pose(hero,hip,lean,side,[(.2,.02,0,0),(-.2,.1,0,.35*tip)],hhands)
    pose(rival,phip,plean,pside,pfeet,phands)
    swing=blend(a,[(0,-.4),(.3,.2),(1,.5)]);ang(bat,(0,swing,0));ang(other,(0,.4,0))
    talk=abs(sin(t*9));blink=max(0,1-abs((t+.2)%2.3-1.15)*9)
    if shot=='string':face(facesA,.25,-.45,0,0,-.5,.8)
    elif fix and shot=='save':face(facesA,.2,-.1,0,0,.3,.2)
    else:face(facesA,-.25*more+.15*tip,-.05-.45*tip,.1*more,blink*(1-tip),.28-.75*tip,.15+.6*tip*(.6+.4*talk))
    alarm=ease((a-1.1)/.3)
    face(facesB,.2*alarm if not fix else -.25,.1*alarm,0,blink,-.4*alarm if not fix else .35*caught,.8*alarm if not fix else .3)
    # Ball
    contact=w[11];hit=H+V((.75,-.75,1.35))
    if shot=='hook':bpos=hit.lerp(V((1.4,-4.2,.15)),.42+.2*t/2.5)+Z*.9*(1-abs(.42+.2*t/2.5-.5)*2)
    elif shot in ('volley','fall','grab','reflex'):
        if t<contact:x=sat((t-w[9])/(contact-w[9]));bpos=V((1.6,-4.5,1.0)).lerp(hit,x)+Z*.9*x*(1-x)
        else:
            x=(t-contact)/.75
            if x<=1:bpos=hit.lerp(V((1.3,-4.6,.061)),x)+Z*1.0*x*(1-x)
            else:y=min(x-1,2.2);bpos=V((1.3,-4.6,.061)).lerp(B_rest,y/2.2)+Z*.35*max(0,sin(pi*min(1,y/.8)))*(1-y/2.2)
    elif shot=='save':
        sc=w[85];x=(t-sc)
        bpos=(V((2.0,-4.0,.9)).lerp(H+V((.8,-1.05,1.45)),sat((t-w[83])/(sc-w[83])))) if x<0 else (H+V((.8,-1.05,1.45))).lerp(V((1.0,-5.0,.3)),sat(x/.9))+Z*.5*sat(x/.9)*(1-sat(x/.9))
    elif shot=='string':bpos=V((2,-9,.061))
    else:bpos=B_rest
    loc(ball,bpos);ang(ball,(t*5,.4,t*3))
    # Cameras
    mid=(H+P)/2
    if shot=='hook':camera(mid+V((.05,-.3,1.0)),(.75,-1,.3),3.7)
    if shot=='volley':camera(V((1.65,1.6,1.05)),(.5,1,.55),5.1)
    if shot=='fall':camera(H+V((0,-.3,.75)),(1,-.18,.22),2.9)
    if shot=='grab':camera(V((1.7,2.25,1.15)),(.12,-1,.32),2.3)
    if shot=='reflex':camera(V((1.95,2.15,1.15)),(.35,-1,.22),2.5)
    if shot=='feet':camera(H+V((-.05,-.15,.05)),(.2,1,.95),1.75)
    if shot=='his':camera(P+V((.22,-.6,.05)),(-.5,-.9,.9),1.6)
    if shot=='rule':camera(mid+V((0,-.2,.5)),(.75,-.4,1),4.3)
    if shot=='dead':camera(B_rest+V((.1,0,.25)),(.25,-1,.32),1.7)
    if shot=='fix':camera(V((2.6,2.75,.85)),(.85,-1,.42),4.1)
    if shot=='save':camera(H+V((.1,-.45,1.0)),(.45,-1,.18),3.1)
    if shot=='string':camera(H+hip+V((-.12,.05,.45)),(.6,-1,.4),3.05)
    s.frame_set(f)
    if not fix:stretch(shirt,A,H+hand,grabbed>0);stretch(shorts,V(),V((0,0,1)),False)
    else:stretch(shirt,V(),V((0,0,1)),False);stretch(shorts,W,Pm+pfree,caught>0)
    s.frame_set(f)
    for name,p in [('hero',hero),('partner',rival)]:
        try:check_reach(p,f)
        except ValueError as e:err.add((name,shot,str(e).split(': ')[1]))
    head=lambda p:screen(p['Head | swivel'].matrix_world.translation)
    row=dict(frame=f,shot=shot,cut=start,a=a,ball=screen(bpos),
        feet=[screen(center(hero[n])) for n in ('Climbing shoe','Climbing shoe.001')],
        pfeet=[screen(center(rival[n])) for n in ('Climbing shoe','Climbing shoe.001')],
        line=[screen((x,2.134,.01)) for x in (.03,6.07)],ahead=screen(H+V((0,-1.1,0))),
        head=head(hero),phead=head(rival),hand=screen(hero['Grip.R'].matrix_world.translation),
        anchor=screen(A) if not fix else None,ptorso=screen(Pm+phip+V((0,0,.25))),
        waist=screen(W) if fix else None,pgrip=screen(rival['Grip.R'].matrix_world.translation),
        bow=screen(bow.matrix_world.translation))
    tracks.extend([row]*2)
print('Unreachable targets:',sorted(err),flush=True)
if not proof:assert not err
(out/'motion.json').write_text(json.dumps(tracks[:N]))
samples=[0,1.2,2.9,3.6,4.6,5.6,6.9,8.4,10.6,12.5,13.9,17.4,19.3,20.6,22.8,24.6,25.6,27.0,28.7,N/fps-.05]
if proof:
    r.resolution_percentage=34;s.eevee.taa_render_samples=3
    tracks=[tracks[round(x*30)] for x in samples]
(out/'tracks.json').write_text(json.dumps(tracks));s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Partner.blend'),compress=True)
render_poses()
