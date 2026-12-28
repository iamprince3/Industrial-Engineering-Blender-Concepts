import bpy, math, csv, json, os
from mathutils import Vector
from math import pi, sin, cos, sqrt
ROOT=os.path.dirname(os.path.abspath(__file__))
RHO=1025.0; G=9.81; R=3.5; DRAFT=6.0
AREA=3*pi*R**2
V=AREA*DRAFT
M=RHO*V
MH=M*1.3
KH=RHO*G*AREA
CH=0.16*2*sqrt(MH*KH)
J=MH*12**2
KP=RHO*G*AREA*8**2
CP=0.18*2*sqrt(J*KP)
DT=.025; T=40.; FPS=24
# State: z [m], dz [m/s], pitch [rad], angular velocity [rad/s],
# signed input work [J], dissipated energy [J], absolute input work [J].
def rhs(t,y,amp):
    z,u,p,w,_,_,_=y
    F=amp*KH*.30*sin(2*pi*t/7)
    N=amp*KP*.018*sin(2*pi*t/8+.4)
    power=F*u+N*w
    return (u,(F-CH*u-KH*z)/MH,w,(N-CP*w-KP*p)/J,power,CH*u*u+CP*w*w,abs(F*u)+abs(N*w))
def energy(y):
    z,u,p,w=y[:4]
    return .5*(MH*u*u+KH*z*z+J*w*w+KP*p*p)
def integrate(amp,dt):
    y=[0.]*7; out=[]
    for i in range(round(T/dt)+1):
        t=i*dt
        out.append((t,*y,energy(y), energy(y)-y[4]+y[5]))
        if i==round(T/dt):break
        k1=rhs(t,y,amp);k2=rhs(t+dt/2,[a+b*dt/2 for a,b in zip(y,k1)],amp)
        k3=rhs(t+dt/2,[a+b*dt/2 for a,b in zip(y,k2)],amp)
        k4=rhs(t+dt,[a+b*dt for a,b in zip(y,k3)],amp)
        y=[a+dt*(b+2*c+2*d+e)/6 for a,b,c,d,e in zip(y,k1,k2,k3,k4)]
    return out
checks={}
runs={}
for name,amp in [('calm',0.35),('reference',1),('rough',1.5)]:
    a=integrate(amp,DT);b=integrate(amp,DT/2);runs[name]=a
    with open(os.path.join(ROOT,name+'_timeseries.csv'),'w',newline='') as f:
        w=csv.writer(f);w.writerow(['t_s','heave_m','heave_v_m_s','pitch_rad','pitch_v_rad_s','input_J','damping_J','absolute_input_J','stored_J','residual_J']);w.writerows(a)
    checks[name]={'samples':len(a),'energy_residual_pct':100*abs(a[-1][-1])/max(a[-1][7],1),'max_heave_m':max(abs(v[1]) for v in a),'max_pitch_deg':max(abs(v[3])*180/pi for v in a),'step_halved_heave_max_diff_m':max(abs(v[1]-b[2*i][1]) for i,v in enumerate(a)),'step_halved_pitch_max_diff_rad':max(abs(v[3]-b[2*i][3]) for i,v in enumerate(a))}
checks['constructed_buoyancy_residual_N']=RHO*G*V-M*G
with open(os.path.join(ROOT,'rebuild_numeric_summary.json'),'w') as f:json.dump(checks,f,indent=2)
# Native geometry
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def material(name,c,metal=0,rough=.4):
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
    n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*c,1);n.inputs['Metallic'].default_value=metal;n.inputs['Roughness'].default_value=rough
    return m
white=material('Porcelain marine coating',(.82,.85,.86),.15)
navy=material('Marine blue steel',(.02,.095,.15),.72)
yellow=material('Safety amber',(.95,.38,.025),.25)
solar=material('PV laminate',(.018,.06,.16),.4,.24)
sea=material('Ocean spectral proxy',(.025,.13,.19),.25,.23)
dark=material('Deck composite',(.11,.16,.18),.4)
def mat(o,m):o.data.materials.append(m);return o
def parent(o,p):
    bpy.context.view_layer.update();mw=o.matrix_world.copy();o.parent=p;o.matrix_world=mw;bpy.context.view_layer.update();return o
def cube(name,loc,dim,m,p=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);mat(o,m)
    bev=o.modifiers.new('Edge finish','BEVEL');bev.width=min(.1,min(dim)*.15);bev.segments=2
    if p:parent(o,p)
    return o
def cyl(name,loc,r,d,m,p=None,r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r,radius2=r if r2 is None else r2,depth=d,location=loc)
    o=bpy.context.object;o.name=name;mat(o,m)
    for q in o.data.polygons:q.use_smooth=True
    if p:parent(o,p)
    return o
def beam(name,a,b,w,m,p=None):
    a,b=Vector(a),Vector(b);o=cube(name,(a+b)/2,(w,w,(b-a).length),m);o.rotation_mode='QUATERNION';o.rotation_quaternion=(b-a).to_track_quat('Z','Y')
    if p:parent(o,p)
    return o
def empty(name,loc):
    o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);o.location=loc;return o
plat=empty('Synthetic heave / pitch root',(0,0,0))
pos=[(-13,-9),(13,-9),(0,13)]
for i,(x,y) in enumerate(pos):
    cyl('Flotation column '+str(i+1),(x,y,-1),3.5,10,navy,plat)
    cyl('Waterline band '+str(i+1),(x,y,.2),3.55,.45,yellow,plat)
    cyl('Transition cap '+str(i+1),(x,y,4.5),3.2,1.0,white,plat)
