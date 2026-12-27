"""Original Blender industrial concept scene authoring. No external assets.
Run: blender -b --python industrial_scenes.py -- --out <dir> --scene all
Geometry is conceptual and not construction/simulation certified. Prince Kumar | Sandip University.
"""
import bpy, math, argparse, sys, os, json, random
from mathutils import Vector
from pathlib import Path
random.seed(27)
P=argparse.ArgumentParser(); P.add_argument('--out',default='/tmp/prince_industrial_blender/build'); P.add_argument('--scene',default='all'); P.add_argument('--render',action='store_true'); P.add_argument('--samples',type=int,default=64); P.add_argument('--width',type=int,default=1440); P.add_argument('--threads',type=int,default=3); A=P.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
O=Path(A.out); O.mkdir(parents=True,exist_ok=True)
M={}
def rgb(hex):
    v=hex.lstrip('#'); c=[int(v[i:i+2],16)/255 for i in (0,2,4)]; return tuple(a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4 for a in c)
def mat(name, color, metal=0, rough=.5, emit=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb(color),1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb(color),1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if emit:p.inputs['Emission Color'].default_value=(*rgb(color),1);p.inputs['Emission Strength'].default_value=emit
    return m
def palette():
    for k,c,me,r,e in [('navy','16324B',.15,.4,0),('steel','8096A2',.58,.32,0),('white','E4E9E8',.1,.32,0),('black','17232E',.22,.4,0),('graphite','414E5A',.4,.38,0),('yellow','FFBA33',.05,.35,0),('orange','EA6B28',.13,.4,0),('teal','008B91',.22,.34,0),('blue','238DD1',.25,.3,0),('red','D4433D',.12,.4,0),('green','3C9B6E',.13,.4,0),('floor','8B9D9F',.05,.72,0),('concrete','727F86',0,.85,0),('terrain','8C785E',0,.83,0),('grass','577D59',0,.9,0),('water','16829B',.3,.22,0),('glass','7BC5DA',.5,.15,0),('glow','77D7FF',.05,.3,2),('led','25D19A',0,.3,1.9),('warm','FFD99D',0,.25,2),('copper','BF783E',.65,.3,0),('silver','C4D0D1',.75,.24,0),('paper','F8F5ED',0,.6,0),('container1','A64A38',.1,.65,0),('container2','226689',.15,.5,0),('container3','C28B3F',.1,.6,0),('container4','669280',.1,.6,0)]: M[k]=mat(k,c,me,r,e)
def material(o,key):
    o.data.materials.append(M[key]);return o
def rename(o,n):o.name=n;return o
def mesh_obj(n,verts,faces,m):
    d=bpy.data.meshes.new(n+'_mesh');d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);return material(o,m)
def box(n,p,d,m='steel',b=.035):
    # Native mesh directly, no context switching; exact dimensions.
    x,y,z=[v/2 for v in d];v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)];f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=mesh_obj(n,v,f,m);o.location=p
    if b>0:
        bev=o.modifiers.new('Manufactured edge radius','BEVEL');bev.width=min(b,min(d)/5);bev.segments=2;bev.affect='EDGES';o.modifiers.new('Face weighted normals','WEIGHTED_NORMAL')
    return o
def cyl(n,p,r,h,m='steel',s=24):
    verts=[(r*math.cos(i*2*math.pi/s),r*math.sin(i*2*math.pi/s),z) for z in (-h/2,h/2) for i in range(s)];faces=[tuple(reversed(range(s))),tuple(range(s,2*s))]+[(i,(i+1)%s,(i+1)%s+s,i+s) for i in range(s)];o=mesh_obj(n,verts,faces,m);o.location=p
    for f in o.data.polygons[2:]:f.use_smooth=True
    return o
def pipe(n,a,b,r,m='blue'):
    a,b=Vector(a),Vector(b);v=b-a;o=cyl(n,(a+b)/2,r,v.length,m);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def rail(n,points,r=.04,m='yellow'):
    return [pipe(n+'_%02d'%i,a,b,r,m) for i,(a,b) in enumerate(zip(points,points[1:]))]
def profile(n,a,b,d=.1,m='steel'):
    a,b=Vector(a),Vector(b);v=b-a;o=box(n,(a+b)/2,(d,d,v.length),m,.012);o.rotation_euler=v.to_track_quat('Z','Y').to_euler();return o
def text(n,body,p,size=.4,m='navy',rot=(0,0,0),align='CENTER'):
    d=bpy.data.curves.new(n,'FONT');d.body=body;d.size=size;d.align_x=align;d.align_y='CENTER';d.extrude=.002;d.bevel_depth=.001;o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=rot;return material(o,m)
def sign(body,p,w,h=0.65,size=.34):
    box('Sign_'+body,p,(w,.07,h),'navy',.04);text('Label_'+body,body,(p[0],p[1]-.04,p[2]),size,'white',(math.pi/2,0,0))
def title_panel(title,sub,p,width):
    box('Identity plinth',p,(width,1.4,.14),'navy',.08);text('Main project identity',title,(p[0],p[1]+.14,p[2]+.075),min(.65,width/(len(title)*.68)),'white');text('Subheading',sub,(p[0],p[1]-.39,p[2]+.075),min(.28,width/(len(sub)*.55)),'glow')
def stripes(n,a,b,step=.6,width=.16):
    a,b=Vector(a),Vector(b);v=b-a;L=v.length;u=v.normalized()
    for i in range(max(1,int(L/step))):
      p=a+u*(i*step);o=box(n,floorpos(p),(width,.38,.012),'yellow',0);o.rotation_euler.z=math.atan2(u.y,u.x)-math.pi/2

def floorpos(p):return (p.x,p.y,p.z)
def cabinet(n,x,y,z=0,w=1.3,d=.8,h=2.1,m='white'):
    box(n+' shell',(x,y,z+h/2),(w,d,h),m,.055);box(n+' lower kick',(x,y,z+.1),(w+.05,d+.03,.2),'graphite',.02)
    box(n+' front door',(x,y-d/2-.026,z+h/2),(w-.10,.04,h-.2),'graphite',.02);box(n+' HMI face',(x,y-d/2-.052,z+h*.71),(w*.50,.025,h*.24),'black',.012);box(n+' display',(x,y-d/2-.068,z+h*.72),(w*.39,.012,h*.165),'glow',.008)
    for j in range(3):cyl(n+' status '+str(j),(x-w*.25+j*w*.25,y-d/2-.07,z+h*.49),.036,.028,['led','yellow','red'][j]).rotation_euler.x=math.pi/2
    for j in range(6):box(n+' lower cooling slot '+str(j),(x,y-d/2-.05,z+.27+j*.075),(w*.65,.015,.025),'steel',0)
def fence(n,a,b,h=1.2,pitch=.9):
    a,b=Vector(a),Vector(b);u=b-a;num=max(2,int(u.length/pitch)+1)
    for j in range(num):p=a+u*j/(num-1);box(n+'_post',(p.x,p.y,p.z+h/2),(.075,.075,h),'yellow',.012)
    for z in (.16,.60,h):pipe(n+'_rail',a+Vector((0,0,z)),b+Vector((0,0,z)),.03,'yellow')
