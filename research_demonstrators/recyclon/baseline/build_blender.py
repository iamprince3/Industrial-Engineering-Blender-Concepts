import bpy, pathlib, sys, math, random
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from sorting_model import generate,CLASSES,TARGETS,TICK_S,WINDOW
items,lots,qa=generate(P);fifo=lots[0][1];adaptive=lots[1][1]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
S=bpy.context.scene;S.name='RECYCLON • synthetic MRF study'
rng=random.Random(31)
def mat(name,c,rough=.55,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
black=mat('Dark graphite',(.035,.05,.065),.45,.1);steel=mat('Brushed steel',(.37,.43,.47),.3,.66);alu=mat('Aluminium',(.65,.72,.76),.25,.7);belt=mat('Rubber belt',(.077,.092,.105),.8)
white=mat('White paint',(.84,.86,.83),.53);floor=mat('Factory epoxy',(.116,.157,.177),.75)
orange=mat('Safety orange',(.91,.32,.055),.45);yellow=mat('Safety yellow',(.98,.65,.05));blue=mat('Robot blue',(.06,.31,.56),.37,.35);glass=mat('Scanner glass',(.025,.17,.21),.22,.2);green=mat('Status green',(.10,.78,.32),.4)
colors={k:mat(k+' metadata color',c,.4,.12) for k,c in zip(CLASSES,[(.04,.51,.84),(.18,.68,.30),(.65,.68,.74),(.38,.41,.43),(.67,.38,.13),(.54,.14,.15)])}
def meshobj(name,loc,verts,faces,m):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);S.collection.objects.link(o);o.location=loc;mesh.materials.append(m);return o
def box(name,loc,size,m,bevel=0):
    a,b,c=[v/2 for v in size]
    verts=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
    faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=meshobj(name,loc,verts,faces,m)
    if bevel:
        mod=o.modifiers.new('Machined bevel','BEVEL');mod.width=bevel;mod.segments=2;o.modifiers.new('Normals','WEIGHTED_NORMAL')
    return o
def cylinder(name,loc,r,h,m,rot=(0,0,0),vertices=24):
    n=vertices;verts=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for z in(-h/2,h/2) for i in range(n)]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=meshobj(name,loc,verts,faces,m);o.rotation_euler=rot
    for face in o.data.polygons[2:]:face.use_smooth=True
    return o
def rod(name,a,b,r,m):
    a,b=Vector(a),Vector(b);d=b-a;o=cylinder(name,(a+b)/2,r,d.length,m);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def txt(text,loc,size,m,rot=(0,0,0)):
    c=bpy.data.curves.new(text,'FONT');c.body=text;c.size=size;c.align_x='CENTER';c.extrude=.006;o=bpy.data.objects.new('Label | '+text,c);S.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.data.materials.append(m);return o
def sphere(name,loc,r,m):
    n=16;k=8
    verts=[(r*math.sin(math.pi*j/k)*math.cos(2*math.pi*i/n),r*math.sin(math.pi*j/k)*math.sin(2*math.pi*i/n),r*math.cos(math.pi*j/k)) for j in range(1,k) for i in range(n)]
    verts.extend([(0,0,r),(0,0,-r)]);top=len(verts)-2;bottom=len(verts)-1
    faces=[(top,i,(i+1)%n) for i in range(n)]+[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(k-2) for i in range(n)]+[(bottom,(k-2)*n+(i+1)%n,(k-2)*n+i) for i in range(n)]
    o=meshobj(name,loc,verts,faces,m)
    for face in o.data.polygons:face.use_smooth=True
    return o
