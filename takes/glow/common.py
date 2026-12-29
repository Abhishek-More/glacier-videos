"""Shared set, props and bake loop for Glow Theory takes. Each animate.py defines shots and pose(shot, t, u, frame, q)."""
from pathlib import Path
from math import pi,sin,cos,ceil,exp
import json,random,sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parent;name,mode=sys.argv[-2:];proof=mode=='proof';out=ROOT/name
sys.path.insert(0,str(ROOT.parents[1]/'blender'))
from bathroom import *
from climbing import Y,ease
from frames import render_poses
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;cam,dial,wall=bathroom();fps=s.render.fps;pip=Pip()
meta=json.loads((out/'words.json').read_text());starts=[w['start'] for w in meta['words']];N=s.frame_end=ceil((meta['duration']+.65)*fps)
AWAY=V((0,0,-30))
span=lambda u,a,b:max(0,min(1,(u-a)/(b-a)))

def show(o,frame,on):
    for q in [o,*o.children_recursive]:
        q.hide_render=not on;q.keyframe_insert(data_path='hide_render',frame=frame)
class Bits:
    """A pool of small props that fall: call drop() for the ones in the air, then done() to hide the rest."""
    def __init__(self,make,count):
        self.all=[make(k) for k in range(count)];self.used=0
    def put(self,frame,at,rotation=None,scale=1):
        if at is None:return
        o=self.all[self.used];self.used+=1;key(o,frame,at,rotation if rotation is not None else Q(),scale)
    def done(self,frame):
        for o in self.all[self.used:]:key(o,frame,AWAY,Q(),0)
        self.used=0
def falling(origin,velocity,t,drag=0):
    """drag slows light things, such as flakes, to a steady fall."""
    if not drag:return origin+velocity*t-Z*4.905*t*t
    e=(1-exp(-drag*t))/drag;g=9.81/drag
    return origin+(velocity+Z*g)*e-Z*g*t
def clear(p,r=.012,lean=0,towel=False):
    """Loose bits slide round the head, hands and arms and down the front of the robe, and stop at the counter. Call after hand()."""
    p=p.copy();bones=pip.bones;at=lambda b:pip.rig.matrix_world@bones[b].head
    mid=pip.mount.matrix_world.translation;solids=[(mid,mid,HEAD)]+([(mid-Z*.2,mid+Z*.05,WRAP+.02)] if towel else [])
    for k in 'LR':g=pip.o['Grip.'+k].matrix_world.translation;solids+=[(g,g,GLOVE),(at('lowerarm_'+k),g,.076)]
    for _ in range(6):
        moved=False
        for a,b,size in solids:
            d=b-a;q=a+d*max(0,min(1,(p-a).dot(d)/d.length_squared)) if d.length else a;off=p-q
            if off.length<size+r-.001:p=q+off.normalized()*(size+r);moved=True
        if not moved:break
    else:return None  # Squeezed between two of them.
    if p.z<1.57 and abs(p.x)<.27:
        p.y=min(p.y,-.158*ease((1.60-p.z)/.09)-.075*ease((1.20-p.z)/.10)-.075*ease((1.02-p.z)/.30)-r-lean*max(0,p.z-.95))
        for a,b,size in solids:  # The robe pushed it into a hand.
            d=b-a;q=a+d*max(0,min(1,(p-a).dot(d)/d.length_squared)) if d.length else a
            if (p-q).length<size+r-.002:return None
    return None if p.z<COUNTER+r and p.y<-.37 else p
flakes=Bits(lambda k:flake(None,AWAY,.009+.0025*(k%4)),26)
drips=Bits(lambda k:bead(None,(0,0,0),.008+.002*(k%3)),44)

for q in flakes.all:solid('flakes',q)
for q in drips.all:solid('drips',q)

def shoot(shots,moving,pose):
    """shots: (word index, name, title, colour, eye, aim, lens). moving(eye, aim, u) animates the one moving camera, named first."""
    rows=[];samples=[];begin=[round(starts[a[0]]*fps) for a in shots]+[N];mover,move=moving
    for (_,j,title,color,eye,at,lens),i0,i1 in zip(shots,begin,begin[1:]):
        s.timeline_markers.new(j,frame=i0+1);ids=sorted({i0,(2*i0+i1)//3,(i0+2*i1)//3,i1-1});samples+=ids
        for i in ids if proof else range(i0,i1):
            f=i+1;u=(i-i0)/max(1,i1-i0-1);e,a=move(V(eye),V(at),u) if j==mover else (V(eye),V(at))
            key(cam,f,e,(a-e).to_track_quat('-Z','Y'));cam.data.lens=lens;cam.data.keyframe_insert(data_path='lens',frame=f)
            s.frame_set(f);motion,points=pose(j,(i-i0)/fps,u,f,i/fps);flakes.done(f);drips.done(f);pip.check(f)
            screen={}
            for k,p in points.items():
                x,y,_=world_to_camera_view(s,cam,V(p));screen[k]=[round(1080*x),round(1920*(1-y))]
            rows.append(dict(frame=f,shot=j,cut=begin[len(set(r['shot'] for r in rows)|{j})-1],u=u,title=title,color=color,motion=motion,points=screen))
    assert proof or len(rows)==N
    (out/'tracks.json').write_text(json.dumps(rows));(out/'samples.json').write_text(json.dumps(samples))
    s.frame_set(1);s.eevee.taa_render_samples=3 if proof else 5;s.render.resolution_percentage=30 if proof else 100
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/('proof.blend' if proof else name+'.blend')),compress=True)
    print('Baked',name,len(rows),flush=True)
    if proof:render_poses()