def person(n,x,y,z=0,m='white'):
    # PPE-clad conceptual human at 1.73 m, not a deployment or anthropometric model.
    cyl(n+' torso',(x,y,z+1.15),.17,.50,m,12)
    for side in (-1,1):
      pipe(n+' trouser',(x+side*.095,y,z+.93),(x+side*.11,y,z+.18),.073,'navy');box(n+' boot',(x+side*.11,y-.06,z+.09),(.16,.28,.15),'black',.025)
      pipe(n+' arm',(x+side*.19,y,z+1.35),(x+side*.27,y,z+.95),.052,m)
    cyl(n+' head',(x,y,z+1.58),.105,.20,'terrain',16);cyl(n+' helmet',(x,y,z+1.70),.13,.11,'yellow',20)
def assembly(n):
    o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);return o
def parent_keep(o,p):
    # Update transforms before parenting.
    bpy.context.view_layer.update();w=o.matrix_world.copy();o.parent=p;o.matrix_world=w
def animate_position(o,frames,positions):
    for f,p in zip(frames,positions):o.location=p;o.keyframe_insert(data_path='location',frame=f)
    if o.animation_data:
      for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
def cam(n,p,target,lens=48):
    d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_end=20000;return o
def area(n,p,target,energy,size,color):
    d=bpy.data.lights.new(n,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=rgb(color);o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def stage(name,extent,cam1,cam2):
    s=bpy.context.scene;s.name=name;s.unit_settings.system='METRIC';s.render.engine='CYCLES';s.cycles.samples=A.samples;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.025;s.render.threads_mode='FIXED';s.render.threads=A.threads;s.render.resolution_x=A.width;s.render.resolution_y=int(A.width*.62);s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.fps=24;s.frame_start=1;s.frame_end=192
    s.world=bpy.data.worlds.new("Industrial daylight");s.world.color=(.55,.55,.55);s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.70,.80,1.0,1);s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.45
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.film_transparent=False
    # sun is scale-independent; area fixtures add cool/warm direction.
    d=bpy.data.lights.new('Late afternoon sun','SUN');d.energy=2.1;d.angle=.10;o=bpy.data.objects.new('Late afternoon sun',d);bpy.context.collection.objects.link(o);o.rotation_euler=(.50,-.40,-.70)
    area('Soft studio key',(-extent*.35,-extent*.45,extent*.7),(0,0,0),extent*extent*7,extent*.7,'DDEFFF');area('Warm bounce',(extent*.45,extent*.4,extent*.4),(0,0,0),extent*extent*3,extent*.55,'FFE3BA')
    ca=cam('01 Overview',*cam1);cb=cam('02 Technical detail',*cam2);s.camera=ca
    for f,n,c in [(1,'Overview',ca),(97,'Technical detail',cb)]:marker=s.timeline_markers.new(n,frame=f);marker.camera=c
    return [ca,cb]
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);M.clear();palette()
def wafer():
    # 30 x 18 m cleanroom section: process tools, raised grid, overhead wafer hoist,
    # pod load ports and independent evacuated cluster section cutaway.
    box('Raised cleanroom slab',(0,0,-.3),(32,20,.6),'white',.12)
    for x in range(-15,16,2):box('Floor seam',(x,0,.012),(.018,19,.02),'steel',0)
    for y in range(-9,10,2):box('Floor seam',(0,y,.013),(31,.018,.02),'steel',0)
    box('Back cleanroom wall',(0,9.7,3.6),(32,.35,7.2),'white',.06);box('East cleanroom wall',(15.85,2.5,3.6),(.32,14.5,7.2),'white',.06)
    for x in [-13,-7,-1,5,11]:
      box('Viewing window',(x,9.47,3.05),(4.9,.08,1.65),'glass',.025);box('Window mullion',(x,9.36,3.05),(.055,.16,1.75),'steel',.01)
    for x in range(-14,15,4):
      box('Roof cleanroom column',(x,8.9,3.55),(.20,.2,7.1),'steel');profile('Roof truss',(x,9,6.9),(x,0,6.9),.16,'steel')
    for x in range(-12,13,4):
      for y in (4.8,7.2):
       box('HEPA supply filter',(x,y,6.75),(3.1,1.8,.15),'white',.018)
       for j in range(7):box('Filter grille',(x,y-.63+j*.21,6.662),(2.7,.055,.02),'steel',0)
    # Distinct sequential process-tool bay.
    names=['01 DEPOSITION','02 COAT / DEVELOP','03 LITHOGRAPHY','04 PLASMA ETCH','05 METROLOGY']
    for i,(x,n) in enumerate(zip([-12,-6,0,6,12],names)):
      # Lithography enclosure deliberately generic (not proprietary replica).
      h=3.2 if i==2 else 2.7
      box(n+' isolated tool',(x,5.3,h/2),(4.7,5.2,h),'white',.17);box(n+' lower panel',(x,2.63,.4),(4.5,.12,.79),'graphite',.025)
      for j in (-1,1):
       box(n+' access panel',(x+j*1.14,2.61,1.5),(2.1,.10,1.5),'steel',.055);box(n+' black sealed viewport',(x+j*1.14,2.54,1.6),(1.05,.04,.68),'black',.04)
       box(n+' FOUP port',(x+j*.98,2.03,1.01),(1.17,.95,.17),'steel',.055);box(n+' sealed wafer pod',(x+j*.98,2.03,1.30),(.65,.6,.42),'teal',.09);box(n+' pod latch',(x+j*.98,1.72,1.26),(.24,.03,.08),'silver',.012)
      cabinet(n+' service controls',x+1.96,2.04,0,.55,.64,1.85,'white');sign(n,(x,2.67,h+.25),4.6,.45,.27)
      for j in range(8):box('Vent louvre',(x-1.75+j*.5,4.4,h+.04),(.22,1.9,.03),'steel',.005)
      # utility manifolds at rear only
      for off,c in [(-.4,'blue'),(0,'teal'),(.4,'red')]:
       pipe('Utility drop',(x+off,7.77,h*.8),(x+off,8.3,5.8),.07,c)
    for z,c in [(5.7,'blue'),(6.0,'teal'),(6.3,'red')]:pipe('Rear utility header',(-14,8.3,z),(14,8.3,z),.095,c)
    # Overhead hoist route, two straight tracks supported by portal structure.
    for y in (-.6,.6):pipe('OHT track',(-14,y,5.55),(14,y,5.55),.095,'steel')
    for x in (-14,-7,0,7,14):
      for y in (-1.2,1.2):profile('OHT stanchion',(x,y,0),(x,y,5.75),.15,'steel')
      profile('Portal beam',(x,-1.2,5.7),(x,1.2,5.7),.17,'steel')
    hoist=assembly('Overhead transport trolley');hoist.location=(-11,0,5.4)
    for n,p,d,m in [('Trolley',(-11,0,5.40),(1.10,1.5,.32),'navy'),('Hoist housing',(-11,0,4.98),(.65,.65,.65),'white'),('Transport Pod',(-11,0,4.42),(.65,.65,.45),'teal')]:parent_keep(box(n,p,d,m,.06),hoist)
    animate_position(hoist,[1,97,192],[(-11,0,5.4),(10,0,5.4),(-11,0,5.4)])
    # Front cutaway: generic vacuum cluster transfer chamber and process chambers, wafer cassette.
    box('Cluster base',(-8,-5,.45),(9,5.8,.9),'graphite',.12)
    # Open shell sectional view: central transfer chamber internals are visible, outer chambers remain closed.
    cyl('Central transfer chamber floor',(-8,-5,.87),1.03,.10,'silver',48)
    vv=[];nn=56
    # The annular wall is open toward the camera to reveal the generic wafer-transfer mechanism.
    for zz in (.92,1.20):
     for rr in (.91,1.03):vv.extend([(-8+rr*math.cos(math.pi*.15+q*math.pi*1.65/(nn-1)),-5+rr*math.sin(math.pi*.15+q*math.pi*1.65/(nn-1)),zz) for q in range(nn)])
    ff=[]
    for q in range(nn-1):
     i2=q+1;ff.extend([(q,i2,2*nn+i2,2*nn+q),(nn+q,3*nn+q,3*nn+i2,nn+i2),(2*nn+q,2*nn+i2,3*nn+i2,3*nn+q),(q,nn+q,nn+i2,i2)])
    ff.extend([(0,2*nn,3*nn,nn),(nn-1,2*nn-1,4*nn-1,3*nn-1)]);mesh_obj('Central transfer chamber cutaway wall',vv,ff,'silver')
    cyl('Transfer arm fixed pivot',(-8,-5,.98),.15,.20,'graphite',32)
    arm=assembly('Wafer transfer rotary demonstration');arm.location=(-8,-5,1.10)
    for ob in [box('Transfer primary link',(-7.78,-5,1.10),(.48,.14,.055),'teal',.012),cyl('Transfer simulated elbow joint',(-7.54,-5,1.10),.085,.07,'steel',24),box('Transfer forearm link',(-7.47,-4.87,1.12),(.15,.31,.045),'teal',.012),box('Wafer blade end effector',(-7.47,-4.68,1.13),(.21,.19,.025),'graphite',.008),cyl('Illustrative wafer on transfer blade',(-7.47,-4.66,1.158),.15,.008,'silver',48)]:parent_keep(ob,arm)
    for fr,a in [(1,0),(49,math.pi/4),(97,math.pi/2),(145,math.pi/4),(192,0)]:arm.rotation_euler.z=a;arm.keyframe_insert(data_path='rotation_euler',frame=fr)
    for fc in arm.animation_data.action.fcurves:
     for kp in fc.keyframe_points:kp.interpolation='LINEAR'

    for j in range(4):
      angle=math.pi/2*j;cx=-8+2.05*math.cos(angle);cy=-5+2.05*math.sin(angle)
      pipe('Vacuum gateway',(-8+.90*math.cos(angle),-5+.90*math.sin(angle),1.10),(cx-.62*math.cos(angle),cy-.62*math.sin(angle),1.10),.25,'steel');cyl('Process chamber', (cx,cy,1.13),.77,.55,'white',48);cyl('Circular process lid',(cx,cy,1.46),.78,.10,'steel',48)
      for t in range(12):
       theta=2*math.pi*t/12;cyl('Lid fastener',(cx+.67*math.cos(theta),cy+.67*math.sin(theta),1.53),.041,.045,'graphite',10)
    sign('VACUUM CLUSTER CUTAWAY',(-8,-7.93,1.82),8,.52,.29)
    for i in range(6):cyl('Concept 300 mm wafer',(-2.0,-5.5, .77+i*.07),.15,.008,'silver',48)
    box('Wafer cassette cradle',(-2,-5.5,.65),(.75,.75,.25),'teal',.03)
    # Flow inspection island and personnel separated from cleanroom ingress.
    box('Inspection bench',(7,-5,.55),(5,2.1,1.10),'white',.06)
    for x in (5.6,7.2,8.8):cabinet('Inspection console',x,-4.9,1.1,.65,.6,.65,'white')
    fence('Inspection edge',(-12,-2,0),(-4,-2,0),1.05,1.3);person('PPE operator',3.3,-4.6);person('PPE technician',10.9,-2.1)
    for y in (-2.7,1.6):box('Pedestrian route',(0,y,.027),(29,.09,.027),'yellow',0)
    title_panel('WAFER FAB | PROCESS EXHIBIT','CONCEPT MODEL / BLENDER NATIVE / PRINCE KUMAR',(0,-9.15,.11),23)
    return stage('Wafer Fabrication Cleanroom',35,((37,-47,34),(0,0,2.4),52),((10,-18,12),(-7,-4.5,1.35),50))