for i,a in enumerate(pos):
    b=pos[(i+1)%3];beam('Submerged pontoon',(*a,-3),(*b,-3),2.5,navy,plat)
    beam('Deck structural brace',(*a,3.9),(*b,3.9),1.2,white,plat)
cube('Working deck',(0,-2,4.7),(31,21,.8),dark,plat)
for x in range(8):
    for y in range(8):
        xx=-13.2+x*1.65; yy=-10+y*2.1
        o=cube('PV laminate %02d'%(x*8+y+1),(xx,yy,5.4),(1.55,1.92,.065),solar,plat);o.rotation_euler.x=.12
        for z in (-.59,0,.59):
            rail=cube('PV busbar',(xx+z,yy,5.44),(.035,1.87,.022),white,plat);rail.rotation_euler.x=.12
for x in [-15,15]:
    for i in range(11):
        y=-12+i*2;cyl('Rail stanchion',(x,y,5.7),.05,1.4,yellow,plat)
    for z in [5.7,6.3]:beam('Safety railing',(x,-12,z),(x,8,z),.075,yellow,plat)
for y in [-12,8]:
    for i in range(16):cyl('Rail stanchion',(-15+i*2,y,5.7),.05,1.4,yellow,plat)
    for z in [5.7,6.3]:beam('Safety railing',(-15,y,z),(15,y,z),.075,yellow,plat)
for i in range(4):
    cube('Converter cabinet',(10,-9+i*2.2,5.9),(2.0,1.4,1.5),white,plat)
    cube('Control interface',(10,-9+i*2.2,6.1),(2.02,.65,.4),navy,plat)
cyl('Wind tower',(0,13,23),2.5,36,white,plat,r2=1.1)
cube('Nacelle',(0,12.2,41),(3.4,5.2,2.8),white,plat)
rot=empty('Blade rotor 10 RPM',(0,9.5,41));parent(rot,plat);bpy.context.view_layer.update()
hub=cyl('Hub',(0,9.5,41),1.1,1.7,white);hub.rotation_euler.x=pi/2;parent(hub,rot)
for i in range(3):
    a=2*pi*i/3;start=Vector((0,9.5,41));d=Vector((sin(a),0,cos(a)))
    # tapered polygon blade in rotor plane
    side=Vector((cos(a),0,-sin(a)))
    v=[start+d*1.0+side*.30,start+d*5+side*1.1,start+d*15+side*.52,start+d*17+side*.16,start+d*17-side*.14,start+d*6-side*.45]
    mesh=bpy.data.meshes.new('Blade');mesh.from_pydata(v,[],[list(range(6))]);mesh.update()
    o=bpy.data.objects.new('Blade '+str(i+1),mesh);bpy.context.collection.objects.link(o);mat(o,white);so=o.modifiers.new('Thickness','SOLIDIFY');so.thickness=.12;parent(o,rot)
# synthetic analytic ocean mesh with shape-key replay (no hydrodynamic solver)
n=111;span=460.;verts=[];faces=[]
for j in range(n):
    for i in range(n):verts.append(((i/(n-1)-.5)*span,(j/(n-1)-.5)*span,0))
for j in range(n-1):
    for i in range(n-1):
        k=j*n+i;faces.append((k,k+1,k+n+1,k+n))
me=bpy.data.meshes.new('Analytic wave mesh');me.from_pydata(verts,[],faces);me.update()
water=bpy.data.objects.new('Synthetic ocean surface',me);bpy.context.collection.objects.link(water);mat(water,sea)
for p in me.polygons:p.use_smooth=True
water.shape_key_add(name='Basis')
for t in range(41):
    sk=water.shape_key_add(name='Synthetic sea %02ds'%t)
    for i,(x,y,z) in enumerate(verts):sk.data[i].co.z=.47*sin(.12*x+.08*y-2*pi*t/7)+.18*sin(.19*x-.13*y-2*pi*t/4.4)
    if t>0:sk.value=0;sk.keyframe_insert('value',frame=(t-1)*FPS+1)
    sk.value=1;sk.keyframe_insert('value',frame=t*FPS+1)
    if t<40:sk.value=0;sk.keyframe_insert('value',frame=(t+1)*FPS+1)
# replay the mathematical reference trajectory at 0.25s intervals
for i in range(0,len(runs['reference']),10):
    t,z,u,p,w,*_=runs['reference'][i];f=round(t*FPS)+1
    plat.location.z=z;plat.rotation_euler.y=p;plat.keyframe_insert('location',frame=f);plat.keyframe_insert('rotation_euler',frame=f)
rot.rotation_euler.y=0;rot.keyframe_insert('rotation_euler',frame=1)
rot.rotation_euler.y=2*pi*10/60*T;rot.keyframe_insert('rotation_euler',frame=961)
for o in [rot,plat,water.data.shape_keys]:
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(115,-145,87));cam=bpy.context.object;cam.name='Overview';cam.data.lens=49;aim(cam,(0,0,24));bpy.context.scene.camera=cam
bpy.ops.object.light_add(type='SUN',location=(70,-40,80));sun=bpy.context.object;sun.data.energy=2.5;sun.rotation_euler=(.5,-.4,-.7)
s=bpy.context.scene;s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.3,.45,.65,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.6;s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.fps=FPS;s.frame_start=1;s.frame_end=961;s.frame_set(191);s.render.threads_mode='FIXED';s.render.threads=2
s.render.image_settings.file_format='PNG';s.render.filepath='//OCEANEX_REBUILD_HERO.png'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'OCEANEX_REBUILD.blend'))
# Optional render ONLY after native file saved and resource budget checked:
# bpy.ops.render.render(write_still=True)
