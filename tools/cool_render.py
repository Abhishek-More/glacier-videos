"""Blender: render a finished take's frames in short bursts with rests. blender -b take.blend -P cool_render.py -- <take>
Resumes where it stopped. Never saves the .blend."""
import bpy, json, re, subprocess, sys, time
from pathlib import Path
from tempfile import TemporaryDirectory
name, = sys.argv[sys.argv.index('--') + 1:]
s = bpy.context.scene; out = Path(bpy.data.filepath).parent
rows = json.loads((out / 'tracks.json').read_text())
assert out.name == name and len(rows) == s.frame_end and all(r['frame'] == i for i, r in enumerate(rows, 1))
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


total = len(rows)
for a in range(1, total + 1, 40):
    b = min(a + 39, total)
    if all((frames / f'shot_{f:04}.png').exists() for f in range(a, b + 1)):
        continue
    rest(burst(a, b))
print('RENDERED', name, flush=True)