def turbine(n,x,y,z=0,scale=1):
    # Tapered tubular tower, horizontal nacelle, swept tapered blade mesh.
    def tapered(name,p,r1,r2,height,m,s=32):
      verts=[(r1*math.cos(i*2*math.pi/s),r1*math.sin(i*2*math.pi/s),0) for i in range(s)]+[(r2*math.cos(i*2*math.pi/s),r2*math.sin(i*2*math.pi/s),height) for i in range(s)];faces=[tuple(reversed(range(s))),tuple(range(s,2*s))]+[(i,(i+1)%s,(i+1)%s+s,i+s) for i in range(s)];o=mesh_obj(name,verts,faces,m);o.location=p;return o
    tapered(n+' monopile',(x,y,z-1.5),.95*scale,.90*scale,2.8*scale,'yellow');tapered(n+' steel tower',(x,y,z+1.2*scale),.72*scale,.39*scale,14*scale,'white');cyl(n+' transition platform',(x,y,z+1.4*scale),1.1*scale,.17,'yellow')
    h=z+15.3*scale;box(n+' nacelle',(x,y+.18*scale,h),(1.13*scale,2.3*scale,1.01*scale),'white',.18*scale)
    hub=assembly(n+' rotor axis');hub.location=(x,y-1.15*scale,h)
    o=cyl(n+' hub',(x,y-1.16*scale,h),.60*scale,.63*scale,'white',32);o.rotation_euler.x=math.pi/2;parent_keep(o,hub)
    for k in range(3):
        a=k*2*math.pi/3;v=[]
        for R,W,off in [(.50,.30,0),(2.0,.58,.05),(5.0,.45,.18),(8.7,.16,.34),(9.8,.035,.48)]:
          for signx,depth in [(-1,-.04),(1,-.04),(1,.04),(-1,.04)]:
           xx=(W*signx+off)*scale;zz=R*scale;v.append((x+xx*math.cos(a)+zz*math.sin(a),y-1.45*scale+depth*scale,h-xx*math.sin(a)+zz*math.cos(a)))
        f=[(0,3,2,1),(16,17,18,19)];f += [(j*4+i,j*4+(i+1)%4,(j+1)*4+(i+1)%4,(j+1)*4+i) for j in range(4) for i in range(4)]
        parent_keep(mesh_obj(n+' swept rotor blade '+str(k+1),v,f,'white'),hub)
    for f,ang in [(1,0),(97,-math.pi),(192,-2*math.pi)]:hub.rotation_euler.y=ang;hub.keyframe_insert(data_path='rotation_euler',frame=f)
    for fc in hub.animation_data.action.fcurves:
      for kp in fc.keyframe_points:kp.interpolation='LINEAR'
