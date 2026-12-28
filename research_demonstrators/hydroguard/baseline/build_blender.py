# Run with: blender -b -t 2 -P build_blender.py
import bpy, sys, pathlib, random, math
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from hydrology import generate, C,ROAD,BLOCKED,N,SOURCE,TARGET,THRESHOLD
from advanced import extended
scenarios, evidence=generate(P)
animated=extended(P)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S=bpy.context.scene;S.name="HYDROGUARD • blocked-drainage scenario"
rng=random.Random(21);CELL=3.; gap=.035
mats={}
def mat(name,c,rough=.55,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;mats[name]=m;return m
road=mat('Asphalt',(.07,.09,.11));wall=mat('Warm concrete',(.58,.63,.66));wall2=mat('Light concrete',(.75,.72,.66))
roof=mat('Graphite rooftop',(.16,.19,.22));glass=mat('Blue glazing',(.07,.25,.34),.28,.25)
green=mat('Park lawn',(.14,.29,.17));dark=mat('Graphite base',(.026,.046,.063),.65)
white=mat('White markings',(.8,.87,.87));yellow=mat('Route / yellow',(.94,.66,.10))
tree=mat('Tree canopy',(.10,.35,.19));trunk=mat('Tree trunk',(.27,.15,.08))
hospital=mat('Hospital accents',(.68,.13,.11));water=[mat('Depth '+str(i),c,.25,.12) for i,c in enumerate([(.20,.56,.58),(.08,.47,.65),(.035,.28,.66),(.035,.12,.35)])]
brick=mat('Terracotta brick',(.42,.21,.13),.84);sand=mat('Sandstone',(.59,.45,.29),.7)
paving=mat('Concrete paving',(.43,.45,.46),.8);metal=mat('Oxidized drain metal',(.035,.047,.052),.45,.65)
channel=mat('Concrete channel liner',(.31,.35,.37),.7)
red=mat('Blocked',(.90,.12,.06));gray=mat('Dry ground',(.23,.29,.31));orange=mat('Orange trim',(.98,.48,.10))
def box(name,loc,scale,m,bevel=0):
    a,b,c=[v/2 for v in scale]
    verts=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
    faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);S.collection.objects.link(o);o.location=loc;o.data.materials.append(m)
    if bevel:
        mod=o.modifiers.new('Soft architectural edges','BEVEL');mod.width=bevel;mod.segments=2;mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o
def cyl(name,loc,r,depth,m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=r,depth=depth,location=loc);o=bpy.context.object;o.name=name;o.data.materials.append(m);return o
def label(text,loc,size,m,rot=(0,0,0)):
    curve=bpy.data.curves.new(text,'FONT');curve.body=text;curve.align_x='CENTER';curve.size=size;curve.extrude=.006
    o=bpy.data.objects.new('Label | '+text,curve);S.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.data.materials.append(m);return o
def position(p):
    x,y=p;return (x-(N-1)/2)*CELL,(y-(N-1)/2)*CELL
def building(p,x,y,z):
    typ=(p[0]*3+p[1]*5)%4; h=rng.uniform(.65,1.28) if typ==0 else rng.uniform(1.22,2.55)
    w,d=(1.62,1.24) if typ in(0,1) else (1.5,1.52)
    facade=[brick,sand,wall,wall2][typ]
    box('Paved courtyard',(x,y,z+.035),(2.15,2.12,.07),paving,.018)
    b=box('Building '+str(p),(x,y,z+h/2),(w,d,h),facade,.025)
    box('Roof coping',(x,y,z+h+.045),(w+.13,d+.13,.09),roof,.02)
    for yside in(-1,1):
        for f in range(1,int(h/.3)):
            zoff=f*.3
            for j in range(3):
                xx=x+(j-1)*w*.29
                box('Glazing frame',(xx,y+yside*(d/2+.015),z+zoff),(.32,.037,.205),paving)
                box('Dark inset glazing',(xx,y+yside*(d/2+.039),z+zoff),(.255,.018,.15),glass)
            box('Facade cornice',(x,y+yside*(d/2+.022),z+zoff+.13),(w+.06,.05,.035),facade)
    for xside in(-1,1):
        for f in range(1,int(h/.3)):
            for j in range(2):
                yy=y+(j-.5)*d*.47
                box('Side inset window',(x+xside*(w/2+.019),yy,z+f*.3),(.028,.32,.17),glass)
    box('Lobby entrance',(x,y-d/2-.022,z+.16),(.36,.04,.3),glass,.01)
    box('Entrance canopy',(x,y-d/2-.13,z+.34),(.61,.26,.075),roof,.01)
    box('Roof access room',(x+.34,y+.19,z+h+.19),(.39,.42,.23),wall,.015)
    if typ!=0:
        box('HVAC equipment',(x-.34,y+.2,z+h+.15),(.43,.35,.19),wall2,.02)
        for j in range(4):box('Equipment louver',(x-.34,y+.02,z+h+.09+j*.044),(.39,.025,.012),metal)
    else:
        box('Roof ridge',(x,y,z+h+.11),(w*.75,.09,.10),brick)
    if p==(9,9):
        b.data.materials.clear();b.data.materials.append(white)
        for sx,sy in [(1,.24),(.24,1)]:box('Hospital cross',(x,y,z+h+.116),(sx,sy,.04),hospital)
