import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector
from math import pi, sin, cos
# Invocation arguments: PROJECT and output path; an existing native .blend must be loaded.
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
assert len(args)==2, 'Use -- TERRASHIELD|SUBTERRAX output.blend'
project=args[0].upper()
assert project in {'TERRASHIELD','SUBTERRAX'}
out=Path(args[1]).resolve()
source=Path(bpy.data.filepath).resolve()
assert source!=out and out.suffix=='.blend'
assert source.exists()
s=bpy.context.scene
old_frame=s.frame_current
source_objects=set(o.name for o in s.objects)
source_animations={o.name:len(o.animation_data.action.fcurves) for o in s.objects if o.animation_data and o.animation_data.action}
source_part_count=len(source_objects)
added=bpy.data.collections.new('PREMIUM | architectural surface detailing')
s.collection.children.link(added)
# Physically-based materials: procedural noise gives restrained surface texture, no external dependencies.
def pbr(name, rgb, metal=0.0, rough=.48, scale=35., bump=.055, detail=2.):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    n=m.node_tree.nodes; L=m.node_tree.links
    bs=n.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*rgb,1)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=detail
    coords=n.new('ShaderNodeTexCoord');L.new(coords.outputs['Object'],tex.inputs['Vector'])
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.12
    ramp.color_ramp.elements[0].color=tuple(max(0,c*.70) for c in rgb)+(1,)
    ramp.color_ramp.elements[1].position=.90
    ramp.color_ramp.elements[1].color=tuple(min(1,c*1.16+.018) for c in rgb)+(1,)
    L.new(tex.outputs['Fac'],ramp.inputs['Fac'])
    L.new(ramp.outputs['Color'],bs.inputs['Base Color'])
    if bump:
        b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.018
        L.new(tex.outputs['Fac'],b.inputs['Height']);L.new(b.outputs['Normal'],bs.inputs['Normal'])
    return m
concrete=pbr('P | precast architectural concrete',(.46,.49,.49),.0,.65,18,.16)
stone=pbr('P | dark mineral stone',(.055,.064,.078),.02,.68,13,.17)
chrome=pbr('P | machined stainless steel',(.40,.45,.50),.92,.25,75,.035)
steel=pbr('P | brushed structural steel',(.18,.23,.28),.80,.36,55,.04)
brass=pbr('P | brushed bronze assembly accent',(.38,.14,.047),.78,.32,60,.04)
rubber=pbr('P | bearing elastomer',(.047,.049,.052),.03,.72,35,.11)
glass=pbr('P | tinted facade glazing',(.075,.19,.25),.18,.18,5,.0)
white=pbr('P | painted architectural ivory',(.72,.73,.68),.0,.47,28,.02)
asphalt=pbr('P | tarmac aggregate',(.078,.08,.085),.0,.80,43,.22)
earth=pbr('P | stratified reddish soil',(.24,.117,.057),.0,.90,12,.24)
sand=pbr('P | ochre granular layer',(.40,.30,.16),.0,.84,26,.30)
rock=pbr('P | lower slate geology',(.18,.20,.23),.02,.79,9,.25)
water=pbr('P | blue utility pipe coating',(.035,.37,.54),.14,.30,28,.02)
power=pbr('P | orange utility conduit polymer',(.67,.21,.025),.08,.38,28,.02)
sewer=pbr('P | ochre sewer pipe',(.27,.30,.13),.12,.48,22,.03)
fiber=pbr('P | violet fiber sleeve',(.31,.12,.52),.05,.38,28,.02)
red=pbr('P | nominal overlap accent',(.71,.04,.025),.12,.31,30,.02)
gold=pbr('P | proposed path amber',(.82,.56,.04),.15,.37,30,.01)
def setmat(o,m):
    if hasattr(o.data,'materials'):
        o.data.materials.clear()
        o.data.materials.append(m)
def box(name,loc,dims,m,bevel=.02,parent=None,rotation=0.):
    x,y,z=[d*.5 for d in dims]
    mesh=bpy.data.meshes.new(name+' mesh')
    mesh.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    mesh.update()
    ob=bpy.data.objects.new(name,mesh);added.objects.link(ob)
    if parent:ob.parent=parent
    ob.location=loc;ob.rotation_euler.z=rotation;setmat(ob,m)
    if bevel>0:
        b=ob.modifiers.new('Edge radius | illustrative','BEVEL');b.width=min(bevel,min(dims)*.25);b.segments=2
        ob.modifiers.new('Weighted surface normals','WEIGHTED_NORMAL')
    return ob