def transformer(n,x,y,z,s=1):
    box(n+' tank',(x,y,z+1.1*s),(3.2*s,2.1*s,2.2*s),'graphite',.08*s)
    for side in (-1,1):
      for j in range(11):box(n+' radiator fin',(x-1.42*s+j*.28*s,y+side*1.17*s,z+1.1*s),(.11*s,.42*s,1.75*s),'steel',.013)
    cyl(n+' oil conservator',(x,y,z+2.67*s),.40*s,2.4*s,'graphite').rotation_euler.y=math.pi/2
    for j in range(3):
      xj=x-.9*s+j*.9*s;pipe('HV bushing',(xj,y-.45*s,z+2.18*s),(xj,y-.45*s,z+3.04*s),.11*s,'white')
      for k in range(6):cyl(n+' bushing shed',(xj,y-.45*s,z+(2.25+k*.125)*s),.19*s,.035*s,'brown' if 'brown' in M else 'graphite',16)
      pipe('Terminal',(xj,y-.45*s,z+3.04*s),(xj,y-.45*s,z+3.22*s),.075*s,'copper')
    box(n+' plinth',(x,y,z+.08*s),(3.6*s,2.7*s,.16*s),'concrete',.04)
def hvdc():
    box('Sea surface',(0,0,-.35),(155,120,.65),'water',.02)
    # Group of wind turbines at illustrative separation; scale deliberately compressed.
    for k,(x,y) in enumerate([(-47,29),(-20,36),(11,32),(40,37),(55,9),(-52,-2)]):turbine('WTG_%02d'%(k+1),x,y,0,.92)
    # fixed offshore jacket converter platform, leg bracing.
    for x in (-11.5,11.5):
      for y in (-7.6,7.6):cyl('Jacket primary leg',(x,y,2),.75,6.4,'yellow');cyl('Pile collar',(x,y,.25),1.05,.4,'steel')
    for y in (-7.6,7.6):
      for x1,x2 in [(-11.5,11.5),(11.5,-11.5)]:pipe('Jacket horizontal X-brace',(x1,y,.5),(x2,y,5.1),.28,'yellow')
    for x in (-11.5,11.5):
      pipe('Jacket X-brace',(x,-7.6,.5),(x,7.6,5.1),.26,'yellow');pipe('Jacket X-brace',(x,7.6,.5),(x,-7.6,5.1),.26,'yellow')
    box('HVDC main deck',(0,0,5.65),(30,20,.8),'graphite',.1);box('Process deck walking surface',(0,0,6.1),(29.7,19.7,.12),'floor',.025)
    fence('Deck rail',(-15,-10,6.17),(15,-10,6.17),1.2,1.45);fence('Deck rail',(15,-10,6.17),(15,10,6.17),1.2,1.45);fence('Deck rail',(-15,10,6.17),(15,10,6.17),1.2,1.45)
    # Cutaway enclosure and two valve rows with cooling cabinets.
    box('Converter hall base',(-4,3.2,6.45),(17,11,.5),'white',.045);box('Converter hall back',(-4,8.5,9.5),(17,.25,6.0),'navy',.035);box('Converter hall end',(-12.4,3.2,9.5),(.25,10.9,6),'navy',.035)
    for x in (-9,-5,-1,3):
      for y in (4.8,7.0):
       for tier in range(4):box('Generic modular valve level',(x,y,7.0+tier*.85),(2.55,1.22,.53),'silver',.035)
       for ix in (-1,1):profile('Valve bank support',(x+ix*1.12,y,6.7),(x+ix*1.12,y,10.3),.17,'white')
       box('Valve plinth',(x,y,6.7),(2.75,1.55,.2),'black',.025)
    sign('VSC CONVERTER HALL | CUTAWAY',(-4,-2.3,11.7),16.5,.7,.50)
    for x in (7.7,11.9):transformer('Converter transformer',x,2.8,6.22,1.05)
    for x in (7.7,11.9):cabinet('Cooling distribution cabinet',x,-.3,6.2,1.45,1.1,2.1,'teal')
    # Cable termination routes shown as visible schematic conduits, not live equipment.
    for i,col in enumerate(['blue','teal','red']):rail('AC collection conceptual route '+str(i),[(-10+i*.3,-8,0),(-10+i*.3,-8,6.4),(-10+i*.3,-4,6.4),(-5+i*.3,-4,6.4),(-5+i*.3,-1.8,6.4)],.13,col)
    for i,col in enumerate(['red','black']):rail('Bipole export cable '+str(i),[(5+i*.6,-1,6.5),(5+i*.6,-7,6.5),(5+i*.6,-9,6.5),(5+i*.6,-9,.15),(5+i*.6,-19,.05),(27+i*.6,-40,.05)],.19,col)
    box('DC cable landing marker',(27,-40,.2),(6,2,.25),'yellow',.04);text('DC arrow label','SUBSEA DC EXPORT  →  SHORE',(27,-40.1,.35),.55,'navy')
    # logistics: small deck crane and helideck.
    box('Helideck structure',(-7,-6.4,8.6),(10,7.0,.35),'navy',.06);cyl('Helideck landing circle',(-7,-6.4,8.81),2.7,.035,'green',64);text('Helipad H','H',(-7,-6.4,8.84),2.5,'white')
    for p in [(-11,-9,6.2),(-3,-9,6.2)]:person('Deck technician',*p,'orange')
    base=(12,-6.9,6.3);cyl('Service crane slew bearing',(base[0],base[1],6.5),.85,.45,'yellow');profile('Service crane boom',(base[0],base[1],7.1),(18,-7,13),.24,'yellow');pipe('Crane lifting line',(18,-7,13),(18,-7,7.6),.035,'black');cyl('Hook',(18,-7,7.5),.13,.22,'yellow')
    title_panel('OFFSHORE HVDC ENERGY HUB','COMPRESSED LAYOUT / CONCEPT ONLY / PRINCE KUMAR',(-8,-22,.04),29)
    return stage('Offshore HVDC Energy Hub',110,((92,-127,84),(0,3,6),42),((39,-55,31),(0,0,7.3),54))
def heat_exchanger(n,x,y,z,s=1):
    # Alternating plate stack between tie rods and end plates.
    for j in range(24):box(n+' plate',(x-.60*s+j*.052*s,y,z+.87*s),(.035*s,.76*s,1.30*s),'silver',.01)
    for xj in (x-.70*s,x+.68*s):box(n+' end frame',(xj,y,z+.87*s),(.12*s,1.03*s,1.54*s),'navy',.04)
    for dy in (-.48,.48):
      for dz in (.26,1.48):pipe(n+' tie rod',(x-.83*s,y+dy*s,z+dz*s),(x+.82*s,y+dy*s,z+dz*s),.035*s,'copper')
def pump(n,x,y,z,s=1):
    box(n+' mounting skid',(x,y,z+.08*s),(1.8*s,.83*s,.16*s),'graphite',.05);cyl(n+' motor',(x+.35*s,y,z+.50*s),.32*s,.85*s,'blue').rotation_euler.y=math.pi/2;cyl(n+' volute',(x-.43*s,y,z+.50*s),.36*s,.26*s,'teal').rotation_euler.y=math.pi/2
    for j in range(9):cyl(n+' motor cooling rib',(x+.04*s+j*.08*s,y,z+.50*s),.34*s,.022*s,'graphite',24).rotation_euler.y=math.pi/2
    pipe(n+' suction nozzle',(x-.56*s,y,z+.50*s),(x-1.05*s,y,z+.50*s),.15*s,'blue');pipe(n+' discharge nozzle',(x-.43*s,y,z+.68*s),(x-.43*s,y,z+.98*s),.13*s,'teal')