def populate(scenario):
    box('Terrain plinth',(0,0,-.65),(N*CELL+.9,N*CELL+.9,.75),dark,.16)
    coords={}
    for p in C:
        x,y=position(p);z=scenario['elevation'][p]*.36 +.02;coords[p]=(x,y,z)
        box('Terrain cell '+str(p),(x,y,z-.18),(CELL-gap,CELL-gap,.36),road if p in ROAD else gray,.015)
        if p in ROAD:
            if p[1] in (2,7,10):
                for k in (-.86,0,.86):box('Lane center',(x+k,y,z+.012),(.5,.045,.016),white)
            if p[0] in (3,8):
                for k in (-.86,0,.86):box('Lane center',(x,y+k,z+.012),(.045,.5,.016),white)
            for sign in (-1,1):
                if p[1] in (2,7,10) and p[0] not in (3,8):
                    box('Kerbed sidewalk',(x,y+sign*1.32,z+.035),(2.98,.29,.07),paving,.01)
                if p[0] in (3,8) and p[1] not in (2,7,10):
                    box('Kerbed sidewalk',(x+sign*1.32,y,z+.035),(.29,2.98,.07),paving,.01)
            box('Drain frame',(x+1.10,y+1.07,z+.035),(.33,.25,.04),metal,.008)
            for i in range(5):box('Grating slot',(x+1.00+i*.05,y+1.07,z+.06),(.025,.20,.012),gray)
            if (p[0]+p[1])%4==0:
                cyl('Street lamp',(x+1.18,y-1.18,z+.55),.033,1.1,steel if 'steel' in globals() else metal)
                box('Lamp head',(x+1.05,y-1.18,z+1.12),(.30,.10,.08),wall2,.02)
            if p in BLOCKED:box('Closed drain (synthetic)',(x+1.1,y+1.1,z+.035),(.27,.28,.06),red)
        elif (p[0]+p[1])%5==0:
            box('Park verge',(x,y,z+.08),(2.65,2.6,.14),green,.04)
            for i in range(2):
                tx=x+(-.7+1.4*i);ty=y+rng.uniform(-.5,.5)
                cyl('Tree trunk',(tx,ty,z+.37),.08,.55,trunk)
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.42,location=(tx,ty,z+.73));bpy.context.object.data.materials.append(tree)
        else:building(p,x,y,z+.01)
        depth=scenario['depth'][p]
        k=0 if depth<.05 else 1 if depth<.15 else 2 if depth<.35 else 3
        o=box('Animated depth | '+str(p),(x,y,z),(CELL-.08,CELL-.08,1),water[k])
        o['final_depth_m']=depth;o['visual_vertical_scale']=.55
        for snap in animated['snapshots']:
            fr=1+int(snap['time_s']/300)*24;h=snap['depth'][p]*.55
            o.scale.z=max(.00001,h);o.location.z=z+h/2+.022
            o.keyframe_insert(data_path='scale',index=2,frame=fr);o.keyframe_insert(data_path='location',index=2,frame=fr)
            o.hide_render=h<.002;o.keyframe_insert(data_path='hide_render',frame=fr)
        if p in ROAD:
            for dx in (-1.06,1.06):
                marker=box('Dynamic closure marker '+str(p),(x+dx,y,z+.22+depth*.55),(.14,.52,.36),red,.025)
                for snap in animated['snapshots']:
                    fr=1+int(snap['time_s']/300)*24;h=snap['depth'][p]
                    marker.location.z=z+.22+h*.55;marker.keyframe_insert(data_path='location',index=2,frame=fr)
                    marker.hide_render=h<THRESHOLD;marker.keyframe_insert(data_path='hide_render',frame=fr)
    # Draw each road-segment separately so path turns have correct orientation.
    for p in ROAD:
        for q in [(p[0]+1,p[1]),(p[0],p[1]+1)]:
            if q not in ROAD:continue
            a,b=coords[p],coords[q]
            route=box('Path link '+str(p)+' to '+str(q),((a[0]+b[0])/2,(a[1]+b[1])/2,max(a[2],b[2])+.09),(2.65,.11,.045) if p[1]==q[1] else (.11,2.65,.045),yellow)
            for snap in animated['snapshots']:
                fr=1+int(snap['time_s']/300)*24
                route.hide_render=not any({u,v}=={p,q} for u,v in zip(snap['path'],snap['path'][1:]))
                route.keyframe_insert(data_path='hide_render',frame=fr)
    # Dedicated infrastructure exhibit, intentionally distinct from the computed district.
    for x in range(-15,16,3):
        box('Conceptual stormwater channel bed',(x,18.8,-.05),(3,1.3,.21),channel,.04)
        box('North retaining edge',(x,19.5,.25),(3,.24,.63),paving,.025)
        box('South retaining edge',(x,18.1,.25),(3,.24,.63),paving,.025)
        box('Channel water exhibit',(x,18.8,.08),(2.94,1.04,.035),water[1])
    box('Retention basin apron',(0,21.6,-.13),(8.6,4.1,.32),channel,.06)
    box('Retention basin illustrative water',(0,21.6,.06),(8,3.5,.09),water[1],.11)
    for y in (19.75,23.45):box('Basin concrete retaining wall',(0,y,.15),(8.55,.20,.45),paving,.02)
    for x in (-4.15,4.15):box('Basin concrete retaining wall',(x,21.6,.15),(.20,3.6,.45),paving,.02)
    label('CONCEPTUAL CHANNEL / RETENTION BASIN - NOT MODELLED',(0,24.2,.02),.30,white)
    for p,name in [(SOURCE,'GATE'),(TARGET,'HOSPITAL ACCESS')]:
        x,y,z=coords[p];cyl(name+' pole',(x,y,z+.8),.065,1.6,yellow);label(name,(x,y,z+1.63),.22,yellow)
    # Ground-level panel extending viewer side, textual labels and measured model values.
    box('Data legend apron',(0,-21,-.30),(36,5,.36),dark,.08)
    label('HYDROGUARD',(0,-19.65,-.08),1.12,white)
    label('SYNTHETIC 300 m DISTRICT  /  100 mm/h  /  BLOCKED DRAINS',(0,-21.1,-.08),.43,white)
    label(f"MAX {scenario['max_depth_m']:.3f} m   |   CLOSED CELLS {scenario['closed_road_cells']}   |   ACCESS {'OPEN' if scenario['route_open'] else 'INTERRUPTED'}",(0,-22.1,-.08),.43,orange)
    for i,(m,t) in enumerate(zip(water,['< 0.05 m','0.05-0.15 m','0.15-0.35 m','>= 0.35 m'])):
        x=-12+i*8;box('Depth legend',(x,-23,-.06),(1.1,.5,.09),m);label(t,(x+2.0,-23.12,-.06),.31,white)
    label('Depth and terrain heights exaggerated for visual clarity. Illustrative model only.',(0,-24,-.08),.29,white)