robots={}
def robot(x,ident):
    y=2.25;z=.0
    box('Robot pedestal '+str(ident),(x,y,.38),(.98,1.02,.76),black,.065)
    cylinder('Rotary axis',(x,y,.87),.43,.26,steel)
    cylinder('Robot waist',(x,y,1.16),.31,.4,blue)
    pts=[(x,y,1.42),(x+.15,y,2.18),(x+.58,y-.68,2.88),(x+.4,y-1.8,2.54),(x+.25,.18,1.55)]
    segments=[];joints=[];grip=[]
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        arm=rod('Articulated arm '+str(ident)+' segment '+str(i+1),a,b,.18 if i<2 else .12,blue)
        edge=rod('Dark edge detail',(a[0]+.17,a[1],a[2]),(b[0]+.17,b[1],b[2]),.035,black)
        segments.append((arm,edge,(Vector(b)-Vector(a)).length))
    for i,p in enumerate(pts[:-1]):
        housing=sphere('Joint housing',p,.28 if i<2 else .21,steel)
        cap=cylinder('Joint cap',p,.20 if i<2 else .14,.50 if i<2 else .38,black,(0,math.pi/2,0));joints.append((housing,cap))
    tip=pts[-1];grip.append(cylinder('Gripper wrist',tip,.13,.22,steel))
    for d in (-1,1):
        grip.append(box('Grip jaw',(tip[0]+d*.17,tip[1],tip[2]-.22),(.10,.20,.31),orange,.02))
        grip.append(box('Jaw pad',(tip[0]+d*.13,tip[1],tip[2]-.34),(.09,.25,.07),black))
    robots[ident]=(pts,segments,joints,[(o,o.location-Vector(tip)) for o in grip])
    label=f'R{ident:02d}'
    txt(label,(x,y-.5,.79),.20,white,(math.pi/2,0,0))
def part(item,loc,anim=False):
    cat=item.actual;m=colors[cat]
    o=bpy.data.objects.new(cat+' item '+str(item.id),None);S.collection.objects.link(o)
    o.empty_display_type='PLAIN_AXES';o.empty_display_size=.07;o.location=loc
    pieces=[]
    if cat=='PET':
        pieces.append(cylinder('Bottle body',(0,0,0),.105,.26,m,vertices=20))
        pieces.append(cylinder('Bottle shoulder',(0,0,.145),.079,.05,m))
        pieces.append(cylinder('Bottle neck',(0,0,.19),.042,.05,m))
        pieces.append(cylinder('Screw cap',(0,0,.225),.052,.025,black))
        for z in (-.10,-.06,.06,.10):pieces.append(cylinder('PET rib',(0,0,z),.108,.018,m))
        pieces.append(cylinder('Paper label band',(0,0,0),.108,.08,white))
    elif cat=='HDPE':
        pieces.append(box('Detergent bottle',(0,0,0),(.19,.12,.27),m,.04))
        pieces.append(cylinder('Asymmetric neck',(-.035,0,.15),.047,.045,m))
        pieces.append(cylinder('Detergent cap',(-.035,0,.181),.053,.027,white))
        pieces.append(box('Printed label',(0,-.062,0),(.145,.006,.15),white,.005))
    elif cat in ('ALUMINIUM','STEEL'):
        pieces.append(cylinder('Metal can',(0,0,0),.094,.23,m))
        for z in(-.115,.115):pieces.append(cylinder('End ring',(0,0,z),.098,.018,alu))
        pieces.append(cylinder('Inset lid',(0,0,.126),.081,.006,steel))
        pieces.append(box('Pull tab',(.02,0,.135),(.055,.032,.006),alu,.004))
    elif cat=='PAPER':
        for j in range(3):
            pp=box('Folded sheet',(0,0,.009*j),(.29,.20,.009),m,.002);pp.rotation_euler.z=.08*j;pieces.append(pp)
        pieces.append(box('Fold crease',(0,0,.03),(.006,.20,.005),white))
    else:
        for j in range(4):
            pp=sphere('Mixed residual fragment',(rng.uniform(-.07,.07),rng.uniform(-.07,.07),rng.uniform(-.05,.05)),.085,black if j%2 else m)
            pp.scale=(1.2,.65,1);pieces.append(pp)
    for pp in pieces:pp.parent=o
    o.rotation_euler=(math.pi/2 if cat in ('PET','HDPE','ALUMINIUM','STEEL') else 0,0,rng.uniform(-math.pi,math.pi))
    sc=rng.uniform(.8,1.1);o.scale=(sc,)*3
    o['object_id']=item.id;o['actual_metadata']=cat;o['observed_metadata']=item.observed;o['mass_kg']=item.mass
    return o
