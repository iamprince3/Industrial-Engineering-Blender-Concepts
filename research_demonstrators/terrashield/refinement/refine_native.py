import bpy, math, sys, json, hashlib, csv, random
from pathlib import Path
from mathutils import Vector
from math import pi, sin, cos
args=sys.argv[sys.argv.index('--')+1:]
assert len(args)==3, 'PROJECT source_dir new_output_dir'
project=args[0]
assert project in ('TERRASHIELD','SUBTERRAX')
src=Path(args[1]).resolve(); out=Path(args[2]).resolve(); out.mkdir(parents=True,exist_ok=True)
assert Path(bpy.data.filepath).resolve()==src/(project+'_Premium.blend')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=json.loads((src/'SHA256SUMS.json').read_text())
assert all((src/f).is_file() and sha(src/f)==h for f,h in manifest.items())
s=bpy.context.scene
frame=s.frame_current
def vec(v):return [round(float(x),8) for x in v]
def fingerprint(ob):
 d={'type':ob.type,'parent':ob.parent.name if ob.parent else None,'location':vec(ob.location),'rotation':vec(ob.rotation_euler),'scale':vec(ob.scale)}
 if ob.type=='MESH':
  d['vertices']=[vec(v.co) for v in ob.data.vertices]
  d['faces']=[list(p.vertices) for p in ob.data.polygons]
 elif ob.type=='CURVE':
  d['splines']=[{'type':sp.type,'points':[vec(p.co) for p in sp.points], 'bezier':[vec(p.co) for p in sp.bezier_points]} for sp in ob.data.splines]
 if ob.animation_data and ob.animation_data.action:
  d['action']=[[f.data_path,f.array_index,[[vec(k.co),k.interpolation] for k in f.keyframe_points]] for f in ob.animation_data.action.fcurves]
 return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest()
before={ob.name:fingerprint(ob) for ob in s.objects}
anim_names=[ob.name for ob in s.objects if ob.animation_data and ob.animation_data.action]
collection=bpy.data.collections.new('V3 | detailed engineering visualization');s.collection.children.link(collection)
random.seed(28)
def pbr(n,rgb,metal=0,rough=.5,scale=16,bump=.04,dist=.018):
 m=bpy.data.materials.new('V3 | '+n);m.diffuse_color=(*rgb,1);m.use_nodes=True
 nodes=m.node_tree.nodes;links=m.node_tree.links;bs=nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
 coord=nodes.new('ShaderNodeTexCoord');tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=3
 links.new(coord.outputs['Object'],tex.inputs['Vector']); ramp=nodes.new('ShaderNodeValToRGB')
 ramp.color_ramp.elements[0].position=.15;ramp.color_ramp.elements[0].color=tuple(max(0,c*.65) for c in rgb)+(1,)
 ramp.color_ramp.elements[1].position=.85;ramp.color_ramp.elements[1].color=tuple(min(.98,c*1.22+.013) for c in rgb)+(1,)
 links.new(tex.outputs['Fac'],ramp.inputs['Fac']);links.new(ramp.outputs['Color'],bs.inputs['Base Color'])
 if bump:
  b=nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=dist
  links.new(tex.outputs['Fac'],b.inputs['Height']);links.new(b.outputs['Normal'],bs.inputs['Normal'])
 return m
