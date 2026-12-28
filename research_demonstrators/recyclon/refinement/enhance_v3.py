"""Additive material/geometry/camera presentation refinement only. Existing math and animation unchanged."""
import bpy, bmesh, math, random, pathlib, json, hashlib, sys
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent
kind=sys.argv[sys.argv.index('--')+1].upper()
assert kind in ('HYDROGUARD','RECYCLON')
root=P/kind;out=P/(kind+'_V3');out.mkdir(exist_ok=True)
S=bpy.context.scene; rng=random.Random(839 if kind=='HYDROGUARD' else 53141)
assert pathlib.Path(bpy.data.filepath).name==kind+'.blend'
S.frame_set(289 if kind=='HYDROGUARD' else 225)
originals=list(S.objects); original_names=sorted(o.name for o in originals)
def fseq(v):return [round(float(x),10) for x in v]
def objsig(o):
 # Geometry/animation hashes deliberately exclude look-development parameters of material datablocks.
 a=o.animation_data.action if o.animation_data else None
 action=[]
 if a:
  for f in a.fcurves:
   action.append([f.data_path,f.array_index,[(fseq(k.co),fseq(k.handle_left),fseq(k.handle_right),k.interpolation) for k in f.keyframe_points]])
 geom=None
 if o.type=='MESH':
  mesh=o.data
  geom=hashlib.sha256(json.dumps([[(round(v.co.x,8),round(v.co.y,8),round(v.co.z,8)) for v in mesh.vertices],[list(p.vertices) for p in mesh.polygons]],separators=(',',':')).encode()).hexdigest()
 elif o.type=='FONT':geom=o.data.body
 return hashlib.sha256(json.dumps([o.type,fseq(o.location),fseq(o.rotation_euler),fseq(o.scale),o.parent.name if o.parent else None,geom,[m.name for m in o.data.materials] if hasattr(o.data,'materials') else [],action,{k:str(o[k]) for k in sorted(o.keys())}],sort_keys=True,separators=(',',':')).encode()).hexdigest()
original_signature={o.name:objsig(o) for o in originals}
scene_original={k:str(S[k]) for k in sorted(S.keys()) if k != "cycles"}
# All new objects are explicitly in one removable collection. Original object transforms/meshes/actions untouched.
coll=bpy.data.collections.new('V3 | Presentation detail (illustrative)')
S.collection.children.link(coll)
def material(name,c,rough=.55,metal=0):
 m=bpy.data.materials.new('V3 '+name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1)
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 return m
def micro(m,scale=70,strength=.09,dist=.018,rough=None,noise_rough=None,color_variation=0):
 if not m or not m.use_nodes:return
 nd=m.node_tree.nodes;lk=m.node_tree.links;p=nd.get('Principled BSDF')
 if p is None:return
 if rough is not None:p.inputs['Roughness'].default_value=rough
 coords=nd.new('ShaderNodeTexCoord');coords.label='Procedural presentation micro-surface'
 noise=nd.new('ShaderNodeTexNoise');noise.label='Micro texture (not engineering data)';noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=2.4;noise.inputs['Roughness'].default_value=.72
 lk.new(coords.outputs['Generated'],noise.inputs['Vector'])
 bump=nd.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=dist
 lk.new(noise.outputs['Fac'],bump.inputs['Height']);lk.new(bump.outputs['Normal'],p.inputs['Normal'])
 if noise_rough is not None:
  mrange=nd.new('ShaderNodeMapRange');mrange.inputs['To Min'].default_value=noise_rough[0];mrange.inputs['To Max'].default_value=noise_rough[1];lk.new(noise.outputs['Fac'],mrange.inputs['Value']);lk.new(mrange.outputs['Result'],p.inputs['Roughness'])
 if color_variation:
  c=list(p.inputs['Base Color'].default_value);r=nd.new('ShaderNodeValToRGB')
  r.color_ramp.elements[0].position=.12;r.color_ramp.elements[0].color=tuple(max(0,min(1,x*(1-color_variation))) for x in c[:3])+(1,)
  r.color_ramp.elements[1].position=.88;r.color_ramp.elements[1].color=tuple(max(0,min(1,x*(1+color_variation))) for x in c[:3])+(1,)
  lk.new(noise.outputs['Fac'],r.inputs['Fac']);lk.new(r.outputs['Color'],p.inputs['Base Color'])
 return p