def f(t):return 1+6*t
def beltpoint(it,t):
    return Vector((-10.35+20.7*max(0,min(54,t-it.arrival))/54,((it.id%3)-1)*.26,1.18))
def loc(o,t,p):
    o.location=p;o.keyframe_insert(data_path='location',frame=f(t))
def hide(o,t,val):
    for ch in o.children:
        ch.hide_render=val;ch.keyframe_insert(data_path='hide_render',frame=f(t))
def pose(station,t,tip):
    pts,segments,joints,grip=robots[station];root=Vector(pts[0]);shoulder=Vector(pts[1]);tip=Vector(tip)
    v=[root,shoulder,Vector((shoulder.x+(tip.x-shoulder.x)*.35,(shoulder.y+tip.y)/2,2.7)),Vector(((root.x+tip.x)/2,tip.y+.55,2.18)),tip]
    for (arm,edge,length),a,b in zip(segments,v,v[1:]):
        d=b-a
        for o,off in ((arm,Vector((0,0,0))),(edge,Vector((.17,0,0)))):
            o.location=(a+b)/2+off;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.scale.z=d.length/length
            for path in ('location','rotation_euler','scale'):o.keyframe_insert(data_path=path,frame=f(t))
    for (housing,cap),v0 in zip(joints,v):
        for o in (housing,cap):loc(o,t,v0)
    for o,offset in grip:loc(o,t,tip+offset)
# Facility and cell enclosure
box('Factory plinth',(0,0,-.30),(28,14,.55),black,.12);box('Epoxy floor',(0,0,.0),(27.6,13.6,.09),floor,.04)
# belt along x; side support and repeating real rollers
box('Continuous belt',(0,0,1.00),(22.5,1.52,.16),belt,.03)
for y in (-.91,.91):
    box('Conveyor frame',(0,y,.85),(23.0,.16,.30),steel,.02)
    for x in range(-11,12,2):
        box('Leg',(x,y,.42),(.14,.17,.81),steel);box('Footplate',(x,y,.075),(.34,.37,.06),alu)
for j in range(56):
    x=-11.2+.4*j;cylinder('Belt return roller',(x,0,.91),.075,1.69,steel,(math.pi/2,0,0),12)
# hopper with inclined feed panels
box('Feed hopper base',(-11.7,0,1.14),(1.7,2.1,.3),steel,.06)
for y in (-.92,.92):
    o=box('Feed hopper inclined panel',(-11.7,y,1.65),(1.8,.10,1.0),alu,.03);o.rotation_euler.x=math.radians(19 if y>0 else -19)
box('Feed control panel',(-12.45,1.5,1.15),(.65,.35,1.7),black,.04)
box('Panel display',(-12.45,1.30,1.53),(.4,.035,.25),glass)
# optical gate, no real camera data
for y in (-1.25,1.25):box('Metadata scan gantry',(-9.9,y,1.45),(.16,.16,2.60),steel)
box('Metadata scan header',(-9.9,0,2.75),(.42,2.60,.17),blue,.05)
for y in (-.5,.5):box('Illustrative optical sensor',(-9.9,y,2.58),(.26,.24,.18),glass,.025)
# three cells with articulated robot arms
for i,x in enumerate((-6.9,0,6.9),1):
    robot(x,i)
    box('Receiving transfer chute',(x,1.36,1.00),(5.2,.55,.16),steel,.03)
    for yy in (1.07,1.65):box('Chute guide rail',(x,yy,1.13),(5.2,.06,.20),alu,.02)
    for y in (-1.7,3.6):
        box('Safety zone floor strip',(x,y,.067),(5.7,.11,.02),yellow)
    for yy in (-1.7,3.6):
        for xx in (x-2.8,x+2.8):
            cylinder('Safety bollard',(xx,yy,.48),.07,.81,yellow,vertices=12)
