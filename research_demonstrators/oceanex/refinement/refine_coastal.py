"""Additive OCEANEX V3 visual-only refinement (Blender 4.3.2).
Load exact OCEANEX_PREMIUM.blend. Does not alter simulation equations, original
primary animation curves, object identity, numerical files, or platform mass.
Display materials/modifiers and new illustrative geometry only.
"""
from pathlib import Path
import bpy, math, json, hashlib, random
from mathutils import Vector
from math import pi, sin, cos
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'final'; OUT.mkdir(exist_ok=True)
s=bpy.context.scene
s.frame_set(1);bpy.context.view_layer.update()
platform=bpy.data.objects['Synthetic heave / pitch root']
boat=bpy.data.objects['Illustrative service vessel bob']
water=bpy.data.objects['Synthetic ocean surface']
original=set(o.name for o in s.objects)
def animation_signature():
    result={}
    for datablock in [platform,bpy.data.objects['Blade rotor 10 RPM'],boat,water.data.shape_keys]:
        a=datablock.animation_data
        if not a or not a.action: raise RuntimeError('Missing original native animation: '+datablock.name)
        f=[]
        for c in a.action.fcurves:
            f.append([c.data_path,c.array_index,[[float(k.co.x),float(k.co.y),k.interpolation] for k in c.keyframe_points]])
        result[datablock.name]=hashlib.sha256(json.dumps(f,sort_keys=True).encode()).hexdigest()
    return result
before=animation_signature()
coll=bpy.data.collections.new('OCEANEX V3 | Coastal offshore presentation');s.collection.children.link(coll)
def parent_keep(o,p):
    if p:
        bpy.context.view_layer.update();w=o.matrix_world.copy();o.parent=p;o.matrix_world=w
    return o
def place(o,name,m,p=None):
    o.name='V3 | '+name
    for c in list(o.users_collection):c.objects.unlink(o)
    coll.objects.link(o)
    if m:o.data.materials.append(m)
    return parent_keep(o,p)
def mat(name,color,metal=0.,rough=.4):
    m=bpy.data.materials.new('V3 | '+name);m.diffuse_color=(*color,1);m.use_nodes=True
    a=m.node_tree.nodes.get('Principled BSDF');a.inputs['Base Color'].default_value=(*color,1);a.inputs['Metallic'].default_value=metal;a.inputs['Roughness'].default_value=rough
    return m
def cube(name,pos,dims,m,p=platform,bevel=.035):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bevel:
        q=o.modifiers.new('Edge finish','BEVEL');q.width=min(bevel,min(dims)*.23);q.segments=2
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return place(o,name,m,p)
def cyl(name,pos,r,dep,m,p=platform,verts=16,rot=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=dep,location=pos);o=bpy.context.object
    if rot:o.rotation_euler=rot
    for f in o.data.polygons:
        if abs(f.normal.z)<.95:f.use_smooth=True
    q=o.modifiers.new('Edge finish','BEVEL');q.width=min(.028,r*.12,dep*.15);q.segments=2
    return place(o,name,m,p)
def tube(name,a,b,r,m,p=platform,verts=16):
    a,b=Vector(a),Vector(b);o=cyl(name,(a+b)/2,r,(b-a).length,m,None,verts);o.rotation_mode='QUATERNION';o.rotation_quaternion=(b-a).to_track_quat('Z','Y')
    return parent_keep(o,p)
