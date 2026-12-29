"""Dotted flight paths and floor crosses for the leave, drive and body takes. They sit in the scene, so bodies hide them properly."""
import bmesh,bpy
from mathutils import Matrix,Vector as V
def _solid(name,bm,rgb):
    mesh=bpy.data.meshes.new(name);bm.to_mesh(mesh);bm.free();mat=bpy.data.materials.new(name);mat.use_nodes=True;n=mat.node_tree.nodes;n.clear()
    e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*rgb,1);mat.node_tree.links.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0]);mesh.materials.append(mat)
    o=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(o);o.location.z=-9;return o
def dots(path,a,b,rgb,r=.03,gap=.2):
    """Evenly spaced beads along the real flight from a to b seconds."""
    bm=bmesh.new();last=None;k=0
    while a+k/480<=b:
        q=path.at(a+k/480)[0];k+=1
        if last is None or (q-last).length>=gap:bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r,matrix=Matrix.Translation(q));last=q
    return _solid('Path',bm,rgb)
def cross(at,rgb,size=.24,w=.05):
    bm=bmesh.new()
    for a in (.785,-.785):
        m=Matrix.Translation(V((at[0],at[1],.006)))@Matrix.Rotation(a,4,'Z')@Matrix.Diagonal((2*size,2*w,.006,1));bmesh.ops.create_cube(bm,size=1,matrix=m)
    return _solid('Cross',bm,rgb)
def put(o,on,f):o.location.z=0 if on else -9;o.keyframe_insert(data_path='location',index=2,frame=f)