selected=scenarios[3] # 100 mm/h blocked, comparison with unblocked in CSV
populate(selected)
S.render.fps=24;S.frame_start=1;S.frame_end=289
for snap in animated["snapshots"]:S.timeline_markers.new(f"{snap['time_s']/60:.0f} simulated min",frame=1+int(snap["time_s"]/300)*24)
S.frame_set(289)
# Scene properties link displayed values to model.
for k in ('rain_mm_h','blocked','rain_m3','infiltration_m3','drain_m3','storage_m3','mass_residual_m3','max_depth_m','closed_road_cells','route_open'):S[k]=selected[k]
S['route_threshold_m']=THRESHOLD;S['validation_scope']='Synthetic numerical tests only; not actual flood prediction.'
S['test_pass_count']=evidence['passed']
# native camera/lighting
world=bpy.data.worlds.new('Cool studio') if not S.world else S.world;S.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.29,.34,.40,1);world.node_tree.nodes['Background'].inputs[1].default_value=.3
def area(name,loc,power,size):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,-2,0))-o.location).to_track_quat('-Z','Y').to_euler()
area('Softbox',(-16,-18,30),8000,18);area('Fill',(20,2,22),4200,13)
bpy.ops.object.camera_add(location=(42,-51,48));cam=bpy.context.object;cam.name='District overview';cam.rotation_euler=(Vector((0,-2,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=70;S.camera=cam
S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.filepath=str(P/'HYDROGUARD_render.png');S.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'HYDROGUARD.blend'))

print('NATIVE MODEL',len(S.objects),'OBJECTS; MODEL ASSERTIONS',evidence['passed'])