concrete=pbr('warm sandblasted concrete',(.55,.50,.43),0,.72,25,.20)
ivory=pbr('light mineral cladding',(.77,.72,.61),0,.52,30,.08)
steel=pbr('satin galvanized steel',(.31,.36,.39),.82,.30,45,.055)
darksteel=pbr('powder-coated graphite',(.065,.085,.11),.45,.44,30,.04)
copper=pbr('machined bronze connection hardware',(.56,.25,.08),.78,.28,45,.035)
rubber=pbr('matte charcoal elastomer',(.028,.033,.036),0,.75,34,.09)
glass=pbr('architectural blue-gray glazing',(.12,.26,.32),.32,.19,8,.0)
wood=pbr('warm walnut furniture',(.30,.15,.07),.0,.58,28,.11)
warm=pbr('cream ceramic detail',(.81,.78,.70),0,.4,18,.08)
line=pbr('road marking paint',(.87,.82,.67),0,.61,20,.04)
asphalt=pbr('coarse asphalt aggregate',(.095,.095,.10),0,.82,45,.22,.04)
sand=pbr('sand and gravel exposed section',(.49,.34,.19),0,.92,9,.55,.07)
earth=pbr('clay and ochre exposed section',(.32,.17,.09),0,.94,11,.48,.10)
rock=pbr('basalt gravel exposed section',(.19,.21,.22),0,.89,14,.6,.08)
leaf=pbr('deep olive foliage',(.12,.21,.08),0,.82,15,.12)
water=pbr('utility water epoxy blue',(.045,.30,.53),.20,.32,22,.03)
power=pbr('electrical conduit orange',(.83,.29,.045),.10,.37,20,.04)
sewer=pbr('sewer muted olive',(.36,.40,.18),.13,.40,18,.03)
fiber=pbr('fiber sleeve lavender',(.35,.13,.53),.1,.40,20,.04)
warning=pbr('visual overlap marker red',(.75,.035,.02),.2,.32,16,.03)
def assign(o,m):
 if hasattr(o.data,'materials'):o.data.materials.clear();o.data.materials.append(m)
def box(name,loc,dim,m,parent=None,bev=.006):
 x,y,z=[float(v)/2 for v in dim];n='V3 | '+name
 mesh=bpy.data.meshes.new(n);mesh.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);mesh.update()
 o=bpy.data.objects.new(n,mesh);collection.objects.link(o);o.parent=parent;o.location=loc;assign(o,m)
 if bev:
  b=o.modifiers.new('rounded physical edge','BEVEL');b.width=min(bev,min(dim)*.2);b.segments=2
  o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
 return o
def cyl(name,a,b,r,m,parent=None,steps=12):
 a,b=Vector(a),Vector(b);axis=b-a;h=axis.length*.5
 assert h>0 and r>0
 n='V3 | '+name
 verts=[(r*cos(2*pi*i/steps),r*sin(2*pi*i/steps),z) for z in (-h,h) for i in range(steps)]
 faces=[tuple(reversed(range(steps))),tuple(range(steps,steps*2))]+[(i,(i+1)%steps,(i+1)%steps+steps,i+steps) for i in range(steps)]
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update()
 o=bpy.data.objects.new(n,me);collection.objects.link(o);o.parent=parent;o.location=(a+b)*.5;o.rotation_euler=axis.to_track_quat('Z','Y').to_euler();assign(o,m)
 for p in me.polygons:p.use_smooth=(len(p.vertices)==4 and steps>8)
 return o
def label(n,body,loc,size,m=ivory,rotation=(pi/2,0,0),parent=None):
 d=bpy.data.curves.new('V3 | '+n,'FONT');d.body=body;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.001;d.bevel_depth=.0008
 o=bpy.data.objects.new('V3 | '+n,d);collection.objects.link(o);o.parent=parent;o.location=loc;o.rotation_euler=rotation;assign(o,m);return o