def mesh(name,verts,faces,m,loc=(0,0,0),smooth=False):
 me=bpy.data.meshes.new('V3 '+name);me.from_pydata(verts,[],faces);me.update()
 o=bpy.data.objects.new('V3 | '+name,me);coll.objects.link(o);o.location=loc
 if m:me.materials.append(m)
 if smooth:
  for f in me.polygons:f.use_smooth=True
 return o
def box(name,loc,size,m,bevel=0,rot=None):
 a,b,c=[float(v)/2 for v in size]
 o=mesh(name,[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,loc)
 if rot:o.rotation_euler=rot
 if bevel:
  mod=o.modifiers.new('Edge softness','BEVEL');mod.width=bevel;mod.segments=2;mod=o.modifiers.new('Weighted normal','WEIGHTED_NORMAL')
 return o
def cyl(name,loc,r,h,m,axis='Z',n=20,bevel=0):
 v=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for z in (-h/2,h/2) for i in range(n)]
 f=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 o=mesh(name,v,f,m,loc)
 for pp in o.data.polygons[2:]:pp.use_smooth=True
 if axis=='X':o.rotation_euler.y=math.pi/2
 elif axis=='Y':o.rotation_euler.x=math.pi/2
 if bevel:
  mod=o.modifiers.new('Edge softness','BEVEL');mod.width=bevel;mod.segments=2;mod=o.modifiers.new('Weighted normal','WEIGHTED_NORMAL')
 return o
def rod(name,a,b,r,m,n=12):
 a,b=Vector(a),Vector(b);d=b-a;o=cyl(name,(a+b)/2,r,d.length,m,n=n);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def prototype_ico(name,m):
 me=bpy.data.meshes.new('V3 '+name);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);bm.to_mesh(me);bm.free();me.materials.append(m)
 for f in me.polygons:f.use_smooth=True
 return me
def instance(name,me,loc,sz):
 o=bpy.data.objects.new('V3 | '+name,me);coll.objects.link(o);o.location=loc;o.scale=sz;return o
def label(name,text,loc,size,m,rot=(0,0,0)):
 c=bpy.data.curves.new('V3 '+name,'FONT');c.body=text;c.size=size;c.align_x='CENTER';c.extrude=.002
 o=bpy.data.objects.new('V3 | '+name,c);coll.objects.link(o);o.location=loc;o.rotation_euler=rot;o.data.materials.append(m);return o