def dc_rack(n,x,y,z=0):
    # front always -Y, rear liquid manifold; 42U representative visual rack.
    box(n+' frame',(x,y,z+1.10),(1.12,1.30,2.20),'black',.04);box(n+' glass-free front fascia',(x,y-.663,z+1.10),(1.04,.04,2.12),'graphite',.022)
    for j in range(13):
      zz=z+.23+j*.13;box(n+' server tray',(x,y-.693,zz),(.92,.04,.105),'steel',.006)
      for k in range(4):box(n+' inlet grille',(x-.31+k*.20,y-.719,zz),(.13,.015,.065),'black',.003)
      box(n+' green LED',(x+.415,y-.724,zz),(.018,.012,.020),'led',0)
    for dx,c in [(-.35,'blue'),(.35,'red')]:
      pipe(n+' vertical coolant manifold',(x+dx,y+.74,z+.16),(x+dx,y+.74,z+2.0),.040,c)
      for j in range(7):pipe(n+' coolant branch',(x+dx,y+.74,z+.30+j*.24),(x+dx*.25,y+.70,z+.30+j*.24),.020,c)
    box(n+' aisle label',(x,y-.70,z+2.0),(.78,.02,.12),'navy',.01);text(n+' asset tag',n,(x,y-.715,z+2),.10,'white',(math.pi/2,0,0))
def data_center():
    box('Facility slab',(0,0,-.28),(30,22,.56),'concrete',.10);box('Raised technical floor',(0,1.2,.04),(29,18,.15),'floor',.02)
    for x in range(-14,15,2):box('Raised floor seam',(x,1.2,.118),(.015,17.9,.012),'steel',0)
    for y in range(-7,10,2):box('Raised floor seam',(0,y,.119),(28.8,.015,.012),'steel',0)
    box('Facility back wall',(0,10.4,2.4),(30,.25,4.8),'white',.05);box('Service end wall',(14.8,3.7,2.4),(.22,13.5,4.8),'white',.05)
    for x in range(-14,15,4):profile('Building frame',(x,9.9,.1),(x,9.9,4.7),.17,'steel');profile('Open-frame ceiling beam',(x,9.9,4.7),(x,-7.2,4.7),.17,'steel')
    # Server row along cold aisle, opposite row rotated independently using reversed rack fronts by actual geometry copy.
    for r,y in enumerate((-1.0,4.6)):
      for j,x in enumerate([-7.4,-5.9,-4.4,-2.9,-1.4,.1,1.6,3.1]):dc_rack('R%02d-%02d'%(r+1,j+1),x,y,.13)
    # clear front service aisles. Back manifold loop overhead distinct red return/blue supply.
    for y in (-.16,5.44):
      for c,dy,dz in [('blue',-.18,3.35),('red',.18,3.65)]:
       pipe('Technology cooling loop overhead',(-9,y+dy,dz),(5.0,y+dy,dz),.07,c)
       for x in [-7.4,-5.9,-4.4,-2.9,-1.4,.1,1.6,3.1]:
        rail('Rack manifold drop',[(x,y+dy,dz),(x,y+dy,2.55),(x,y,2.08)],.036,c)
    # CDU cutaway at right, N+1 pump pair, plate heat exchanger and isolated facility loop.
    for x in (7.0,11.0):
      box('CDU skid base',(x,4.7,.19),(3.6,4.0,.28),'graphite',.045);heat_exchanger('Plate exchanger',x,5.5,.35,1.15);pump('Variable speed circulation A',x-.65,3.64,.35,.65);pump('Variable speed circulation B',x+.70,3.64,.35,.65)
      cabinet('CDU control cabinet',x+1.15,6.14,.35,.72,.85,2.05,'teal');sign('CDU-A' if x<8 else 'CDU-B / STANDBY',(x,4.74,2.59),3.5,.45,.26)
      # Representative common suction / discharge piping connected to both pump nozzles.
      for xp in (x-.65,x+.70):
       suction=(xp-1.05*.65,3.64,.35+.50*.65);discharge=(xp-.43*.65,3.64,.35+.98*.65)
       rail('CDU pump suction connection',[suction,(suction[0],3.12,suction[2]),(suction[0],3.12,.68)],.083,'blue')
       rail('CDU pump discharge connection',[discharge,(discharge[0],3.64,1.27),(discharge[0],4.56,1.27)],.074,'blue')
       cyl('Concept pump isolator bonnet',(suction[0],3.12,.81),.10,.18,'steel',16);cyl('Visual isolation valve handle',(suction[0],3.12,.93),.15,.045,'yellow',24)
      rail('CDU common suction header',[(x-1.58,3.12,.68),(x+1.45,3.12,.68)],.10,'blue')
      rail('CDU exchanger to suction concept',[(x-.68,5.5,.75),(x-1.58,5.5,.75),(x-1.58,3.12,.68)],.10,'blue')
      rail('CDU common discharge header',[(x-1.05,4.56,1.27),(x+1.50,4.56,1.27)],.095,'blue')
      rail('CDU technology supply',[(x+1.50,4.56,1.27),(x+1.50,4.56,3.35),(x+1.50,5.26,3.35),(5,5.26,3.35)],.08,'blue')
      rail('CDU technology return',[(5,5.62,3.65),(x,5.62,3.65),(x,5.62,2.10),(x,5.5,1.80)],.08,'red')
      for c,dy in [('teal',-.25),('orange',.25)]:rail('Facility water separate loop',[(x,6.15+dy,1.35),(x,7.6+dy,1.35),(x,7.6+dy,2.9),(13.5,7.6+dy,2.9)],.09,c)
    # Connect both TCS row headers into a common visible pair, keeping facility loop separate.
    for c,off,z in [('blue',-.18,3.35),('red',.18,3.65)]:
      rail('TCS row header join',[(5,-.16+off,z),(5.45,-.16+off,z),(5.45,5.44+off,z),(5,5.44+off,z)],.07,c)
    # Facility heat rejection equipment outside service enclosure.
    for x in (8,12):
      box('Dry cooler coil housing',(x,-4.3,1.08),(3.25,2.0,1.95),'white',.06)
      for yy in (-4.7,-3.9):
       for xx in (x-.75,x+.75):
        fan=assembly('Axial fan rotor');fan.location=(xx,yy,2.15)
        # Shroud is an annulus, not a solid disc.
        vs=[];n=40
        for z in (2.04,2.20):
         for rr in (.54,.46):
          vs.extend([(xx+rr*math.cos(q*2*math.pi/n),yy+rr*math.sin(q*2*math.pi/n),z) for q in range(n)])
        fs=[]
        for q in range(n):
         q2=(q+1)%n;fs.extend([(q,q2,2*n+q2,2*n+q),(n+q,3*n+q,3*n+q2,n+q2),(2*n+q,2*n+q2,3*n+q2,3*n+q),(q,n+q,n+q2,q2)])
        mesh_obj('Axial fan guard shroud',vs,fs,'graphite')
        parent_keep(cyl('Axial fan centre',(xx,yy,2.16),.14,.06,'silver',24),fan)
        for q in range(6):
         a=q*math.pi/3;o=box('Swept fan blade',(xx+.29*math.cos(a),yy+.29*math.sin(a),2.12),(.30,.10,.035),'navy',.008);o.rotation_euler.z=a+.34;parent_keep(o,fan)
        for fr,a in [(1,0),(97,math.pi*4),(192,math.pi*8)]:fan.rotation_euler.z=a;fan.keyframe_insert(data_path='rotation_euler',frame=fr)
        for fc in fan.animation_data.action.fcurves:
         for kp in fc.keyframe_points:kp.interpolation='LINEAR'
      for j in range(12):box('Coil face fin',(x-1.42+j*.26,-5.34,1.13),(.09,.065,1.45),'steel',.01)
    # Concept separate facility loop turns along perimeter and connects to both heat rejection units.
    for c,off,z in [('teal',-.25,2.9),('orange',.25,3.12)]:
      rail('Facility perimeter header',[(13.5,7.6+off,2.9),(13.5+off,7.6+off,z),(13.5+off,-3.1,z),(8,-3.1+off,z)],.095,c)
      for x in (8,12):rail('Dry cooler branch',[(x,-3.1+off,z),(x,-3.1+off,1.7),(x,-3.30,1.7)],.07,c)
    # Front edge structural supports are outside work aisles.
    for x in (-14.1,14.1):profile('Front edge column',(x,-7.2,.13),(x,-7.2,4.7),.17,'steel')
    profile('Front edge header',(-14.1,-7.2,4.7),(14.1,-7.2,4.7),.17,'steel')
    sign('FACILITY HEAT REJECTION',(10,-5.55,2.65),7.4,.47,.27)
    for x in (-7.5,-4.5,-1.5,1.5):box('Cable ladder support',(x,8.7,3.7),(.14,.14,1.75),'steel')
    for r in (-1,1):pipe('Overhead cable ladder beam',(-10,8.6+r*.21,3.6),(5,8.6+r*.21,3.6),.055,'graphite')
    for x in range(-10,6):profile('Cable ladder crossbar',(x,8.39,3.57),(x,8.81,3.57),.065,'steel')
    # PDU switchgear, operations station, engineering demonstrator.
    for x in (-12.7,-11.1,-9.5):cabinet('Power distribution unit',x,6.5,.13,1.4,.92,2.15,'white')
    sign('POWER DISTRIBUTION',(-11.1,5.9,2.67),4.2,.45,.23)
    box('Operator workbench',(-11.6,-4.6,.55),(3.4,1.65,1.08),'navy',.05);box('Operator monitor',(-11.6,-4.45,1.5),(2.6,.13,.77),'black',.04);box('Operator monitor display',(-11.6,-4.53,1.5),(2.45,.014,.63),'glow',.02)
    for k in range(8):box('Illustrative load graph',(-12.65+k*.28,-4.541,1.38),( .18,.01,.18+(k%3)*.08),'navy',.005)
    person('Operations technician',-11.8,-6.0,.13,'white');person('Service technician',5.9,1.4,.13,'white')
    for y in (-6.5,1.5,7.7):box('Aisle demarcation',(-3.0,y,.144),(14.7,.075,.02),'yellow',0)
    for x,c,l in [(7.8,'blue','TCS SUPPLY'),(10.0,'red','TCS RETURN'),(12.5,'teal','FACILITY WATER')]:text('Loop legend '+l,l,(x,-7.1,.155),.18,c)
    title_panel('LIQUID-COOLED AI COMPUTE HALL','TWO SEPARATE FLUID LOOPS / 16 RACK CONCEPT / PRINCE KUMAR',(0,-9.65,.12),25)
    return stage('Liquid-cooled AI Compute Hall',32,((37,-45,32),(0,1.3,1.6),49),((9.0,-1.6,3.4),(9.0,4.6,1.3),24))