def camera(n,loc,target,ortho):
 d=bpy.data.cameras.new('V3 | '+n);d.type='ORTHO';d.ortho_scale=ortho;d.clip_end=1000
 o=bpy.data.objects.new('V3 | '+n,d);collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def area(n,loc,target,power,size,rgb):
 d=bpy.data.lights.new('V3 | '+n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=rgb
 o=bpy.data.objects.new('V3 | '+n,d);collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
# All original mesh coordinates, transforms, parents, animation actions and frame data remain unchanged.
# Existing light visibility/material slots may be changed in this visual-only derivative.
for ob in list(s.objects):
 if ob.type=='LIGHT':ob.hide_render=True
 if ob.type not in ('MESH','CURVE'):continue
 n=ob.name.lower()
 if project=='TERRASHIELD':
  if 'slab' in n or 'foundation' in n or 'footing' in n:assign(ob,concrete)
  if 'rear cladding' in n or 'facade infill panel' in n:assign(ob,glass)
  if 'story column' in n or 'story beam' in n:assign(ob,steel)
  if 'exposed diagonal bracing' in n:assign(ob,copper)
  if 'roof' in n and 'service' not in n:assign(ob,copper if 'isolated' in n else darksteel)
 else:
  if 'geological strat' in n:assign(ob,sand if ob.location.z>-3.5 else earth if ob.location.z>-6 else rock)
  if 'street deck' in n:assign(ob,asphalt)
  if 'synthetic building mass' in n:assign(ob,ivory)
  if n.startswith('water-'):assign(ob,water)
  if n.startswith('power-'):assign(ob,power)
  if n.startswith('sewer-'):assign(ob,sewer)
  if n.startswith('fiber-'):assign(ob,fiber)
  if 'overlap ' in n or 'clash flag' in n:assign(ob,warning)
if project=='TERRASHIELD':
 groups=[o for o in s.objects if o.type=='EMPTY' and 'response x9' in o.name]
 assert len(groups)==16
 for group in groups:
  fixed=group.name.startswith('FIXED')
  cx=-5 if fixed else 5
  i=int(group.name.split('floor ')[1].split(' | ')[0])-1
  z=(.35 if fixed else .69)+i*1.13
  # Continuous polished edge reveal and ceiling downlights, physically attached to data-driven story group.
  box('front slab inset reveal',(cx,-1.865,z+.14),(5.68,.052,.071),darksteel,group,.008)
  for xx in (cx-1.70,cx-.58,cx+.58,cx+1.70):
   box('interior acoustic panel',(xx,.62,z+.98),(1.02,.75,.032),ivory,group,.008)
   box('ceiling linear lamp',(xx,-.05,z+.94),(.55,.075,.025),warm,group,.008)
  # Exposed front balcony guard articulation placed only along the two braced bays.
  for side in (-1,1):
   xa=cx+side*2.52;xb=cx+side*1.38
   cyl('front safety rail (visual)',(xa,-1.80,z+.55),(xb,-1.80,z+.55),.021,steel,group,12)
   for xx in (xa, (xa+xb)/2, xb):cyl('front guard stanchion',(xx,-1.80,z+.24),(xx,-1.80,z+.55),.015,steel,group,10)
   # Bolted gusset details on existing exposed diagonal brace endpoints.
   for xx in (xa,xb):
    for zz in (z+.28,z+.92):
     box('bracing connection plate',(xx,-1.71,zz),(.17,.054,.16),darksteel,group,.008)
     for dx in (-.045,.045):
      cyl('visual fastener hex',(xx+dx,-1.75,zz-.035),(xx+dx,-1.78,zz-.035),.024,copper,group,6)
  # Interior workstations visible through the open middle bay, details attached to floor response.
  for xx in (cx-.64,cx+.59):
   box('desk timber top',(xx,-.34,z+.43),(.65,.49,.035),wood,group,.005)
   box('chair seat',(xx,-.80,z+.31),(.25,.27,.045),darksteel,group,.012)
   box('chair backrest',(xx,-.91,z+.47),(.27,.047,.30),darksteel,group,.014)
   cyl('chair column',(xx,-.80,z+.19),(xx,-.80,z+.28),.034,steel,group,12)
  for side in (-1,1):
   # Side facade external frame strips add depth outside original glazing without creating a solid front.
   xx=cx+side*2.78
   for y in (-.62,.18,.98,1.60):
    box('powder coat facade fin',(xx,y,z+.63),(.065,.045,.74),darksteel,group,.006)
  label('physical floor marker',f'{i+1:02}',(cx-2.65,-1.945,z+.145),.11,warm,(pi/2,0,0),group)
  if i==7:
   zroof=z+1.37
   # rooftop parapet and mechanical grilles remain visually illustrative only.
   for yy in (-1.87,1.87):box('roof edge parapet',(cx,yy,zroof+.065),(5.85,.085,.19),ivory,group,.012)
   for xx in (cx-2.88,cx+2.88):box('roof edge parapet',(xx,0,zroof+.065),(.085,3.75,.19),ivory,group,.012)
 # Base bearings remain original source model; add only external identification plates.
 for cx,title in ((-5,'FIXED BASE'),(5,'BASE ISOLATION')):
  box('comparison identity plaque',(cx,-4.31,.14),(5.60,.105,.32),darksteel,None,.025)
  label('comparison plaque lettering',title,(cx,-4.375,.14),.22,ivory)
 label('scope plaque','SYNTHETIC RESPONSE  /  DISPLACEMENT x9',(0,-5.045,-.40),.20,ivory)
 main=camera('hero comparison',(16,-42,17),(0,0,4.6),24.5)
 camera('isolator mechanism close-up',(8.5,-13,1.28),(5,-1.2,.58),7.4)
 camera('architectural section detail',(-7,-15,8),(-5,-.2,5.2),8.6)
 target=(0,0,4.4);scale=1
else:
 # Architectural street backdrop: relieve simple block appearance with native facade mullions,
 # terrace parapets, pavement lines and street lamps. It is synthetic decorative architecture only.
 for b in [o for o in s.objects if o.name.lower().startswith('synthetic building mass')]:
  x,y,z=b.location;w,d,h=b.dimensions;front=y-d/2-.10;roofz=z+h/2+.11
  for xx in [x-w*.40,x-w*.20,x,x+w*.20,x+w*.40]:
   box('facade external vertical mullion',(xx,front,z),(.037,.07,h*.89),darksteel,None,.003)
  for zz in [z-h/2+.25+j*.58 for j in range(max(1,int(h/.58)+1))]:
   if zz>z+h/2-.06:continue
   box('facade sandstone stringcourse',(x,front-.025,zz),(w*.97,.085,.06),concrete,None,.008)
  for yy in (y-d/2+.06,y+d/2-.06):box('rooftop parapet',(x,yy,roofz+.115),(w,.075,.20),ivory,None,.012)
  for xx in (x-w/2+.06,x+w/2-.06):box('roof parapet end',(xx,y,roofz+.115),(.075,d,.20),ivory,None,.012)
  box('shopfront canopy',(x,front-.26,z-h/2+.90),(w*.52,.59,.085),darksteel,None,.012)
  for xx in (x-.62,x+.62):cyl('entry canopy upright',(xx,front-.48,.10),(xx,front-.48,z-h/2+.88),.045,steel,steps=10)
 # Road edge and legible surface details.
 for x in range(-18,19,4):
  box('street edge pavement seam',(x,16.22,.035),(.04,.44,.042),darksteel,None,.002)
 for x in (-18,-12,-4,4,12,18):
  y=17.98
  cyl('streetlight pole',(x,y,.09),(x,y,1.64),.041,steel,steps=12)
  cyl('streetlight head support',(x,y,1.64),(x,y-.36,1.74),.031,steel,steps=12)
  box('streetlight luminaire',(x,y-.41,1.73),(.22,.34,.08),darksteel,None,.02)
  box('streetlight diffuser',(x,y-.41,1.68),(.18,.26,.028),ivory,None,.006)
 # Place bolted visual coupling collars on original water/sewer routes derived from the supplied CSV.
 # Numerical centerlines, radii, overlap markers and clearance calculations are never modified.
 routes={}
 for r in csv.DictReader((src/'utility_geometry.csv').open()):
  routes.setdefault(r['route'],[]).append(r)
 flange_count=0
 for route,segments in routes.items():
  typ=segments[0]['type']
  if typ not in ('Water','Sewer') or len(segments)<8:continue
  if route.startswith('FEEDER'):continue
  for frac in (.32,.70):
   rr=segments[min(len(segments)-1,int(len(segments)*frac))]
   a=Vector((float(rr['ax_m']),float(rr['ay_m']),float(rr['az_m'])*1.35))
   b=Vector((float(rr['bx_m']),float(rr['by_m']),float(rr['bz_m'])*1.35))
   axis=(b-a).normalized();pt=(a+b)*.5;radius=float(rr['radius_m'])
   radial=axis.cross(Vector((0,0,1)));radial=radial.normalized() if radial.length>1e-6 else Vector((1,0,0))
   radial2=axis.cross(radial).normalized()
   for off in (-.10,.10):cyl('illustrative pipe flange collar',pt+axis*(off-.045),pt+axis*(off+.045),radius*1.27,steel,steps=24)
   cyl('illustrative sealing gasket',pt-axis*.045,pt+axis*.045,radius*1.08,rubber,steps=24)
   for j in range(6):
    t=2*pi*j/6;v=pt+radius*1.155*(radial*cos(t)+radial2*sin(t))
    cyl('illustrative flange hex fastener',v-axis*.16,v-axis*.112,.036,steel,steps=6)
    cyl('illustrative flange hex fastener',v+axis*.112,v+axis*.16,.036,steel,steps=6)
   flange_count+=1
 # Surface cut edges detailed with interleaved native section textures, preserving the viewing void.
 for sign in (-1,1):
  for zz,mat in ((-2.47,sand),(-4.80,earth),(-7.0,rock)):
   for k in range(18):
    y=-11.1+k*1.58
    length=.60+random.random()*.67
    box('layered fracture edge band',(sign*19.965,y,zz+random.uniform(-.31,.31)),(.055,length,.055+random.random()*.065),mat,None,.003)
 # Model identity and compact material key on outer plinth, a physical label not new numerical data.
 label('study title','SUBTERRAX  |  SYNTHETIC UTILITY CUTAWAY',(0,-13.54,-8.69),.42,ivory)
 for x,txt,mat in [(-15,'WATER',water),(-8,'POWER',power),(-1,'SEWER',sewer),(6,'FIBER',fiber),(13,'OVERLAP',warning)]:
  box('utility legend swatch',(x-1.50,-13.54,-9.01),(.38,.10,.16),mat,None,.015)
  label('utility material key',txt,(x,-13.61,-9.01),.24,warm)
 main=camera('hero utility district',(31,-47,30),(0,3,-3.4),58.5)
 camera('utility connection detail',(-10,-17,0),(-10,-3,-3.4),15)
 camera('street and strata detail',(20,-7,12),(10,16,-2.5),24)
 target=(0,3,-2.5);scale=2.15
# New independent bright studio design. Existing original light objects/data retained.
area('large warm key',(16*scale,-20*scale,28*scale),target,7000*scale**2,17*scale,(1,.91,.80))
area('front softbox',(-19*scale,-25*scale,16*scale),target,4200*scale**2,19*scale,(.85,.92,1))
area('edge and rooftop', (9*scale,22*scale,27*scale),target,5900*scale**2,14*scale,(1,.93,.83))
s.world=bpy.data.worlds.new('V3 | neutral bright studio');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.40,.45,.51,1);bg.inputs['Strength'].default_value=.65
s.camera=main
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=48;s.cycles.use_denoising=False
s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=1440;s.render.resolution_y=900;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.55
s.frame_set(frame);bpy.context.view_layer.update()
after={name:fingerprint(s.objects[name]) for name in before}
assert before==after, [name for name in before if before[name]!=after[name]]
assert all(sha(src/f)==h for f,h in manifest.items())
destination=out/(project+'_V3_Refined.blend')
s.render.filepath=str(out/(project+'_V3_Actual_Render.png'))
bpy.ops.wm.save_as_mainfile(filepath=str(destination),compress=True)
qa={'project':project,'source_premium_sha256':sha(src/(project+'_Premium.blend')),'source_members_verified':len(manifest),'source_before_geometry_fingerprints':before,'source_objects':len(before),'source_animation_objects':len(anim_names),'preserved_source_geometry_and_animation':before==after,'added_objects':len(collection.objects),'total_objects':len(s.objects),'frame':frame,'output_sha256':sha(destination),'camera':s.camera.name,'resolution':[1440,900],'samples':48,'threads':2,'scope':'visual derivative only; synthetic reduced-order model/utility geometry unchanged; new architectural detail and connection hardware illustrative, not physical or survey validation'}
if project=='SUBTERRAX':qa['added_visual_flange_assemblies']=flange_count
(out/'build_qa.json').write_text(json.dumps(qa,indent=2))
print('V3_BUILD_OK',project,len(before),len(collection.objects),len(s.objects),frame,len(anim_names),flush=True)
import os
if os.environ.get('V3_RENDER')=='1':
    bpy.ops.render.render(write_still=True)
    png=out/(project+'_V3_Actual_Render.png')
    assert png.exists() and png.stat().st_size>1000
    print('V3_RENDER_OK',project,png.stat().st_size,sha(png),flush=True)
