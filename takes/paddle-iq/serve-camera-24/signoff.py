from pathlib import Path
folder=Path(__file__).resolve().parent
source=folder.parent/'erne-silent'
exec((source/'scene.py').read_text().split("exec((out/'take.py')")[0])
template=(source/'take.py').read_text();exec(template[template.index('def key('):template.index('def path_of_hero')])
loc0=(1.42,3.7,0)
hero['Move climber'].location=loc0;rival['Move climber'].location=(4,-4,0);book.location=(0,0,-4)
bat.rotation_euler.y=.32
facesA[-1].hide_render=True
for k in range(15):
    x=(k-7)*.0052;z=-.064+.014*((k-7)/7)**2
    orb('Smile',(x,-sqrt(.184**2-x*x-z*z)-.001,z),.0052,ink,facesA[-1].parent)
out=folder/'outro';out.mkdir(exist_ok=True)
r.fps=24
N=round(2.133333*r.fps);s.frame_start=1;s.frame_end=N;tracks=[];s.eevee.taa_render_samples=9
for i in range(N):
    f=i+1;t=i/r.fps;u=i/N
    squat=.055*sin(pi*min(1,t/.5))-.014*sin(6*t);hips=.897-squat
    toss=sat((t-.16)/1.03);swing=sin(pi*toss);palm=V((-.357-.046*swing,-.318-.048*swing,hips+.342+.095*sin(2*pi*toss)+.062*ease((t-1.2)/.4)))
    pose(hero,hips,[(.245,0,0,0),(-.245,0,0,0)],[(.327,-.303,hips+.397+.034*sin(t*7)),palm]);ang(bat,(0,.318+.14*sin(5*t),-.22+.13*sin(4*t)))
    face(facesA,-.36*ease(t/.35)+.36*ease((t-.68)/.54)+.085,-.14-.38*swing,.115*sin(t*5),0,.03,0)
    key(facesA[2][0],'scale',(1,1,1-.94*max(0,1-abs(t-1.46)/.127)))
    loc(ball,V(loc0)+palm+V((-.006+.056*swing,-.005,.119+.539*swing)));ang(ball,(t*3,.23,t*5))
    camera(V(loc0)+V((.018,-.184,1.492)),(.096,-1,.125),2.71)
    s.frame_set(f);check_reach(hero,f);tracks.append({'frame':f})
proof='proof' in sys.argv
if proof:
    tracks=tracks[::10];r.resolution_percentage=32;s.eevee.taa_render_samples=3
(out/'tracks.json').write_text(json.dumps(tracks));s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/('preview.blend' if proof else 'Follow.blend')),compress=True);render_poses()