def panel_wire_mesh(name,x0,x1,y,z0,z1,m,step=.15):
 # One batched mesh per panel. Small crossed wires remain translucent through actual open geometry.
 verts=[];faces=[];r=.018
 def beam(a,b,sz):
  x,y,z=a; xx,yy,zz=b; cx,cy,cz=(x+xx)/2,(y+yy)/2,(z+zz)/2
  sx,sy,sz=sz;dx,dy,dz=sx/2,sy/2,sz/2;k=len(verts)
  verts.extend([(cx+u*dx,cy+v*dy,cz+w*dz) for u,v,w in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]])
  faces.extend(tuple(k+i for i in f) for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 for i in range(int((x1-x0)/step)+1):
  x=x0+i*step;beam((x,y,z0),(x,y,z1),(r,r,z1-z0))
 for i in range(int((z1-z0)/step)+1):
  z=z0+i*step;beam((x0,y,z),(x1,y,z),(x1-x0,r,r))
 return mesh(name,verts,faces,m)
# High quality procedural materials. No image assets; materials make no data or physics claims.
if kind=='HYDROGUARD':
 asphalt=bpy.data.materials['Asphalt'];micro(asphalt,96,.22,.026,.78,(.72,.88),.21)
 for n in ['Warm concrete','Light concrete','Concrete paving','Concrete channel liner','Sandstone','Terracotta brick','Graphite rooftop','Dry ground']:
  m=bpy.data.materials.get(n);micro(m,46,.12,.015,.70,(.58,.81),.13)
 p= micro(bpy.data.materials['Blue glazing'],6,.025,.005,.20,(.17,.25),0)
 p.inputs['Metallic'].default_value=.34;p.inputs['Coat Weight'].default_value=.32;p.inputs['Coat Roughness'].default_value=.19
 for n in range(4):
  p=micro(bpy.data.materials['Depth '+str(n)],5.0,.16,.012,.19,(.14,.28),.035)
  p.inputs['IOR'].default_value=1.333;p.inputs['Coat Weight'].default_value=.44;p.inputs['Coat Roughness'].default_value=.17
 micro(bpy.data.materials['Park lawn'],58,.18,.026,.82,(.72,.89),.20)
 parapet=material('concrete coping',(.44,.47,.48),.72);roofdark=material('worn dark roof flashing',(.11,.13,.14),.68,.22)
 fanmat=material('HVAC aluminium',(.52,.57,.60),.32,.63);black=material('vent shadow',(.035,.045,.048),.76)
 metal=material('street galvanized steel',(.26,.30,.31),.40,.66);paint=material('bright lane marking',(.83,.86,.81),.61)
 wood=material('tree branching',(.22,.12,.062),.86)
 foliage=[material('tree foliage '+str(i),c,.88) for i,c in enumerate([(.09,.25,.095),(.12,.33,.10),(.17,.39,.12),(.065,.19,.075)])]
 for fm in foliage:micro(fm,25,.18,.02,.87,(.77,.90),.21)
 leafgeo=[prototype_ico('leaf cluster '+str(i),m) for i,m in enumerate(foliage)]
 builds=[o for o in originals if o.name.startswith('Building (') and o.type=='MESH']
 for i,b in enumerate(builds):
  x,y,z=b.location;w,d,h=b.dimensions;top=z+h/2+.085
  # Roof parapet + corner cap with real depth around the existing roof coping.
  for dy in [-d/2,d/2]:box('roof safety wall',(x,y+dy,top+.035),(w+.08,.046,.085),parapet,.009)
  for dx in [-w/2,w/2]:box('roof safety wall',(x+dx,y,top+.035),(.046,d,.085),parapet,.009)
  if i%3==0:
   fx,fy=x-.36,y+.17
   cyl('HVAC fan surround',(fx,fy,top+.226),.115,.026,fanmat,bevel=.005)
   cyl('HVAC vent aperture',(fx,fy,top+.241),.086,.007,black)
   for j in range(5):
    th=j*math.tau/5;box('fan grille blade',(fx+.043*math.cos(th),fy+.043*math.sin(th),top+.252),(.09,.016,.008),fanmat,rot=(0,0,th+.35))
   cyl('fan motor hub',(fx,fy,top+.253),.022,.012,fanmat)
  if i%4==0:
   # Subtle downpipe and plinth entry steps. Details are architectural only.
   rod('roof rainwater downpipe',(x+w/2+.022,y-d*.37,z-h/2+.05),(x+w/2+.022,y-d*.37,top),.025,metal)
   for j in range(2):box('entry stair tread',(x,y-d/2-.17-j*.07,z-h/2+.035-j*.014),(.48,.15+j*.05,.04),parapet,.005)
 # Expand existing low-poly trees using layered, irregular native clusters.
 trees=[o for o in originals if o.type=='MESH' and any(m and m.name=='Tree canopy' for m in o.data.materials)]
 for i,t in enumerate(trees):
  x,y,z=t.location;rx=.36
  for j in range(5):
   th=j*math.tau/5+rng.uniform(-.20,.20);rr=.16+rng.random()*.09
   inst=instance('tree crown cluster',leafgeo[(i+j)%4],(x+rr*math.cos(th),y+rr*math.sin(th),z+rng.uniform(-.09,.14)),(.23+rng.random()*.1,.23+rng.random()*.08,.28+rng.random()*.12))
  for j in range(2):rod('tree branch',(x,y,z-.31),(x+.15*(1 if j else -1),y+.08,z-.04),.028,wood)
 # Mark crosswalks at synthetic road intersections, not altering road accessibility solver geometry.
 cells={o.name:o for o in originals if o.name.startswith('Terrain cell (')}
 for xi in (3,8):
  for yi in (2,7,10):
   o=cells.get('Terrain cell '+str((xi,yi)))
   if not o:continue
   x,y,z=o.location;z+=.18+.020
   for q in (-.52,-.26,0,.26,.52):
    box('pedestrian crossing stripe',(x+q,y-1.02,z),(.11,.44,.012),paint)
    box('pedestrian crossing stripe',(x-.99,y+q,z),(.42,.11,.012),paint)
 # Guardrail at the conceptual retention exhibit, never part of numerical water network.
 for xx in range(-4,5):
  cyl('basin guard post',(xx,23.46,.62),.035,.48,metal)
 rod('basin guard top',(-4.17,23.46,.85),(4.17,23.46,.85),.028,metal)
 rod('basin guard lower',(-4.17,23.46,.64),(4.17,23.46,.64),.023,metal)
 for xx in (-3.25,3.25):
  box('conceptual basin concrete step',(xx,21.1,.12),(.65,.54,.14),parapet,.02)
 # Small informational scale exhibit outside the numerical region (no traffic/flow assertion).
 S['v3_visual_scope']='Additive roof/foliage/crosswalk/retention guard details; model depth bands preserved; no additional hydraulic simulation.'
 target=(0,-.7,1.2);eye=(43,-58,46);ortho=72
 floor_z=-1.09
else:
 for n in ['Factory epoxy','Rubber belt','White paint','Dark graphite','Safety orange','Safety yellow','Robot blue','Brushed steel','Aluminium']:
  m=bpy.data.materials.get(n);rr=(.68,.78) if n in ['Factory epoxy','Rubber belt'] else (.27,.43) if n in ['Brushed steel','Aluminium','Robot blue'] else (.43,.62)
  micro(m,80 if n=='Factory epoxy' else 55,.14,.015,rr[0],rr,.09)
 p=micro(bpy.data.materials['Scanner glass'],12,.035,.006,.20,(.14,.24),0);p.inputs['Coat Weight'].default_value=.35
 steel=material('galvanized structural steel',(.45,.49,.52),.31,.78);dark=material('dark oxide and motor body',(.038,.050,.060),.48,.46)
 orange=material('safety amber enamel',(.95,.39,.045),.42);yellow=material('industrial warning yellow',(.94,.66,.08),.48)
 bolt=material('zinc plated hardware',(.63,.65,.66),.28,.75);cable=material('cable conduit',(.045,.050,.055),.67)
 warning=material('floor stripe black',(.028,.036,.04),.78)
 light=material('diffused optical status window',(.12,.48,.54),.27,.22);light.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.025,.28,.34,1);light.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.45
 # Add actual structures around the existing conveyor and fixed robot pedestal; never attach to replay items.
 for j,x in enumerate((-6.9,0,6.9),1):
  for dx in (-.38,.38):
   for dy in (-.40,.40):
    cyl('robot base anchor head',(x+dx,2.25+dy,.79),.066,.065,bolt,n=6,bevel=.008)
    cyl('robot base anchor washer',(x+dx,2.25+dy,.752),.086,.023,steel,n=16)
  # Rear-only cable and guard system: maintains visual access to animated arms.
  box('rear cable tray',(x,4.96,2.23),(4.9,.32,.14),dark,.015)
  for z in (1.98,2.23):
   rod('MCC conduit',(x+1.04,4.62,z),(x+1.04,4.62,.26),.037,cable)
  rod('MCC tray transition',(x+1.04,4.62,2.23),(x+1.04,4.96,2.23),.037,cable)
  for dx in (-2.55,2.55):
   box('rear guard post',(x+dx,5.15,1.30),(.14,.14,2.6),orange,.015)
   box('rear guard footplate',(x+dx,5.15,.09),(.27,.26,.07),steel,.015)
  for z in (.25,2.50):
   box('rear guard frame',(x,5.15,z),(5.2,.105,.11),orange,.015)
  panel_wire_mesh('rear safety mesh',x-2.48,x+2.48,5.17,.34,2.42,steel,.20)
  # Floor chevrons mark access zones, not certified safety separation.
  for j2 in range(7):
   a=x-2.67+j2*.82;box('industrial aisle marker',(a,-2.1,.077),(.42,.12,.021),yellow,rot=(0,0,.48))
 for y in (-.99,.99):
  for x in range(-10,11,2):
   cyl('conveyor frame hex hardware',(x,y,.84),.047,.039,bolt,'Y',6,.005)
  for x in range(-10,11,4):
   rod('conveyor diagonal support',(x-.6,y,.18),(x+.5,y,.67),.043,steel)
 # Conveyor drive: visually detailed motor, vent fins and shaft guard at discharge.
 box('discharge motor mounting plate',(10.52,1.24,.64),(.96,.43,.095),steel,.02)
 cyl('discharge drive motor',(10.52,1.32,.92),.26,.66,dark,'X',28,.025)
 for x in [10.25+i*.064 for i in range(9)]:cyl('motor cooling fin',(x,1.32,.92),.288,.022,steel,'X',24)
 cyl('motor end cap',(10.87,1.32,.92),.274,.07,dark,'X',24,.01)
 box('motor terminal enclosure',(10.48,1.32,1.23),(.40,.28,.18),dark,.025)
 cyl('drive shaft guard',(10.12,1.32,.92),.15,.21,orange,'X',24,.012)
 # Sensor gate detail, not a claim of real camera sensing.
 box('scan head status strip',(-9.9,0,2.64),(.08,1.88,.06),light,.008)
 for y in (-1.34,1.34):
  rod('gate service conduit',(-9.90,y,.18),(-9.90,y,2.68),.034,cable)
  box('sensor junction box',(-10.12,y,1.76),(.24,.20,.37),dark,.022)
 # Reinforce the six bins with visible rounded structural lip and forklift pockets.
 class_names=['PET','HDPE','ALUMINIUM','STEEL','PAPER','RESIDUAL']
 for i,k in enumerate(class_names):
  x=-10+4*i;y=-3.95
  for sx in (-1,1):box('collection bin upper edge '+k,(x+sx*1.0,y,1.41),(.16,2.05,.12),steel,.025)
  for sy in (-1,1):box('collection bin upper edge '+k,(x,y+sy*.97,1.41),(2.11,.16,.12),steel,.025)
  for dx in (-.58,.58):
   box('forklift pocket housing',(x+dx,y-.98,.22),(.36,.19,.19),dark,.018)
   box('fork pocket aperture',(x+dx,y-1.09,.22),(.24,.02,.10),warning,.006)
  for dx in (-.9,.9):
   for dy in (-.87,.87):cyl('bin corner rivet',(x+dx,y+dy,1.49),.026,.018,bolt,n=12)
 # Grounded factory layout details: emergency signage illustrates model, not certified safety.
 label('model visual scope','ILLUSTRATIVE EQUIPMENT / NO PHYSICAL SAFETY VALIDATION',(0,6.14,.075),.20,yellow)
 S['v3_visual_scope']='Presentation-only bolts, rear mesh guards, cable trays, drive motor, collection bin edge/pocket detailing and materials; original replay unchanged.'
 target=(0,-2.4,.75);eye=(27,-43,30);ortho=38.2;floor_z=-.68