# illustrated bins in front of conveyor
for i,k in enumerate(CLASSES):
    x=-10+4*i;y=-3.95
    box('Bin floor '+k,(x,y,.13),(2.1,2.0,.24),colors[k],.03)
    for dx in (-1.0,1.0):box('Collection bin wall',(x+dx,y,.76),(.13,2.04,1.24),colors[k],.03)
    for dy in (-.94,.94):box('Collection bin wall',(x,y+dy,.76),(2.12,.13,1.24),colors[k],.03)
    for dx in (-.85,.85):box('Bin reinforcement',(x+dx,y-1.02,.73),(.10,.16,1.20),steel)
    txt(k,(x,y-1.04,1.14),.23,white,(math.pi/2,0,0))
    # content pieces sourced from class metadata, illustration not actual model output positions
    for j in range(6):
        it=next(v for v in items[(i*60+j*12):] if v.actual==k)
        part(it,(x+rng.uniform(-.63,.63),y+rng.uniform(-.60,.60),.35+rng.uniform(0,.12)))
# Real timestamp replay for the first contiguous 65 arrival ticks.
S.render.fps=24;S.frame_start=1;S.frame_end=721
replay=[it for it in items if it.arrival<=65]
lookup={r['id']:r for r in adaptive['records']}
events={it.id:sorted((e for e in adaptive['events'] if e['id']==it.id),key=lambda e:e['start']) for it in replay}
for it in replay:
    obj=part(it,beltpoint(it,it.arrival),True);obj.name='Replay ID '+str(it.id)
    obj['arrival_tick']=it.arrival;obj['terminal_tick']=lookup[it.id]['terminal_tick'];obj['route']=lookup[it.id]['route']
    hide(obj,0,True);hide(obj,it.arrival,False);loc(obj,it.arrival,beltpoint(it,it.arrival))
    terminal=lookup[it.id];accepted=False
    for e in events[it.id]:
        start,end,station=e['start'],e['end'],e['station']
        pickup=beltpoint(it,start);loc(obj,start,pickup)
        if e['success']:
            lift=pickup.copy();lift.z=1.8
            dest=Vector(((-6.9,0,6.9)[station-1],1.36,1.22))
            transfer=dest.copy();transfer.z=1.8
            loc(obj,start+(end-start)*.3,lift);loc(obj,start+(end-start)*.7,transfer);loc(obj,end,dest)
            hide(obj,end+.15,True);accepted=True;break
        loc(obj,end,beltpoint(it,end))
    if not accepted:
        loc(obj,terminal['terminal_tick'],beltpoint(it,terminal['terminal_tick']))
        hide(obj,terminal['terminal_tick']+.15,True)
for st in (1,2,3):
    rest=robots[st][0][-1];pose(st,0,rest)
    # Include all events within replay time, so adjacent keys respect token occupancy.
    ee=[e for e in adaptive['events'] if e['station']==st and e['start']<=120]
    for idx,e in enumerate(ee):
        it=items[e['id']];start,end=e['start'],e['end'];pick=beltpoint(it,start);tip=pick+Vector((0,0,.34))
        pose(st,start,tip)
        if e['success']:
            lift=tip.copy();lift.z=2.14;dest=Vector(((-6.9,0,6.9)[st-1],1.36,1.56));transfer=dest.copy();transfer.z=2.14
            pose(st,start+(end-start)*.3,lift);pose(st,start+(end-start)*.7,transfer);pose(st,end,dest)
        else:pose(st,end,beltpoint(it,end)+Vector((0,0,.34)))
        next_start=ee[idx+1]['start'] if idx+1<len(ee) else 121
        if next_start>end+1:pose(st,min(end+1,next_start-.1),rest)
