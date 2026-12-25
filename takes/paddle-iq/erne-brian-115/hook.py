from pathlib import Path
import bpy, json, math
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parent
s=bpy.context.scene;cam=s.camera;cam.animation_data_clear();cast=s.objects
s.render.resolution_percentage=100;s.eevee.taa_render_samples=10
points=[]
def project(p):
    xy=world_to_camera_view(s,cam,p);return (round(xy.x*1080),round((1-xy.y)*1920))
for i in range(0,60,2):
    f=i+1;u=i/60;s.frame_set(f)
    eye=V((.12+.50*u,-1,.775-.42*u)).normalized();hero=cast['Move climber'].matrix_world.translation
    cam.location=hero+V((.223,-.155,1.17))+eye*(4.04-.18*u);cam.rotation_quaternion=(-eye).to_track_quat('-Z','Y');s.view_layers[0].update()
    shoe=cast['Climbing shoe'];center=shoe.matrix_world@(sum(map(V,shoe.bound_box),V())/8)
    points.append({'shoe':project(center),'ball':project(cast['Pickleball'].matrix_world.translation)})
    s.render.filepath=str(out/f'hook/{f:02}.png');bpy.ops.render.render(write_still=True)
(out/'hook.json').write_text(json.dumps(points))