def hydro():
    # Cutaway landscape: surface upper reservoir at level 15, lower underground at 1.
    # Structural concept only, no pressure vessel sizing or actual hydraulic design.
    box('Base geological section',(0,0,-1.1),(58,31,2.2),'graphite',.16)
    # stepped layered hill / bedrock preserved to rear and on flanks, front visible.
    for k in range(5):
      box('Granite bedrock stratum '+str(k),(-12,5.2,k*2.5+1.25),(33-k*3.0,18.8,2.5),'terrain' if k%2 else 'concrete',.16)
    box('Hilltop crest',(-17,3.9,13.7),(22,17,2.0),'grass',.22)
    for x in (-26,-8):box('Upper reservoir side embankment',(x,4.0,15.0),(2.2,13.8,1.4),'concrete',.15)
    for y in (-2.6,10.6):box('Upper reservoir side embankment',(-17,y,15),(15.8,2.0,1.4),'concrete',.15)
    box('Upper reservoir water',(-17,4.0,14.78),(15.65,11.10,.22),'water',.025);sign('UPPER RESERVOIR',(-17,-3.7,15.9),15,.9,.6)
    # Intake tower and isolation gate.
    box('Intake concrete structure',(-10,-.9,15.2),(2.1,2.2,1.6),'concrete',.09)
    for j in range(7):box('Intake trash rack',(-10.8+j*.27,-2.04,15.03),(.09,.12,.93),'steel',.015)
    cabinet('Intake gate control',-9.3,-.7,15.8,.62,.55,1.1,'white')
    # Visible schematic penstock slopes down to underground cavern; no buried hidden geometry.
    points=[(-10,-2.0,14.45),(-10,-5,14.45),(-5,-7,10.8),(3,-7,4.9),(6,-5.1,3.2),(9,-4.1,3.2)]
    rail('Penstock conceptual','' if False else points,.57,'blue')
    for i,p in enumerate(points[1:-1]):cyl('Penstock welded flange '+str(i),p,.70,.15,'steel')
    text('Water flow annotation','PENSTOCK / BIDIRECTIONAL',(-6,-9.8,4.7),.65,'navy',(math.pi/2,0,0))
    # Illuminated symbolic marker traces generation and pumping directions; not water physics.
    pulse=cyl('Illustrative flow direction marker',(-10,-2,15.25),.19,.22,'glow',20)
    pts=[(p[0],p[1],p[2]+.76) for p in points]
    animate_position(pulse,[1,20,40,60,80,97,116,136,156,176,192],pts+list(reversed(pts[:-1])))
    text('Marker disclosure','FLOW MARKER ONLY / NO WATER SIMULATION',(-7,-8.1,.41),.37,'navy')
    # Excavated powerhouse chamber shell floor/back/arched ribs, front open.
    box('Underground powerhouse foundation',(8,0,.35),(24,13,.7),'concrete',.12);box('Powerhouse back lining',(8,6.3,4.4),(24,.55,8.1),'concrete',.1)
    for x in (-3,3,9,15,20):
      pts=[(x,-6.3,0.75),(x,-6.3,5.2),(x,-4.6,7.1),(x,-1.6,8.0),(x,2.6,8.0),(x,5.0,6.9),(x,6.3,5.1),(x,6.3,.75)]
      for i,(a,b) in enumerate(zip(pts,pts[1:])):profile('Cavern support arch',a,b,.27,'steel')
    sign('UNDERGROUND POWERHOUSE | CUTAWAY',(8,-6.8,8.45),22,.9,.58)
    # Reversible Francis pump-turbine concept: generator above runner, draft outlet.
    for j,x in enumerate((5,13)):
      cyl('Spiral case concept',(x,-.1,2.15),1.60,1.1,'teal',48);cyl('Turbine foundation',(x,-.1,.77),1.9,.2,'graphite',48);cyl('Pump-turbine housing',(x,-.1,1.36),1.33,.80,'blue',40)
      pipe('Vertical shaft',(x,-.1,2.7),(x,-.1,4.2),.21,'silver');cyl('Motor-generator enclosure',(x,-.1,4.45),1.15,1.34,'navy',40);cyl('Generator ventilation ring',(x,-.1,5.17),1.2,.12,'steel',48)
      for t in range(16):
       a=t*2*math.pi/16;box('Generator cooling baffle',(x+1.11*math.cos(a),-.1+1.11*math.sin(a),4.45),(.11,.11,.98),'steel',.008)
      for z in (3.45,5.40):fence('Turbine maintenance platform',(x-2.1,-2.1,z),(x+2.1,-2.1,z),.95,.8)
      for y in (-2.25,2.1):box('Maintenance platform',(x,y,3.36),(4.75,1.15,.20),'floor',.035)
      rail('Draft tube conceptual route',[(x,0,1.1),(x,2.7,1.05),(x,5.5,1.05),(x,7.5,.9)],.55,'blue')
      sign('REVERSIBLE UNIT %d'%(j+1),(x,-2.65,5.85),5.8,.55,.31)
    rail('Penstock branch A',[(9,-4.1,3.2),(5,-4.1,3.2),(5,-1.65,2.15)],.45,'blue');rail('Penstock branch B',[(9,-4.1,3.2),(13,-4.1,3.2),(13,-1.65,2.15)],.45,'blue')
    # Lower reservoir, separated from cavern by wall and visible draft tube outlet.
    box('Lower rock storage basin',(14,10.3,.15),(23,8.7,.30),'concrete',.1);box('Lower water basin',(14,10.3,.40),(21.8,7.5,.17),'water',.035)
    for x in (2.5,25.5):box('Lower reservoir side wall',(x,10.3,1),(.55,8.8,1.8),'concrete')
    box('Lower reservoir back wall',(14,14.6,1),(23,.55,1.8),'concrete');sign('LOWER RESERVOIR',(15,14.3,2.3),15,.7,.4)
    # Transmission transformers and power system service yard above ground away from water.
    box('Electrical substation yard',(21,-9.1,1),(12.0,8.0,.4),'floor',.05)
    for x in (17.8,23.8):transformer('GSU transformer',x,-9.2,1.22,.9)
    for y in (-13.0,-5.4):fence('Substation perimeter',(15,y,1.22),(27,y,1.22),1.3,1.2)
    for x in (15,27):fence('Substation perimeter',(x,-13,1.22),(x,-5.4,1.22),1.3,1.2)
    sign('GRID CONNECTION',(21,-13.3,2.65),11,.65,.41)
    for x in (17.8,23.8):rail('Generator electrical cable',[(x,-8.5,2.3),(x,-5.3,2.3),(x,-4.8,2.3),(x-5,-4.8,3.0)],.10,'orange')
    title_panel('PUMPED HYDRO STORAGE | SECTION','CONCEPTUAL CLOSED LOOP / NOT CIVIL DESIGN / PRINCE KUMAR',(0,-14.7,.22),32)
    return stage('Underground Pumped Hydro Storage',60,((65,-77,55),(-1,0,6),46),((39,-35,24),(9,-1.3,3.5),51))
