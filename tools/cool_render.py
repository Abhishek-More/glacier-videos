"""Blender: render a finished take's frames in short bursts with rests. blender -b take.blend -P cool_render.py -- <take> [proof]
Resumes where it stopped. Never saves the .blend."""
import bpy, json, re, subprocess, sys, time
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).resolve().parent))
from reframe import SHOTS
name, *mode = sys.argv[sys.argv.index('--') + 1:]
s = bpy.context.scene; cam = s.camera.data; out = Path(bpy.data.filepath).parent
rows = json.loads((out / 'tracks.json').read_text())
assert out.name == name and len(rows) == s.frame_end and all(r['frame'] == i for i, r in enumerate(rows, 1))
shot = lambda r: r.get('shot', r.get('view'))
assert set(SHOTS.get(name, {})) <= {shot(r) for r in rows}, set(SHOTS.get(name, {})) - {shot(r) for r in rows}
curves = [c for a in [cam.animation_data and cam.animation_data.action] if a for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves if c.data_path == 'lens']
lens = [curves[0].evaluate(r['frame']) if curves else cam.lens for r in rows]
if SHOTS.get(name, {}):
    for r, mm in zip(rows, lens):
        zoom, up = SHOTS.get(name, {}).get(shot(r), (1, 0))
        cam.lens = mm * zoom; cam.shift_y = -up / 1920
        cam.keyframe_insert('lens', frame=r['frame']); cam.keyframe_insert('shift_y', frame=r['frame'])
frames = out / 'frames'; frames.mkdir(exist_ok=True)
s.render.image_settings.file_format = 'PNG'; s.render.resolution_percentage = 100; s.eevee.taa_render_samples = 5


def heat():
    return int(subprocess.run(['osascript', '-l', 'JavaScript', '-e', 'ObjC.import("Foundation"); $.NSProcessInfo.processInfo.thermalState'], capture_output=True, text=True).stdout or 0)


def rest(busy):
    time.sleep(busy)  # Half the time idle.
    while (h := heat()) > 0:
        print('WARM', h, 'pausing', flush=True); time.sleep(45)
    power = subprocess.run(['pmset', '-g', 'batt'], capture_output=True, text=True).stdout
    if 'Battery Power' in power and int(re.search(r'(\d+)%', power)[1]) < 25:
        sys.exit('Battery below 25 percent, stopped. Run again to resume.')


def burst(a, b):
    t = time.time(); s.frame_start, s.frame_end = a, b
    with TemporaryDirectory(dir=frames) as tmp:
        s.render.filepath = tmp + '/p_'; bpy.ops.render.render(animation=True)
        for f in range(a, b + 1):
            Path(s.render.frame_path(frame=f)).replace(frames / f'shot_{f:04}.png')
    return time.time() - t


if mode == ['proof']:
    spans = {}
    for r in rows:
        spans.setdefault(shot(r), []).append(r['frame'])
    for k in SHOTS.get(name, {}):
        for q in (.1, .5, .95):
            f = spans[k][round((len(spans[k]) - 1) * q)]; burst(f, f)
else:
    total = len(rows)
    for a in range(1, total + 1, 40):
        b = min(a + 39, total)
        if all((frames / f'shot_{f:04}.png').exists() for f in range(a, b + 1)):
            continue
        rest(burst(a, b))
print('RENDERED', name, flush=True)