def cylinder(name,a,b,r,m,parent=None,steps=16):
    # Direct mesh construction, no per-object operator dependency.
    a,b=Vector(a),Vector(b)
    d=b-a;h=d.length*.5
    assert h>0 and r>0
    verts=[(r*cos(2*pi*i/steps),r*sin(2*pi*i/steps),z) for z in (-h,h) for i in range(steps)]
    faces=[tuple(reversed(range(steps))),tuple(range(steps,2*steps))]
    for i in range(steps):
        j=(i+1)%steps;faces.append((i,j,j+steps,i+steps))
    mesh=bpy.data.meshes.new(name+' mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(name,mesh);added.objects.link(ob)
    if parent:ob.parent=parent
    ob.location=(a+b)*.5;ob.rotation_euler=d.to_track_quat('Z','Y').to_euler();setmat(ob,m)
    for p in mesh.polygons:
        if len(p.vertices)==4:p.use_smooth=True
    return ob
# Original model semantic material upgrades. Restrict to the chosen source scene.
for o in list(s.objects):
    n=o.name.lower()
    if o.type=='FONT':
        # Remove visual overlays in this DERIVATIVE only; numeric CSVs and labeled source stay intact.
        o.hide_render=True
        continue
    if o.type not in {'MESH','CURVE'}:continue
    if project=='TERRASHIELD':
        if 'bearing' in n:setmat(o,rubber if 'elastomer' in n else steel)
        elif 'platform' in n:setmat(o,steel)
        elif 'foundation' in n or 'slab' in n or 'footing' in n:setmat(o,concrete)
        elif 'rear cladding' in n or 'glass' in n:setmat(o,glass)
        elif 'story column' in n or 'story beam' in n:setmat(o,steel)
        elif 'roof' in n:setmat(o,brass if 'isolated' in n else steel)
        elif 'pedestal' in n:setmat(o,stone)
    else:
        if n.startswith('water-'):setmat(o,water)
        elif n.startswith('power-'):setmat(o,power)
        elif n.startswith('sewer-'):setmat(o,sewer)
        elif n.startswith('fiber-'):setmat(o,fiber)
        elif 'overlap ' in n or 'clash flag' in n:setmat(o,red)
        elif 'proposed swept axis' in n:setmat(o,gold)
        elif 'strata' in n or 'geological stratum' in n:
            # Preserve strata differentiation based on vertical location.
            setmat(o,sand if o.location.z>-3.5 else earth if o.location.z>-6 else rock)
        elif 'plinth' in n:setmat(o,stone)
        elif 'bedrock' in n:setmat(o,rock)
        elif 'street deck' in n:setmat(o,asphalt)
        elif 'building' in n and 'footprint' not in n:setmat(o,white)
        elif 'glazing' in n:setmat(o,glass)
        elif 'roof' in n:setmat(o,steel)
def camera(n,loc,target,lens=45,ortho=None):
    d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);added.objects.link(o)
    o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    if ortho is not None:d.type='ORTHO';d.ortho_scale=ortho
    else:d.type='PERSP';d.lens=lens
    d.clip_end=1000
    return o