S['replay_item_count']=len(replay);S['replay_scope']='Illustrative timed poses; joints may stretch; no motion/IK verification; receiving chutes conceptual.'
for o in S.objects:
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path=='hide_render' else 'LINEAR'
# Industrial backline detail: cable trays, MCC enclosures, guards, indicator stacks.
for i,x in enumerate((-6.9,0,6.9)):
    box('MCC enclosure',(x,4.45,.93),(1.2,.52,1.75),white,.035)
    box('MCC door seam',(x,4.16,.95),(1.05,.045,1.55),steel,.015)
    box('Operator HMI panel',(x,4.12,1.32),(.52,.025,.32),glass,.02)
    for j,m in enumerate((green,orange,black)):
        cylinder('Status indicator',(x-.35+j*.24,4.1,1.02),.05,.027,m,(math.pi/2,0,0),12)
    for j in range(6):box('Cabinet ventilation',(x,4.11,.37+j*.068),(.74,.022,.025),black)
    box('Cable tray crossing',(x,3.75,2.95),(5.9,.28,.10),steel,.02)
    for xx in (x-2.7,x+2.7):
        box('Enclosure column',(xx,3.8,1.5),(.09,.09,3),alu)
        for j in range(5):box('Protective rail',(xx,2.45,0.45+j*.48),(.055,2.65,.055),orange)
# floor bollard and perimeter markings
for x in (-13.2,-9,-5,0,5,9,13.2):
    cylinder('Perimeter bollard',(x,5.95,.45),.08,.75,yellow,vertices=12)
box('Safety walkway',(0,5.55,.073),(26.5,.14,.025),yellow)
for y in (-6.4,6.4):box('Edge marking',(0,y,.072),(26.7,.08,.016),white)
# large clean front apron information panel
box('Research dashboard apron',(0,-8.75,-.1),(28,3.4,.34),black,.09)
txt('RECYCLON',(0,-7.88,.102),.90,white)
txt('SYNTHETIC MATERIAL RECOVERY  /  2,000 IDENTIFIED ITEMS  /  3 RESOURCE TOKENS',(0,-8.95,.102),.32,white)
fm=fifo['metrics'];am=adaptive['metrics']
txt(f'FIFO {fm["purity_pct"]:.2f}% PURITY / {fm["throughput_items_h"]:.0f} ITEMS/H    |    ADAPTIVE {am["purity_pct"]:.2f}% / {am["throughput_items_h"]:.0f} ITEMS/H',(0,-9.7,.102),.30,yellow)
txt('Metadata-only test. Graphic layouts and motion are conceptual. No CV or robot safety certification.',(0,-10.15,.102),.27,white)
# native props preserve exact compared results.
S['metadata_items']=len(items);S['test_pass_count']=qa['passed'];S['stress_run_count']=qa['stress_runs'];S['scope']='Synthetic discrete-event logic; no physical perception, kinematics or safety validation.'
for name,res in lots:
    for k,v in res['metrics'].items():S[name+'_'+k]=v
# lighting and camera
world=S.world or bpy.data.worlds.new('Industrial studio');S.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.29,.35,.43,1);world.node_tree.nodes['Background'].inputs[1].default_value=.35
def area(name,loc,power,size):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,-1,0))-o.location).to_track_quat('-Z','Y').to_euler()
area('Key',(-13,-16,22),3800,15);area('Fill',(15,0,16),2500,11);area('Rim',(0,12,13),2000,9)
bpy.ops.object.camera_add(location=(24,-35,29));cam=bpy.context.object;cam.rotation_euler=(Vector((0,-2.8,.45))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=36;S.camera=cam
S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.filepath=str(P/'RECYCLON_render.png');S.view_settings.view_transform='AgX';S.frame_set(225)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'RECYCLON.blend'))
print('NATIVE MODEL',len(S.objects),'OBJECTS; MODEL ASSERTIONS',qa['passed'])
