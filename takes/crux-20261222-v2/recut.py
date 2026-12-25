from pathlib import Path
import bpy,sys,json,math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
batch=Path(__file__).resolve().parent
src=Path(bpy.data.filepath).parent
out=src.with_name(src.name+'-v2')
s=bpy.context.scene;k=s.name
assert k in ('dyno','bat')
tracks=json.loads((src/'tracks.json').read_text())
voice=json.loads((out/'words.json').read_text());N=math.ceil((voice['duration']+.65)*30)
if k=='dyno':
    # Preserve the full-speed replay; photograph the drive a second time in profile.
    start=818;cuts=[(start,'replay',818,874),(869,'profile',818,830),(886,'profile',830,841),(932,'profile',841,852),(967,'swing',874,912),(984,'held',954,1009)]
    cam=s.camera;target=Vector((0,.34,1.43));pos=target+Vector((4.06,1.83,.4));offset=1010
    for action in bpy.data.actions:
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        coords=[(i+offset,curve.evaluate(i)) for i in range(819,853,2)]
                        for f,v in coords:curve.keyframe_points.insert(f,v,options={'FAST'})
                        curve.update()
    s.frame_end=1861
    for f in range(1829,1862,2):
        s.frame_set(f);cam.location=pos;cam.rotation_quaternion=(target-pos).to_track_quat('-Z','Y');cam.keyframe_insert(data_path='location');cam.keyframe_insert(data_path='rotation_quaternion')
else:
    start=588;cuts=[(588,'front',314,371),(636,'wave',776,863),(706,'hooks',588,624),(740,'head',624,672),(793,'coach',672,736),(845,'steady',736,776),(894,'end',918,972)]
seq=tracks[:start];samples=[round(t*30) for t in json.loads((src/'samples.json').read_text()) if t*30<start];last=None
for n,(first,view,lo,hi) in enumerate(cuts):
    stop=cuts[n+1][0] if n+1<len(cuts) else N
    assert first==len(seq) and first<stop
    if view!=last:cut=first/30
    last=view;samples.append((first+stop)//2)
    for i in range(first,stop):
        ix=lo+(hi-lo)*(i-first)//(stop-first);row=dict(tracks[ix],cut=cut,view=view)
        if view=='profile':
            f=ix//2*2+1+offset;s.frame_set(f);v=world_to_camera_view(s,cam,s.objects['Hips'].matrix_world.translation)
            row.update(frame=f,hips=[round(v.x*1080),round((1-v.y)*1920)])
        else:assert tracks[ix]['view']==view
        seq.append(row)
assert len(seq)==N and all(row['view']!='bag' for row in seq)
(out/'tracks.json').write_text(json.dumps(seq));(out/'samples.json').write_text(json.dumps([i/30 for i in samples]))
s.timeline_markers.clear();idx=0
for beat in json.loads((out/'script.json').read_text())['beats']:
    frame=seq[round(voice['words'][idx]['start']*30)]['frame'];s.timeline_markers.new(beat['shotHint'][:60],frame=frame);idx+=len(beat['narration'].split())
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/(k+'.blend')),compress=True)
sys.path.insert(0,str(out.parents[1]/'blender'));from frames import render_poses
render_poses()