def container(n,x,y,z,col='container1',orient='x',L=6.06):
    # Nominal 20-foot dimensions in meters. No claim of ISO structural compliance.
    W=2.44; H=2.59; objs=[box(n+' container shell',(x,y,z+H/2),(L,W,H),col,.035)]
    # side corrugations, vertical corner posts, top/lower rails; actual 3D.
    for j in range(max(7,int(L/.38))):
      xx=x-L/2+.25+j*(L-.50)/(max(7,int(L/.38))-1)
      for s in (-1,1):objs.append(box(n+' corrugation',(xx,y+s*(W/2+.021),z+H/2),(.07,.045,H-.26),col,.01))
    for s in (-1,1):
      for r in (-1,1):objs.append(box(n+' corner post',(x+s*(L/2-.08),y+r*(W/2-.07),z+H/2),(.16,.14,H),'graphite',.01))
      for zz in (.06,H-.06):objs.append(box(n+' longitudinal rail',(x,y+s*W/2,z+zz),(L,.10,.13),'graphite',.008))
    for sy in (-1,1):objs.append(box(n+' cargo door',(x+L/2+.025,y+sy*.57,z+H/2),(.038,1.05,H-.27),col,.018));objs.append(pipe(n+' door locking rod',(x+L/2+.055,y+sy*.57,z+.21),(x+L/2+.055,y+sy*.57,z+H-.20),.035,'silver'))
    return objs
def agv(n,x,y,z=0):
    pod=assembly(n);pod.location=(x,y,z)
    for o in [box(n+' low deck chassis',(x,y,z+.52),(6.5,2.7,.58),'yellow',.085),box(n+' battery enclosure',(x,y,z+.31),(4.6,1.82,.38),'graphite',.035),box(n+' sensor mast',(x+2.65,y,z+1.01),(.28,.4,.57),'navy',.03),cyl(n+' scanner',(x+2.65,y,z+1.44),.17,.27,'glow',16)]:parent_keep(o,pod)
    for xx in (x-2.25,x+2.25):
      for yy in (y-1.22,y+1.22):o=cyl(n+' pneumatic tire',(xx,yy,z+.43),.44,.30,'black',24);o.rotation_euler.x=math.pi/2;parent_keep(o,pod);h=cyl(n+' wheel hub',(xx,yy+(.18 if yy>y else -.18),z+.43),.21,.055,'silver',18);h.rotation_euler.x=math.pi/2;parent_keep(h,pod)
    return pod