# Add neutral studio ground plane and new lights; old lights remain in file and only their render participation changes.
studio=material('warm slate studio background',(.085,.095,.107) if kind=='HYDROGUARD' else (.078,.088,.098),.85)
box('studio backdrop',(0,0,floor_z-.08),(250,250,.16),studio)
for o in originals:
 if o.type=='LIGHT':o.hide_render=True
world=S.world or bpy.data.worlds.new('V3 Studio');S.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.36,.42,1);world.node_tree.nodes['Background'].inputs[1].default_value=.29
def area(name,loc,power,size,color,aim):
 d=bpy.data.lights.new('V3 '+name,'AREA');o=bpy.data.objects.new('V3 | '+name,d);coll.objects.link(o);o.location=loc;d.energy=power;d.shape='DISK';d.size=size;d.color=color;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();return o
if kind=='HYDROGUARD':
 area('warm key',(-22,-24,36),17500,25,(1.0,.91,.80),target)
 area('cool controlled fill',(29,-2,22),9500,20,(.83,.93,1),target)
 area('rim',(-4,30,27),14000,19,(.92,.97,1),target)
else:
 area('warm key',(-15,-19,23),6700,16,(1.0,.90,.77),target)
 area('soft fill',(17,-5,17),3300,15,(.81,.90,1),target)
 area('rim',(0,12,13),4100,10,(.90,.95,1),target)