def torus(name,pos,major,minor,m,p=platform,rot=(pi/2,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=24,minor_segments=8,location=pos,rotation=rot,major_radius=major,minor_radius=minor)
    o=bpy.context.object
    for x in o.data.polygons:x.use_smooth=True
    return place(o,name,m,p)
steel=mat('Galvanized offshore beam',(.25,.29,.31),.72,.31)
dark=mat('Charcoal weld coat',(.028,.043,.052),.46,.47)
silver=mat('Machined tread and conduit',(.43,.49,.52),.8,.27)
paint=mat('Warm marine equipment enamel',(.71,.76,.75),.12,.37)
amber=mat('Safety route and beacon orange',(.78,.21,.035),.05,.41)
foam=mat('Pale grey deck stencil',(.66,.72,.70),0,.53)
rubber=mat('Dark resilient fender',(.014,.021,.026),0,.69)
# Add an enclosed edge girder and visible stiffener plates to the existing illustrative working deck.
for x in (-15.0,15.0):
    cube('Side deck girder web',(x,-2.0,4.47),(.25,20.8,.64),dark)
    for z in (4.18,4.76):cube('Side girder flange',(x,-2.,z),(.68,20.8,.115),steel)
    for y in [-11,-8.5,-6,-3.5,-1,1.5,4,6.5]:
        cube('Side deck stiffener',(x,y,4.48),(.55,.11,.56),steel,bevel=.012)
for y in (-12.0,8.0):
    cube('Deck transverse girder web',(0,y,4.47),(29.7,.26,.64),dark)
    for z in (4.18,4.76):cube('Transverse beam flange',(0,y,z),(29.7,.62,.11),steel)
    for x in [-12,-9,-6,-3,0,3,6,9,12]:
        cube('Transverse beam stiffener',(x,y,4.48),(.11,.55,.56),steel,bevel=.012)
# Representative visible braces between upper flotation columns and deck/tower landings.
for xc,yc,attachments in [(-13,-9,[(-9,-8,4.13),(-10,-4.5,4.15),(0,-9,4.18)]),(13,-9,[(9,-8,4.13),(10,-4.5,4.15),(0,-9,4.18)]),(0,13,[(-4.0,8.0,4.12),(4.0,8.0,4.12)])]:
    for tx,ty,tz in attachments:
        # Short bolted visual support members originate above the nominal waterline.
        vx,vy=tx-xc,ty-yc;L=math.hypot(vx,vy)
        x0,y0=xc+3.38*vx/L,yc+3.38*vy/L
        tube('Illustrative diagonal support',(x0,y0,1.8),(tx,ty,tz),.23,steel,verts=20)
        cube('Support connection saddle',(tx,ty,tz),(.48,.52,.23),silver)
    # flange caps visible above marine painted columns.
    for az in [0,pi/2,pi,3*pi/2]:
        x=xc+3.42*cos(az);y=yc+3.42*sin(az)
        cyl('Column upper visual fastener',(x,y,3.72),.072,.15,silver,verts=8)
# A distinct walkway reaches the existing tower access stairs.
cube('Tower access catwalk deck',(0,9.65,5.03),(2.25,3.05,.20),dark)
for x in (-.91,.91):
    cube('Catwalk perimeter rim',(x,9.65,5.18),(.13,3.03,.14),amber)
    for y in (8.22,9.6,10.92):tube('Catwalk guardrail stanchion',(x,y,5.14),(x,y,6.02),.047,steel)
    for z in (5.65,6.03):tube('Catwalk railing',(x,8.22,z),(x,10.92,z),.044,amber)
    tube('Catwalk underframe',(x,8.25,4.67),(x,10.98,4.67),.12,steel)
# Small deck lane markers and directional divisions in the clear corridor; no safety rating.
for x in (.52,2.5):
    for y in [-10,-8,-6,-4,-2,0,2,4,6]:
        cube('Deck painted lane dash',(x,y,5.117),(.11,1.0,.012),amber,bevel=0)
for y in (-11.0,7.2):
    cube('Walkway threshold stripe',(1.50,y,5.12),(2.12,.13,.014),foam,bevel=0)
# Add roof ventilation and cabinet plinth/conduits without changing old model placements.
cube('Service-module HVAC base',(7.25,4.35,7.88),(1.24,1.04,.14),silver)
cube('Service-module HVAC housing',(7.25,4.35,8.13),(1.1,.86,.45),paint,bevel=.075)
for x in [6.84,7.04,7.24,7.44,7.64]:
    cube('HVAC grille louver',(x,3.91,8.12),(.10,.028,.31),dark,bevel=.005)
for i,y in enumerate([-9,-6.8,-4.6,-2.4]):
    cube('Cabinet weatherproof base plinth',(10,y,5.15),(2.14,1.50,.18),silver)
    for side in [-1,1]:
        tube('Cabinet cable drop',(9.05,y+side*.45,5.51),(8.82,y+side*.45,5.17),.055,rubber)
    cube('Cabinet base cable cover',(8.62,y,5.18),(.47,1.24,.12),dark)
# Weatherproof deck cabinet pipework in accessible area, equipment not electrically connected.
tube('Illustrative deck service conduit',(3.3,7.5,5.28),(8.2,7.5,5.28),.075,steel)
for x in [3.5,5.0,6.5,8.0]:
    cube('Service conduit clamp',(x,7.50,5.20),(.18,.26,.12),dark)
# Lifebuoy stations on existing railing, with original model dimensions unchanged.
for x,y in [(-11.2,-12.35),(13.9,-7.0),(12.5,8.28)]:
    torus('Illustrative lifebuoy',(x,y,5.91),.27,.067,amber)
    cube('Lifebuoy storage support',(x,y+.04,5.69),(.42,.10,.07),silver)
# Boat detail additions use the existing independent animated parent, not physical dynamics.
for x in (16.2,25.0,25.8):
    for y in (-5.55,-4.45):
        cyl('Vessel mooring bollard',(x,y,1.24),.085,.21,silver,boat,verts=12)
for xx in (24.0,24.8):
    cube('Bow equipment hatch',(xx,-5,1.18),(.64,.62,.12),paint,boat,bevel=.025)
    cube('Bow hatch seam',(xx,-5,1.254),(.54,.52,.035),silver,boat,bevel=.01)
for x in (18.55,19.0,19.45):
    cube('Wheelhouse roof vent louver',(x,-4.3,3.38),(.19,.44,.06),silver,boat,bevel=.015)
for y in (-6.85,-3.15):
    torus('Vessel emergency ring',(20.25,y,2.10),.21,.058,amber,boat)
for x in [17.5,18.6,19.7,20.8,21.9,23.0]:
    cube('Vessel deck rain cleat',(x,-6.72,1.16),(.10,.38,.06),steel,boat)
# Surface shading refinement. Original base geometry and shape keys are untouched.
# Smooth curved primary bodies and round the nacelle shell only with display modifiers.
for name in ['Flotation column 1','Flotation column 2','Flotation column 3','Wind tower','Hub']:
    o=bpy.data.objects[name]
    for f in o.data.polygons:
        if abs(f.normal.z)<.91:f.use_smooth=True
nac=bpy.data.objects['Nacelle'];b=nac.modifiers.new('V3 | Rounded manufactured enclosure','BEVEL');b.width=.32;b.segments=4;nac.modifiers.new('V3 | Weighted shading','WEIGHTED_NORMAL')
# Ocean microgeometry: existing analytic key blocks retained; new modifiers only.
for md in water.modifiers:
    if md.type=='SUBSURF':md.render_levels=2;md.levels=0
for name,scale,amplitude,depth in [('V3 | Wind chop',6.0,.20,2),('V3 | Short wavelets',.85,.055,1)]:
    t=bpy.data.textures.new(name,type='CLOUDS');t.noise_scale=scale;t.noise_depth=depth
    md=water.modifiers.new(name,'DISPLACE');md.texture=t;md.texture_coords='GLOBAL';md.strength=amplitude;md.mid_level=.5
# Physically suggestive visual water shader; localized foam is illustrative, not CFD.
sea=bpy.data.materials['Ocean spectral proxy'];nt=sea.node_tree;n=nt.nodes;l=nt.links
n.clear();out=n.new('ShaderNodeOutputMaterial');bs=n.new('ShaderNodeBsdfPrincipled');l.new(bs.outputs['BSDF'],out.inputs['Surface'])
bs.inputs['Metallic'].default_value=0;bs.inputs['IOR'].default_value=1.333;bs.inputs['Specular IOR Level'].default_value=.55;bs.inputs['Coat Weight'].default_value=.04
geom=n.new('ShaderNodeNewGeometry');pos=geom.outputs['Position']
def noise(scale,detail=3):
    x=n.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=scale;x.inputs['Detail'].default_value=detail;x.inputs['Roughness'].default_value=.65;l.new(pos,x.inputs['Vector']);return x
def mathnode(op,a,b=None):
    x=n.new('ShaderNodeMath');x.operation=op
    if hasattr(a,'node'):l.new(a,x.inputs[0])
    else:x.inputs[0].default_value=a
    if b is not None:
        if hasattr(b,'node'):l.new(b,x.inputs[1])
        else:x.inputs[1].default_value=b
    return x.outputs[0]
large=noise(.19,4);mid=noise(1.2,3);small=noise(8.0,2)
r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.18;r.color_ramp.elements[0].color=(.0024,.022,.032,1);r.color_ramp.elements[1].position=.83;r.color_ramp.elements[1].color=(.019,.105,.130,1);l.new(large.outputs['Fac'],r.inputs[0])
# Three clustered foam masks near column waterlines, computed in planar world coordinates.
sep=n.new('ShaderNodeSeparateXYZ');l.new(pos,sep.inputs[0]);comb=n.new('ShaderNodeCombineXYZ');l.new(sep.outputs['X'],comb.inputs['X']);l.new(sep.outputs['Y'],comb.inputs['Y'])
ring=0.0
for xc,yc in [(-13,-9),(13,-9),(0,13)]:
    d=n.new('ShaderNodeVectorMath');d.operation='DISTANCE';l.new(comb.outputs[0],d.inputs[0]);d.inputs[1].default_value=(xc,yc,0)
    inside=mathnode('LESS_THAN',d.outputs['Value'],4.62);outside=mathnode('GREATER_THAN',d.outputs['Value'],3.45)
    mask=mathnode('MULTIPLY',inside,outside);ring=mathnode('MAXIMUM',ring,mask)
foamnoise=mathnode('GREATER_THAN',mid.outputs['Fac'],.57)
mask=mathnode('MULTIPLY',ring,foamnoise);mask=mathnode('MULTIPLY',mask,.55)
shallow=n.new('ShaderNodeMixRGB');shallow.blend_type='MIX';l.new(mask,shallow.inputs[0]);l.new(r.outputs['Color'],shallow.inputs[1]);shallow.inputs[2].default_value=(.29,.38,.37,1);l.new(shallow.outputs[0],bs.inputs['Base Color'])
rr=n.new('ShaderNodeMapRange');rr.inputs['To Min'].default_value=.115;rr.inputs['To Max'].default_value=.25;l.new(mid.outputs['Fac'],rr.inputs['Value']);l.new(rr.outputs[0],bs.inputs['Roughness'])
b1=n.new('ShaderNodeBump');b1.inputs['Strength'].default_value=.42;b1.inputs['Distance'].default_value=.12;l.new(mid.outputs['Fac'],b1.inputs['Height'])
b2=n.new('ShaderNodeBump');b2.inputs['Strength'].default_value=.32;b2.inputs['Distance'].default_value=.026;l.new(small.outputs['Fac'],b2.inputs['Height']);l.new(b1.outputs['Normal'],b2.inputs['Normal']);l.new(b2.outputs['Normal'],bs.inputs['Normal'])
# Extend far sea without adding another simulation, keep original skirt geometry as delivered.
skirt=bpy.data.objects['Far-sea horizon skirt'];skirt.location.z=-.04
# Strengthen sky/subject contrast and low maritime composition. No asset downloads.
world=s.world;wn=world.node_tree.nodes;wl=world.node_tree.links;sky=next(x for x in wn if x.type=='TEX_SKY');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(24);sky.sun_rotation=math.radians(135);sky.sun_disc=False;sky.air_density=.82;sky.dust_density=.50
wn.get('Background').inputs['Strength'].default_value=.14
sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN');sun.data.energy=3.7;sun.data.angle=math.radians(2.5);sun.data.color=(1.0,.84,.67)
sun.rotation_euler=(math.radians(53),math.radians(-28),math.radians(-38))
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.45
def camera(name,location,target,lens):
    d=bpy.data.cameras.new('V3 | '+name);o=bpy.data.objects.new('V3 | '+name,d);coll.objects.link(o);o.location=location;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=6500;return o
hero=camera('Coastal panorama',(98,-145,31),(2,0,26),50)
detail=camera('Deck & crew vessel',(51,-60,24),(3,-2,7.2),49)
# Constrain camera fit through sampled native replay frames without touching model animation.
from bpy_extras.object_utils import world_to_camera_view
def bounds(cam,objects,frames):
    q=[]
    for frame in frames:
        s.frame_set(frame);bpy.context.view_layer.update()
        q.extend(world_to_camera_view(s,cam,o.matrix_world@Vector(v)) for o in objects for v in o.bound_box)
    return [min(v.x for v in q),max(v.x for v in q),min(v.y for v in q),max(v.y for v in q)]
full=[o for o in s.objects if o.type=='MESH' and o.name not in ('Synthetic ocean surface','Far-sea horizon skirt')]
focus=[o for o in s.objects if o.name in ('Working deck','Crew transfer sculpted hull','Service module enclosure','Flotation column 1','Flotation column 2','Flotation column 3') or o.name.startswith('PV laminate ')]
def fit(cam,objects,frames,margin):
    for _ in range(12):
        b=bounds(cam,objects,frames)
        if b[0]>=margin and b[1]<=1-margin and b[2]>=margin and b[3]<=1-margin:return b
        cam.data.lens*=.94
    raise RuntimeError('Could not fit new camera: '+str(b))
hero_bounds=fit(hero,full,[1,191,481,721,961],.035)
detail_bounds=fit(detail,focus,[191],.025)
(OUT/'camera_bounds_before_save.json').write_text(json.dumps({'hero_full_bounds':hero_bounds,'detail_focused_bounds':detail_bounds,'hero_lens_mm':hero.data.lens,'detail_lens_mm':detail.data.lens},indent=2))

# Preserve prior active Overview for existing visual playback; new hero and detail render choices are separately preserved.
s.frame_set(191);bpy.context.view_layer.update()
s.camera=bpy.data.objects['Overview']
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=40;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.055
s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath='//OCEANEX_V3_COASTAL_HERO.png'
after=animation_signature()
assert before==after,'Original keyframe curve fingerprint changed'
assert original.issubset(set(o.name for o in s.objects))
s['V3 scope']='Illustrative geometric and surface refinement only; display waves, foam and structural details not included in validated reduced-order model.'
s['V3 prior source SHA256']='ee1124cb3d5a55f15fab87d9a82c8f56dd0e116a22e0f17266175cda279099da'
s['V3 added objects']=len(set(o.name for o in s.objects)-original)
(OUT/'previous_object_names.json').write_text(json.dumps(sorted(original),indent=2))
(OUT/'animation_before_after_sha256.json').write_text(json.dumps({'before':before,'after':after,'equal':before==after},indent=2))
(OUT/'refine_result.json').write_text(json.dumps({'original_objects':len(original),'new_objects':len(set(o.name for o in s.objects)-original),'scene_objects':len(s.objects),'primary_animation_fingerprints_unchanged':before==after,'visual_only':True,'active_overview_preserved':s.camera.name},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'OCEANEX_V3_COASTAL.blend'))
print('V3 native scene saved; no render performed',len(s.objects),'objects')
