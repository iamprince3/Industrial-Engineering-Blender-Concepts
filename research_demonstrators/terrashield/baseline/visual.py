import bpy, math
from mathutils import Vector

def reset():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for d in list(bpy.data.materials): bpy.data.materials.remove(d)
    for c in list(bpy.data.collections):
        if c.name!='Collection': bpy.data.collections.remove(c)
    return bpy.context.scene

def mat(name, color, metallic=0., roughness=.5):
    m=bpy.data.materials.new(name)
    m.diffuse_color=tuple(color)+(1,)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Metallic'].default_value=metallic
    p.inputs['Roughness'].default_value=roughness
    return m

def assign(o, m):
    if m: o.data.materials.append(m)
    return o

def box(name, loc, dims, material=None, bevel=.04, parent=None):
    x,y,z=[float(v)*.5 for v in dims]
    mesh=bpy.data.meshes.new(name+' mesh')
    mesh.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    mesh.update()
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.location=loc
    assign(o,material)
    if bevel:
        b=o.modifiers.new('Manufactured edge', 'BEVEL'); b.width=bevel; b.segments=2
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    if parent: o.parent=parent
    return o

def cylinder(name, a,b,r,material, vertices=24):
    a=Vector(a);b=Vector(b);d=b-a
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=d.length,location=(a+b)*.5)
    o=bpy.context.object;o.name=name;o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    assign(o,material)
    for p in o.data.polygons: p.use_smooth=True
    return o

def tube(name, points, radius, material):
    cv=bpy.data.curves.new(name,'CURVE');cv.dimensions='3D';cv.resolution_u=1;cv.bevel_depth=radius;cv.bevel_resolution=3
    sp=cv.splines.new('POLY');sp.points.add(len(points)-1)
    for p,pt in zip(sp.points,points):p.co=(*pt,1)
    o=bpy.data.objects.new(name,cv);bpy.context.collection.objects.link(o);assign(o,material);return o

def label(name, text, location, size, material, camera=None, rotation=None):
    cv=bpy.data.curves.new(name,'FONT');cv.body=text;cv.align_x='CENTER';cv.align_y='CENTER';cv.size=size;cv.extrude=.002
    o=bpy.data.objects.new(name,cv);bpy.context.collection.objects.link(o);o.location=location
    if rotation:o.rotation_euler=rotation
    elif camera:o.rotation_euler=camera.rotation_euler
    assign(o,material);return o

def cam(name,p,target,scale):
    data=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(o)
    o.location=p;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    data.type='ORTHO';data.ortho_scale=scale;bpy.context.scene.camera=o;return o

def camera_label(cam,name,text,x,y,z,size,material):
    # Camera-local overlay, a camera-facing native 3D font object
    o=label(name,text,(0,0,0),size,material);o.parent=cam;o.location=(x,y,z);o.rotation_euler=(0,0,0);return o

def light(name,loc,power,size,target):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()

def setup(s,output):
    s.render.engine='BLENDER_WORKBENCH'
    s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.filepath=str(output)
    s.world.color=(.10,.13,.18)
    sh=s.display.shading;sh.color_type='MATERIAL';sh.light='STUDIO';sh.studio_light='paint.sl'
    sh.show_shadows=False;sh.show_specular_highlight=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_object_outline=False
    sh.background_type='WORLD';s.display.render_aa='16';s.view_settings.view_transform='Standard'
    s.render.fps=24