def port():
    box('Harbor sea',(0,0,-.38),(100,80,.7),'water',.035);box('Reclaimed terminal ground',(0,10,.0),(86,52,.85),'concrete',.12);box('Quay edge',(0,-16,.45),(86,1.6,.5),'white',.07)
    # ship hull with tapered bow and stern; complete mesh closed.
    z0=-.1;z1=2.8;outline=[(-33,-28),(-29,-32),(23,-32),(35,-28),(23,-23),(-29,-23)]
    v=[(x,y,z) for z in (z0,z1) for x,y in outline];f=[(5,4,3,2,1,0),(6,7,8,9,10,11)]+[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)];mesh_obj('Container vessel hull',v,f,'navy');box('Visible deck cargo hold',(0,-27.4,2.95),(52,7.7,.33),'graphite',.06)
    # bridge / funnel and deck containers.
    box('Ship bridge block',(-25,-27.5,5.35),(8,6.2,4.7),'white',.12)
    for i in range(6):box('Bridge window',(-28.0+i*1.2,-30.64,6.65),(1.03,.055,.67),'glass',.02)
    box('Bridge navigation roof',(-25,-27.5,7.82),(8.7,6.9,.3),'white',.06);profile('Navigation mast',(-25,-27.4,7.9),(-25,-27.4,10),.18,'steel');profile('Antenna',(-25.9,-27.4,9.5),(-24.1,-27.4,9.5),.09,'steel')
    for x in (-15,-8, -1,6,13,20):
      for y in (-28.8,-26.0):
       for z in (3.13,5.72):container('Vessel TEU',x,y,z,random.choice(['container1','container2','container3','container4']))
    # STS crane rails and two portal crane assemblies, wheel bogies and braced girders.
    for y in (-14.2,-6.0):pipe('STS runway rail',(-42,y,.49),(42,y,.49),.12,'steel')
    for x in (-13,17):
      for xx in (x-4.4,x+4.4):
       for yy in (-14.2,-6.0):
        box('Crane travel bogie',(xx,yy,.96),(2.0,1.0,.85),'graphite',.05);profile('Gantry leg',(xx,yy,1.2),(xx,yy,18.1),.75,'teal')
        for j in (-.65,.65):o=cyl('Gantry wheel',(xx+j,yy,.60),.31,.24,'black',20);o.rotation_euler.x=math.pi/2
       profile('Portal side truss',(xx,-14.2,5),(xx,-6,17),.27,'teal');profile('Portal side truss',(xx,-6,5),(xx,-14.2,17),.27,'teal')
      for yy in (-14.2,-6):profile('Portal transverse beam',(x-4.4,yy,18.0),(x+4.4,yy,18.0),.60,'teal')
      # sea-side boom traverses ship, land-side boom supports trolley.
      for xx in (x-.9,x+.9):
       profile('Crane boom upper chord',(xx,-34,23.5),(xx,1.4,23.5),.32,'teal');profile('Crane boom lower chord',(xx,-34,21.2),(xx,1.4,21.2),.29,'teal')
       for j in range(11):
        yy=-34+j*3.2;profile('Boom diagonals',(xx,yy,21.2),(xx,yy+3.2,23.5),.18,'teal')
      for yy in (-34,-26,-18,-10,-2,1.4):profile('Boom cross tie',(x-.9,yy,23.5),(x+.9,yy,23.5),.27,'yellow')
      for xx in (x-4.4,x+4.4):profile('Crane apex brace',(xx,-8,18.1),(x,-9.8,28.2),.31,'teal')
      for yy in (-33,1.2):pipe('Boom stay',(x,-9.8,28.2),(x,yy,23.5),.085,'steel')
      sign('SHIP-TO-SHORE', (x,-14.6,18.9),8.9,.75,.51)
      box('Operator cabin',(x+1.25,-11.5,20.2),(1.4,2.2,1.6),'white',.05);box('Operator cabin glazing',(x+1.25,-12.65,20.3),(1.25,.07,.85),'glass',.025)
      trolley=assembly('STS traversing trolley');trolley.location=(x,-24,21.0)
      for o in [box('Trolley carriage',(x,-24,21),(2.0,2.5,.55),'yellow',.06),box('Container spreader',(x,-24,10.4),(6.1,2.44,.24),'yellow',.04)]:parent_keep(o,trolley)
      for xx in (x-1.0,x+1):
       for yy in (-24.8,-23.2):parent_keep(pipe('Hoist ropes',(xx,yy,20.72),(xx,yy,10.53),.035,'black'),trolley)
      # Horizontal travel demonstration only, no loaded hoist trajectory/physics claim.
      animate_position(trolley,[1,97,192],[(x,-24,21),(x,-8,21),(x,-24,21)])
    # Yard container bays and traffic lanes, representative stacking with clearance.
    for r,y in enumerate((8,12.2,20,24.2)):
      for j,x in enumerate(range(-33,35,9)):
       for i in range(1+(r+j)%2):container('Yard stack R%d B%d L%d'%(r+1,j+1,i+1),x,y,.46+i*2.59,['container1','container2','container3','container4'][(r+j)%4])
      text('Bay row '+str(r+1),'YARD BLOCK '+str(r+1),(37,y,.49),.65,'navy')
    # AGVs in clearly defined lanes, simple keyframed path with fixed straight travel.
    for y in (1.3,16.1,29):
      for s in (-1,1):box('Vehicle lane boundary',(0,y+s*2.0,.46),(81,.09,.025),'yellow',0)
      for x in range(-38,40,4):box('Dashed lane center',(x,y,.46),(2.0,.06,.026),'white',0)
    for k,(x,y) in enumerate([(-30,1.3),(14,16.1),(-21,29)]):
      o=agv('Battery AGV '+str(k+1),x,y,.45);animate_position(o,[1,97,192],[(x,y,.45),(x+20,y,.45),(x,y,.45)])
    # Charger island separated from vehicle lanes and explicit shore power cable point.
    for x in (26,31,36):cabinet('AGV DC charger',x,33.1,.45,1.3,.86,2.15,'teal')
    fence('Charging barrier',(22,34.3,.45),(39,34.3,.45),1.2,1.2);sign('ELECTRIC AGV CHARGING',(31,32.25,3.18),15,.75,.47)
    for x in (-37,-33):cabinet('Shore power connecting station',x,-11.0,.45,1.4,.85,2.1,'blue')
    rail('Shore connection cable schematic',[(-35,-11.5,1.0),(-35,-16.5,1.0),(-35,-22.0,1.8),(-31.2,-23.0,2.8)],.12,'orange')
    sign('SHORE POWER',(-35,-12.0,3.0),8,.7,.45)
    person('Port safety engineer',-39,4,.45,'orange');person('Port worker',-39,7,.45,'orange')
    title_panel('ELECTRIFIED CONTAINER PORT','STS / AGV / CHARGING / SHORE POWER / CONCEPT ONLY',(0,-37.6,.05),35)
    return stage('Electrified Container Port',95,((110,-127,89),(0,3,5.7),48),((37,-63,37),(1,-16,10),48))

SCENES={'wafer_fab':wafer,'offshore_hvdc':hvdc,'ai_data_center':data_center,'pumped_hydro':hydro,'electric_container_port':port}
for key in (list(SCENES) if A.scene=='all' else [A.scene]):
    reset();cams=SCENES[key]();s=bpy.context.scene;s['Author']='Prince Kumar';s['Institution']='Sandip University, Nashik';s['Evidence scope']='Original conceptual Blender visualization. Not physical operation, engineering approval, or validated simulation.';s['Scene ID']=key
    s.frame_set(1);bpy.context.view_layer.update()
    # Native geometry validation: finite transforms, nonzero mesh verts, cameras, lights.
    fail=[];mesh_count=0;verts=0
    for ob in s.objects:
      if not all(math.isfinite(t) for t in tuple(ob.location)+tuple(ob.rotation_euler)+tuple(ob.scale)):fail.append(ob.name+': nonfinite transform')
      if ob.type=='MESH':
       mesh_count+=1;verts+=len(ob.data.vertices)
       if not ob.data.vertices:fail.append(ob.name+': empty mesh')
    assert not fail,fail
    report={'scene':key,'scene_name':s.name,'blender_version':bpy.app.version_string,'objects':len(s.objects),'mesh_objects':mesh_count,'vertices':verts,'animated_objects':sum(o.animation_data is not None for o in s.objects),'cameras':len(cams),'materials':len(bpy.data.materials),'geometry_checks':'PASS','check_scope':'finite transforms, nonempty native meshes, named cameras; not physical clearance or engineering validation','renders':[]}
    assert len(cams)==2 and mesh_count>100
    # Camera view on open and useful timeline markers; all assets embedded.
    for screen in bpy.data.screens:
      for ar in screen.areas:
       if ar.type=='VIEW_3D':
        ar.spaces.active.region_3d.view_perspective='CAMERA';ar.spaces.active.shading.type='MATERIAL'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(O/(key+'.blend')),compress=True)
    if A.render:
      for i,c in enumerate(cams):
        s.frame_set(1 if i==0 else 97);s.camera=c;s.render.filepath=str(O/(key+['_overview.png','_detail.png'][i]));bpy.ops.render.render(write_still=True);report['renders'].append(Path(s.render.filepath).name)
    (O/(key+'_validation.json')).write_text(json.dumps(report,indent=2))
    print('DONE '+json.dumps(report),flush=True)