def camera(name,loc,aim,scale):
 d=bpy.data.cameras.new('V3 '+name);o=bpy.data.objects.new('V3 | '+name,d);coll.objects.link(o);o.location=loc;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();d.type='ORTHO';d.ortho_scale=scale;d.lens=48;return o
S.camera=camera('Portfolio overview',eye,target,ortho)
if kind=='HYDROGUARD':camera('Neighbourhood detail',(25,-35,21),(-2,-3,1.0),27)
else:camera('Robotic workcell detail',(8,-18,9),(0,0.65,1.30),14.8)
S.render.engine='CYCLES';S.cycles.samples=64;S.cycles.use_denoising=False
S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.threads_mode='FIXED';S.render.threads=2
S.render.image_settings.file_format='PNG';S.render.film_transparent=False;S.render.filepath=str(out/(kind+'_V3_Overview.png'));S.view_settings.view_transform='AgX'
try:S.view_settings.look='AgX - Medium High Contrast'
except:pass
S.view_settings.exposure=.1
S.frame_set(289 if kind=='HYDROGUARD' else 225)
for n,sig in original_signature.items():
 assert n in S.objects and objsig(S.objects[n])==sig,('Original mesh or animation changed',n)
assert all(str(S[k])==v for k,v in scene_original.items())
S['v3_original_objects']=len(originals);S['v3_added_objects']=len(coll.objects)
S['v3_original_animation_preserved']=True
result={'project':kind,'old_count':len(originals),'new_count':len(S.objects),'added_count':len(coll.objects),'original_signature_sha256':hashlib.sha256(json.dumps(original_signature,sort_keys=True).encode()).hexdigest(),'original_signatures':original_signature,'scene_original':scene_original,'frame':S.frame_current,'render_settings':{'width':1280,'height':720,'samples':64,'threads':2},'scope':'Native additive geometry/material/lighting/camera update only; original geometry transforms, object metadata and animation keyframes fingerprinted exactly, no new numerical results.'}
(out/'V3_pre_save_integrity.json').write_text(json.dumps(result,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/(kind+'_V3.blend')))
print('V3_SAVED',kind,len(originals),len(S.objects),len(coll.objects),flush=True)