def area(n,loc,target,power,size,color):
    d=bpy.data.lights.new(n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
    o=bpy.data.objects.new(n,d);added.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
if project=='TERRASHIELD':
    # Objects parented to the original response groups retain their data-driven location.
    groups=[o for o in list(s.objects) if o.type=='EMPTY' and 'response x9' in o.name]
    assert len(groups)==16,[(o.name,o.type) for o in groups]
    for group in groups:
        key=group.name.split(' | ')[0].lower()
        i=int(group.name.split('floor ')[1].split(' | ')[0])-1
        cx=-5 if key=='fixed' else 5
        z=(.35 if key=='fixed' else .69)+i*1.13
        # Add architecturally detailed side window wall and front outer bracing.
        for side in (-1,1):
            x=cx+side*2.74
            for y in (-.25,.55,1.35):
                box('P | facade infill panel',(x,y,z+.64),(.045,.65,.64),glass,.008,group)
                box('P | glazing mullion',(x,y-.36,z+.64),(.08,.042,.77),chrome,.004,group)
            for zz in (.29,.97):
                box('P | facade transom',(x,.46,z+zz),(.075,2.37,.07),steel,.008,group)
            # Braces are visual cutaway articulation, not verified member sizing.
            x0=cx+side*2.54;x1=cx+side*1.17
            for aa,bb in [((x0,-1.64,z+.26),(x1,-1.64,z+.95)),((x1,-1.64,z+.26),(x0,-1.64,z+.95))]:
                cylinder('P | exposed diagonal bracing',aa,bb,.050,brass,group,12)
            for xx in (x0,x1):
                box('P | connection gusset',(xx,-1.69,z+.27),(.20,.04,.16),steel,.006,group)
        # Data-driven native floor group preserves original room motion.
        box('P | interior core',(cx+.70,.88,z+.63),(.46,.72,.78),concrete,.012,group)
        for xx in (cx-.72,cx+.2,cx+.97):
            box('P | interior desk',(xx,-.20,z+.43),(.57,.60,.05),white,.01,group)
            box('P | pedestal',(xx,-.20,z+.30),(.09,.10,.26),steel,.004,group)
            box('P | monitor silhouette',(xx,-.08,z+.58),(.39,.045,.22),rubber,.009,group)
        for xx in (cx-2.54,cx-1.69,cx-.84,cx,cx+.84,cx+1.69,cx+2.54):
            box('P | back facade rail',(xx,1.76,z+.63),(.045,.065,.72),chrome,.005,group)
        if i==7:
            roofz=z+1.25
            for xx in (cx-1.35,cx+1.35):
                box('P | roof service housing',(xx,.65,roofz+.24),(1.16,.85,.38),steel,.025,group)
                for yy in (.38,.52,.66,.80):
                    box('P | roof service louver',(xx,yy,roofz+.44),(.99,.06,.045),chrome,.006,group)
    # Foundation detail, isolation assembly distinguished from other source components.
    for cx in (-5,5):
        for xx in (cx-2.23,cx,cx+2.23):
            for yy in (-1.38,1.38):
                box('P | conceptual foundation footing',(xx,yy,.05),(.73,.68,.20),concrete,.03)
    for x in (2.75,7.25):
        for y in (-1.38,1.38):
            # Segmented visual collar automatically follows existing base when source parent exists;
            # static supports deliberately remain static. No physical deformation or safety claim.
            for ring in range(6):
                cylinder('P | conceptual isolator exposed collar',(x,y,.15+ring*.044),(x,y,.183+ring*.044),.38,chrome if ring%2 else rubber,steps=20)
            cylinder('P | illustrative damper body',(x-.55,y,.25),(x+.04,y,.25),.09,brass)
            cylinder('P | illustrative damper piston',(x+.01,y,.25),(x+.57,y,.25),.045,chrome)
    main=camera('P | main structure perspective',(19,-41,18),(0,0,4.8),ortho=27.5)
    camera('P | conceptual isolation detail',(9,-8,3),(5,-.5,.60),lens=50)
    camera('P | cutaway architectural detail',(-7,-10,7),(-5,0,5),lens=58)
    center=(0,0,4.0);scale=1.;world_size=120
else:
    # Preserve existing underground pipes and exact clash centers; add architectural and geological realism.
    # Use existing rear street geometry dimensions instead of assuming baseline/v2 equivalent.
    street=next((o for o in s.objects if o.name.lower().startswith('rear street deck')),None)
    assert street is not None
    ystreet=street.location.y
    streetwidth=float(street.dimensions.y)
    ymax=ystreet+streetwidth/2.
    for x in range(-18,19,3):
        box('P | precast sidewalk curb',(x,ymax-.12,.08),(2.92,.24,.15),concrete,.022)
        for i in range(3):
            box('P | expansion-jointed pavement',(x-.9+i*.9,ymax-.38,.055),(.86,.31,.09),concrete,.009)
    for x in (-15,-7,2,10,17):
        yy=ystreet
        cylinder('P | cast manhole cover',(x,yy,.026),(x,yy,.105),.40,steel,steps=32)
        for i in range(-3,4):
            box('P | cast cover rib',(x+i*.083,yy,.116),(.022,.47,.026),chrome,.003)
    for x in (-18,-9,0,9,18):
        yy=ymax-.25
        box('P | road water inlet',(x,yy,.11),(.52,.29,.08),steel,.012)
        for i in range(-2,3):
            box('P | storm grate rib',(x+i*.085,yy,.16),(.03,.26,.025),chrome,.003)
    # Detail only actual rear building masses; do not add fabricated district map.
    buildings=[o for o in list(s.objects) if o.name.lower().startswith('synthetic building mass')]
    for b in buildings:
        x,y,z=b.location;w,d,h=b.dimensions;front=y-d/2-.04
        for floorz in [z-h/2+.33+i*.58 for i in range(max(1,int(h/.58)))]:
            if floorz>=z+h/2-.06:continue
            for k in range(5):
                xx=x-w*.39+k*w*.195
                box('P | recessed architectural window',(xx,front,floorz),(.56,.035,.34),glass,.006)
                box('P | window sill',(xx,front-.02,floorz-.19),(.61,.10,.04),chrome,.006)
        for xx in (x-w*.47,x+w*.47):
            box('P | facade pilaster',(xx,front,z),(.10,.12,h*.91),concrete,.008)
        box('P | entrance shadow frame',(x,front-.06,z-h/2+.37),(.62,.12,.73),rubber,.009)
        roofz=z+h/2+.23
        box('P | rooftop access housing',(x+.62,y,roofz),(.62,.50,.39),steel,.032)
        for yy in (y-.16,y-.03,y+.10):
            box('P | rooftop louver',(x+.62,yy,roofz+.21),(.54,.055,.028),chrome,.003)
    # Add geology section markings with irregular non-structural stone palette without obscuring pipes.
    # No new underground utility centerlines or nominal clashes are created.
    for side in (-1,1):
        for zz,m in ((-2.1,sand),(-4.25,earth),(-6.45,rock)):
            for k in range(12):
                yy=-10+k*1.8
                box('P | exterior strata joint relief',(side*19.96,yy,zz),(.035,1.20,.055),m,.004)
    # Camera should frame the district, not empty outer space. Use full cutaway + two close-ups.
    main=camera('P | complete utility cutaway',(32,-48,34),(0,2,-3),ortho=64)
    camera('P | close utility intersection',(-5,-18,2),(-11,-3,-3.2),lens=50)
    camera('P | nominal near-pass inspection',(8,-15,1.5),(3.8,-1,-1.0),lens=58)
    center=(0,1,-2);scale=2.2;world_size=210
# Studio-style image grounded in physical materials. No generated texture images and no HDRI files.
for o in list(s.objects):
    if o.type=='LIGHT':o.hide_render=True
area('P | broad warm key',(20*scale,-22*scale,34*scale),center,3100*scale**2,12*scale,(1.0,.87,.72))
area('P | cool fill',(-21*scale,-5*scale,18*scale),center,1750*scale**2,16*scale,(.73,.84,1.0))
area('P | soft rear rim',(7*scale,20*scale,30*scale),center,3900*scale**2,10*scale,(.81,.90,1.0))
# Shadow catcher-like studio plane, actual solid geometry.
floorz=-.72 if project=='TERRASHIELD' else -9.30
box('P | studio ground',(0,0,floorz-.09),(world_size,world_size,.18),stone,.0)
s.world=bpy.data.worlds.new('P | neutral studio world')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.16,.20,.25,1);bg.inputs['Strength'].default_value=.42
s.camera=main
s.render.engine='CYCLES'
s.cycles.device='CPU';s.cycles.samples=32
s.cycles.use_denoising=True
s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.filepath=str(out.with_suffix('.png'))
try:s.view_settings.view_transform='AgX'
except Exception:pass
s.frame_set(old_frame)
# No animation replacement; verify exact count of native source actions and additive geometry.
assert all(bpy.data.objects.get(n) is not None for n in source_objects)
for n,c in source_animations.items():
    ob=bpy.data.objects[n]
    assert ob.animation_data and ob.animation_data.action and len(ob.animation_data.action.fcurves)==c
assert not bpy.data.libraries
assert len(added.objects)>100
s['premium_scope']='Architectural visual derivative; input numerical model assumptions unchanged; no safety/real survey claim.'
s['premium_source_name']=source.name
s['premium_frame']=old_frame
bpy.ops.wm.save_as_mainfile(filepath=str(out))
report={'project':project,'source':source.name,'source_objects':source_part_count,'added_objects':len(added.objects),'total_objects':len(s.objects),'source_animation_object_count':len(source_animations),'frame':old_frame,'camera_names':[o.name for o in added.objects if o.type=='CAMERA'],'renderer':s.render.engine,'status':'source staging only; actual render and fresh reopen QA pending','scope':'visual derivative; numerical source unaffected'}
out.with_suffix('.json').write_text(json.dumps(report,indent=2))
print('PREMIUM_STAGED',json.dumps(report))
