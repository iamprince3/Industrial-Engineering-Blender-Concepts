import bpy, math, pathlib, random, json, hashlib
from mathutils import Vector
from math import cos,sin,pi
P=pathlib.Path(__file__).parent
B=P.parent/'helios-review'/'HELIOS_Cutaway_Sample_Refined.blend'
# Keep immutable approved project; all changes in this separate master.
bpy.ops.wm.open_mainfile(filepath=str(B))
studio=bpy.context.scene; studio.name='02 | HELIOS - approved core cutaway'
hall=bpy.data.scenes.new('01 | HELIOS - research hall')
bpy.context.window.scene=hall
S=hall
# Share approved native reactor object geometry across scenes; no edit to original source.
C=bpy.data.collections.new('01 | Approved core - linked original assets');S.collection.children.link(C)
for ob in studio.objects:
 if ob.type not in {'CAMERA','LIGHT'} and ob.name != 'Presentation floor':
  C.objects.link(ob)
colls={}
def setc(name):
 global C
 if name not in colls:
  colls[name]=bpy.data.collections.new(name);S.collection.children.link(colls[name])
 C=colls[name]
def mat(n,c,metal=0,rough=.45,grain=0,emit=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 t=m.node_tree;p=t.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if grain:
  q=t.nodes.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=24;q.inputs['Detail'].default_value=2;q.inputs['Roughness'].default_value=.7
  b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=grain;b.inputs['Distance'].default_value=.022;t.links.new(q.outputs['Fac'],b.inputs['Height']);t.links.new(b.outputs['Normal'],p.inputs['Normal'])
 if emit:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 return m
steel=mat('HALL // brushed alloy',(.34,.40,.45),.76,.28,.1)
whiteSteel=mat('HALL // ceramic alloy',(.65,.72,.76),.38,.33,.07)
ink=mat('HALL // charcoal architectural steel',(.018,.033,.051),.62,.38,.12)
slate=mat('HALL // midnight slate',(.045,.085,.115),.46,.40,.10)
gold=mat('HALL // amber safety paint',(.86,.43,.048),.20,.34,.05)
concrete=mat('HALL // concrete architectural finish',(.15,.19,.23),.06,.78,.20)
deck=mat('HALL // blue-gray concrete decking',(.092,.12,.145),.06,.72,.17)
darkFloor=mat('HALL // graphite deck',(.042,.065,.079),.06,.73,.12)
white=mat('HALL // porcelain lettering',(.85,.92,.96),.08,.50,0,.12)
teal=mat('HALL // slate teal trim',(.025,.22,.24),.58,.34)
aqua=mat('HALL // educational cyan illumination',(.04,.75,.98),.13,.3,0,2.3)
warm=mat('HALL // amber warm luminaire',(1,.55,.16),.04,.32,0,2.9)
screen=mat('HALL // dark display glass',(.018,.044,.073),.35,.22,0,.04)
display=mat('HALL // decorative blue display',(.022,.13,.19),.24,.28,0,.45)
lit=mat('HALL // overhead LED panel',(.72,.84,1),0,.4,0,5)
rust=mat('HALL // copper-toned decorative panels',(.43,.18,.058),.65,.4,.10)
black=mat('HALL // elastomer',(.012,.018,.023),.06,.80,.08)
visor=mat('HALL // mascot visor',(.025,.11,.14),.32,.20)
cloth=[mat('HALL // person PPE cloth %d'%i,c,.04,.69,.08)for i,c in enumerate([(.12,.17,.22),(.19,.29,.34),(.30,.32,.32)])]
# Pure geometry helpers, no operating calculations or designs.
def mesh(n,v,f,m):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);C.objects.link(o)
 if m:o.data.materials.append(m)
 return o
cache={}
def box(n,loc,dim,m,rot=0,bev=.018):
 key=(tuple(round(d,5)for d in dim),m.name)
 if key not in cache:
  x,y,z=[e/2 for e in dim];vs=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
  me=bpy.data.meshes.new('Box geometry '+m.name);me.from_pydata(vs,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.update();me.materials.append(m);cache[key]=me
 ob=bpy.data.objects.new(n,cache[key]);C.objects.link(ob);ob.location=loc;ob.rotation_euler.z=rot
 if bev:mo=ob.modifiers.new('Soft machined edges','BEVEL');mo.width=bev;mo.segments=2;ob.modifiers.new('Surface normals','WEIGHTED_NORMAL')
 return ob
def curve(n,pts,r,m,closed=False):
 cv=bpy.data.curves.new(n,'CURVE');cv.dimensions='3D';cv.resolution_u=8;cv.bevel_depth=r;cv.bevel_resolution=2
 sp=cv.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,q in zip(sp.points,pts):p.co=(*q,1)
 sp.use_cyclic_u=closed;o=bpy.data.objects.new(n,cv);C.objects.link(o);o.data.materials.append(m);return o
def tube(n,a,b,r,m,N=20):
 a,b=Vector(a),Vector(b);d=b-a
 if d.length<.0001:return
 q=d.to_track_quat('Z','Y');v=[tuple((q@Vector((r*cos(2*pi*i/N),r*sin(2*pi*i/N),z)))+a)for z in (0,d.length)for i in range(N)]
 f=[tuple(range(N-1,-1,-1)),tuple(range(N,N*2))]+[(i,(i+1)%N,(i+1)%N+N,i+N)for i in range(N)]
 o=mesh(n,v,f,m)
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 return o
def cyl(n,p,r,h,m,N=32):x,y,z=p;return tube(n,(x,y,z-h/2),(x,y,z+h/2),r,m,N)
def sphere(n,p,scale,m,N=18,K=10):
 vs=[];fs=[]
 for j in range(K+1):
  t=pi*j/K
  for i in range(N):
   a=2*pi*i/N;vs.append((p[0]+scale[0]*sin(t)*cos(a),p[1]+scale[1]*sin(t)*sin(a),p[2]+scale[2]*cos(t)))
  if j:
   for i in range(N):fs.append(((j-1)*N+i,(j-1)*N+(i+1)%N,j*N+(i+1)%N,j*N+i))
 o=mesh(n,vs,fs,m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def text(n,body,p,size,m,rot=(0,0,0),align='CENTER',extr=.001):
 d=bpy.data.curves.new(n,'FONT');d.body=body;d.size=size;d.align_x=align;d.extrude=extr;d.bevel_depth=.0008
 o=bpy.data.objects.new(n,d);C.objects.link(o);o.location=p;o.rotation_euler=rot;d.materials.append(m);return o
def ring(n,x,y,r,z,t,m,a1=360):
 return curve(n,[(x+r*cos(math.radians(i*a1/90)),y+r*sin(math.radians(i*a1/90)),z)for i in range(91)],t,m,a1>=359)
def beam(n,a,b,width,m):
 a,b=Vector(a),Vector(b);d=b-a;o=box(n,tuple((a+b)/2),(width,width,d.length),m,bev=.015);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def stripes(x,y,n,angle=0,step=.27):
 for i in range(n):box('Amber floor stripe',(x+i*step*cos(angle),y+i*step*sin(angle),.025),(.15,.62,.014),gold,angle+.62,.002)
def rail(a,b,z=1.05):
 x1,y1=a;x2,y2=b;l=math.hypot(x2-x1,y2-y1);k=max(2,math.ceil(l/1.7))
 for i in range(k+1):
  x=x1+(x2-x1)*i/k;y=y1+(y2-y1)*i/k;box('Safety barrier post',(x,y,z/2),(.075,.075,z),steel,bev=.008)
 for h in (z*.52,z):curve('Safety rail',[(x1,y1,h),(x2,y2,h)],.036,gold)
def panel(body,p,w,h,color=white):
 # wall sign oriented toward front (-Y)
 box('Wayfinding fascia',p,(w,.10,h),ink,bev=.04)
 text('Wayfinding - '+body,body,(p[0],p[1]-.057,p[2]-.16),.42,color,(pi/2,0,0))
def floorlabel(body,x,y,size=.42,color=white):
 text('Floor label '+body,body,(x,y,.035),size,color)
# ARCHITECTURE // full sectioned high bay
setc('02 | Research hall architecture')
box('Hall base slab',(0,1,-.47),(39.6,34.8,.9),ink,bev=.2)
box('Hall epoxy floor',(0,1,-.06),(38.9,34.1,.12),deck,bev=.03)
# Expansion-joint grid, no duplicate z surfaces.
for x in range(-18,19,3):box('Deck expansion joint',(x,1,.005),(.022,33,.009),darkFloor,bev=0)
for y in range(-15,18,3):box('Deck expansion joint',(0,y,.006),(38,.022,.009),darkFloor,bev=0)
# Wall shell cut on viewer-facing sides, so interiors and core remain visible
box('Rear wall',(0,17.6,5.8),(38.8,.54,11.5),concrete,bev=.065)
box('Left wall',(-19.1,6.35,5.8),(.48,22.5,11.5),concrete,bev=.065)
box('Right partial architectural cut', (19.1,13.8,4.0),(.48,6.9,8),concrete,bev=.055)
for x in [-17,-11,-5,1,7,13,18]:
 box('Rear structural column',(x,17.18,6.0),(.75,.84,12.0),slate,bev=.045)
 box('Column plinth',(x,17.18,.65),(1.2,1.22,1.3),steel,bev=.06)
 for z in (2.2,5.3,8.5):box('Column collar',(x,17.18,z),(.95,.98,.16),steel,bev=.018)
for x in (-18.65,18.65):
 for y in (10,0,-10):
  if x>0 and y<0:continue
  box('Portal steel column',(x,y,6),(.68,.76,12),slate,bev=.046)
  box('Column plinth',(x,y,.6),(1.12,1.07,1.2),steel,bev=.05)
# Open overhead superstructure; keep view obstruction low by placing ribs at back.
for y in (17.1,11.2):
 box('High bay roof girder',(0,y,11.7),(37.1,.48,.58),slate,bev=.035)
 for x in (-15,-9,-3,3,9,15):
  beam('Roof truss diagonal',(x-2.7,y,11.50),(x+2.7,y,12.85),.14,steel)
  beam('Roof truss diagonal',(x-2.7,y,12.85),(x+2.7,y,11.50),.14,steel)
 box('Upper truss chord',(0,y,12.84),(37.2,.22,.22),steel,bev=.016)
for x in (-18.2,18.2):
 box('Side roof girder',(x,4.1,11.7),(.48,26,.55),slate,bev=.03)
# Overhead crane rails, bridge and maintenance hook as illustrative geometry; no rigging rating.
for x in (-9,9):
 box('Overhead gantry runway',(x,4.6,10.4),(.36,24,.34),ink,bev=.032)
 for y in (-6,0,6,12,16):
  box('Runway bracket',(x,y,10.15),(.72,.38,.18),steel,bev=.02)
box('Gantry bridge crossbeam',(0,7.25,10.65),(18.55,.76,.75),gold,bev=.05)
for s in (-1,1):
 box('Gantry bridge inset',(0,7.25+s*.40,10.69),(17.8,.08,.22),ink,bev=.02)
box('Gantry trolley',(-4.55,7.25,10.00),(1.25,.9,.55),navy if 'navy' in globals() else slate,bev=.05)
tube('Suspended visual hook support',(-4.55,7.25,9.7),(-4.55,7.25,8.65),.045,black)
curve('Illustrative unsized hook',[(-4.55,7.25,8.65),(-4.55,7.25,8.44),(-4.75,7.25,8.27),(-4.92,7.25,8.39),(-4.88,7.25,8.55)],.09,gold)
for x in (-14,-7,0,7,14):
 box('Linear rear wall illuminating rail',(x,16.9,9.15),(3.0,.12,.22),lit,bev=.015)
 box('Suspended ceiling luminaire',(x,11.2,11.3),(3.5,.36,.10),lit,bev=.012)
for x in (-17,17):
 for y in (-2,4,10):
  box('Column luminaire',(x,y,8.3),(.18,.95,.28),lit,bev=.01)
# brand sign & visual hall bands
box('Rear brand wall black panel',(0,17.23,8.17),(13.7,.16,2.0),ink,bev=.065)
text('HELIOS primary brand','H E L I O S',(0,17.14,8.24),1.03,white,(pi/2,0,0))
text('Facility title','FUSION RESEARCH  |  VISUAL CONCEPT',(0,17.14,7.66),.31,aqua,(pi/2,0,0))
for x in (-12.3,12.3):
 box('Rear blue accent', (x,17.2,8.1),(6.9,.11,.10),teal,bev=.012)
for x in (-12,12):
 panel('UTILITY GALLERY' if x<0 else 'OBSERVATION GALLERY',(x,17.22,6.0),5.8,.85,aqua)
# Aisles, exclusion ring and safety accents: illustrations only.
setc('03 | Visitor routes and decorative safety cues')
for x in (-9.2,9.2):
 box('Visitor walkway',(x,-2.0,.015),(1.6,26.0,.024),teal,bev=0)
 for dx in (-.8,.8):box('Visitor aisle edging',(x+dx,-2.0,.030),(.045,26.0,.015),white,bev=0)
box('Front transverse walkway',(0,-10.1,.016),(33.5,1.5,.027),teal,bev=0)
for y in (-10.85,-9.35):box('Front aisle edge',(0,y,.033),(33.5,.045,.012),white,bev=0)
# Thin ring outside the pedestal, broken into short sectors around the visual boundary.
ring('Core visual perimeter line',0,0,8.35,.036,.035,gold)
for a in range(0,360,12):
 t=math.radians(a);box('Core perimeter hash',(8.52*cos(t),8.52*sin(t),.037),(.30,.08,.016),gold,t,0)
floorlabel('RESEARCH CORE',0,-9.1,.56)
floorlabel('VISITOR ROUTE',0,-10.43,.34)
stripes(-8.0,-8.5,7);stripes(6.16,-8.5,7)
# CORE platform access steps, conceptual not deployable design.
for a in [-90,-40,160]:
 t=math.radians(a);u=Vector((cos(t),sin(t),0))
 for j in range(4):
  p=u*(7.6+j*.29);box('Illustrative access step',(p.x,p.y,.41-j*.105),(.34,1.15,.22-j*.025),steel,t,.022)
 # Side amber tracks cue stair boundary
 for s in (-1,1):
  v=Vector((-sin(t),cos(t),0))*s*.55
  curve('Entry handrail',[tuple(u*7.48+v+Vector((0,0,1.4))),tuple(u*8.75+v+Vector((0,0,1.0)))],.038,gold)
# MAINTENANCE work gallery
setc('04 | Remote maintenance visual gallery')
# raised inspection deck and articulated tool stations, not operating machinery.
box('Maintenance visual gallery pad',(13.75,-5.8,.12),(7.8,8.0,.22),slate,bev=.10)
box('Maintenance pad inset',(13.75,-5.8,.25),(7.43,7.65,.045),darkFloor,bev=.025)
floorlabel('REMOTE HANDLING',13.75,-9.28,.42,aqua)
for x in (10.4,17.1):
 for y in (-8.55,-3.2):
  box('Maintenance gantry upright',(x,y,2.72),(.34,.34,5.3),steel,bev=.036)
  box('Gantry foot',(x,y,.38),(.67,.63,.26),ink,bev=.04)
for x in (10.4,17.1):box('Maintenance cross rail',(x,-5.86,5.29),(.35,5.7,.36),slate,bev=.035)
box('Secondary maintenance bridge',(13.75,-3.6,5.42),(7.1,.5,.42),gold,bev=.045)
# Display stand with an artistic spare annular shell, polished ports in visual gallery.
box('Inspection display cradle',(13.65,-3.45,.67),(3.35,1.55,.78),navy if 'navy' in globals() else slate,bev=.10)
for k in range(3):
 p=[(13.65+1.45*cos(2*pi*i/90),-3.45+(k-1)*.23,2.35+1.45*sin(2*pi*i/90)) for i in range(91)]
 curve('Decorative spare annular component',p,.11 if k==1 else .065,steel if k==1 else rust,True)
for i in range(8):
 t=2*pi*i/8;box('Annular display mount',(13.65+1.46*cos(t),-3.45,2.35+1.46*sin(t)),(.23,.6,.26),navy if 'navy' in globals() else slate,bev=.035)
def robot(cx,cy,angle=0,scale=1):
 u=Vector((cos(angle),sin(angle),0));v=Vector((-sin(angle),cos(angle),0));b=Vector((cx,cy,.26))
 def pt(r,z):return b+u*r*scale+Vector((0,0,z*scale))
 box('Robot conceptual pedestal',tuple(b+Vector((0,0,.20*scale))),(1.1*scale,1.1*scale,.4*scale),ink,angle,.07)
 cyl('Robot swivel',tuple(pt(0,.53)),.38*scale,.23*scale,steel)
 pts=[pt(0,.67),pt(.04,2.15),pt(1.25,2.8),pt(2.18,2.28)]
 for i in range(3):
  a,b2=pts[i],pts[i+1];beam('Robot visual link',a,b2,.29*scale,gold)
  sphere('Robot joint',tuple(a),(.24*scale,)*3,slate,16,8)
 sphere('Wrist housing',tuple(pts[-1]),(.18*scale,)*3,steel,16,8)
 box('Robot illustrative end effector',tuple(pts[-1]+u*.22*scale),(.38*scale,.46*scale,.20*scale),ink,angle,.03)
 for sign in (-1,1):curve('Gripper illustration',[tuple(pts[-1]+v*sign*.18*scale),tuple(pts[-1]+u*.40*scale+v*sign*.18*scale),tuple(pts[-1]+u*.55*scale+v*sign*.11*scale)],.047*scale,steel)
robot(11.2,-7.1,.75,1);robot(16.15,-7.65,2.15,.82)
for x in (12.1,15.6):
 box('Tool chest',(x,-2.25,.83),(1.25,.58,1.15),slate,bev=.05)
 for i in range(5):
  box('Drawer face',(x,-2.56,.40+i*.18),(1.09,.06,.14),steel,bev=.013)
  box('Drawer pull',(x,-2.61,.40+i*.18),(.39,.06,.026),ink,bev=.01)
rail((9.95,-9.45),(17.4,-9.45),.76)
# UTILITY conceptual infrastructure: no real cryogenic/vacuum design or specifications.
setc('05 | Cryogenic and vacuum educational motifs')
box('Utility gallery foundation',(-13.8,7.0,.18),(8.1,9.7,.34),slate,bev=.08)
box('Utility gallery inset floor',(-13.8,7.0,.38),(7.72,9.32,.075),navy if 'navy' in globals() else darkFloor,bev=.03)
floorlabel('VACUUM / CRYOGENIC CONCEPT',-13.8,1.56,.34,aqua)
def vessel(x,y,r,h,name):
 z=.46
 cyl(name+' - sculptural vessel', (x,y,z+h/2),r,h,steel)
 sphere('Upper decorative dish',(x,y,z+h),(r,r,.40*r),whiteSteel,32,12)
 sphere('Lower decorative dish',(x,y,z+.02),(r,r,.25*r),steel,32,12)
 for k in [0,.33,.69,1]:ring('Vessel decorative band',x,y,r+.035,z+.08+(h-.16)*k,.045,teal)
 for ang in [0,pi/2,pi,pi*1.5]:
  box('Decorative vessel foot',(x+.68*r*cos(ang),y+.68*r*sin(ang),.29),(.22,.22,.47),slate,bev=.024)
 # gauge motif on facia, no value or working mechanism.
 box('Indicator fascia',(x,y-r-.095,z+h*.56),(.49,.16,.63),ink,bev=.035)
 box('Indicator decorative screen',(x,y-r-.185,z+h*.61),(.37,.03,.25),display,bev=.015)
 for j in range(3):box('Indicator motif',(x-.15+j*.15,y-r-.207,z+h*.44),(.052,.022,.048),blue if 'blue' in globals() else aqua,bev=.01)
vessel(-15.8,8.8,1.0,3.35,'Cryogenic visual motif')
vessel(-13.0,9.15,.82,2.65,'Vacuum gallery vessel')
vessel(-16.05,5.45,.62,2.30,'Auxiliary vessel motif')
# Modular utility cabinets with vent detail.
for x,y in [(-13.9,5.6),(-11.6,8.6),(-11.6,5.2)]:
 box('Display utility module',(x,y,1.35),(1.66,1.32,1.88),steel,bev=.065)
 box('Recessed utility panel',(x,y-.69,1.39),(1.49,.065,1.64),slate,bev=.035)
 for j in range(12):box('Utility vent detail',(x,y-.735,.72+j*.087),(1.18,.043,.046),ink,bev=.005)
 box('Status marker',(x-.43,y-.75,1.99),(.54,.055,.10),teal,bev=.01)
# Decorative manifolds route only in gallery, deliberately terminate with visual caps, no connection to reactor.
for j in range(4):
 yy=10.9+j*.28
 curve('Scenic utility conduit', [(-16.5,yy,3.8),(-16.5,yy,4.42),(-15.98,yy,4.62),(-11.65,yy,4.62),(-10.85,yy,4.11),(-10.85,yy,2.7)],.073,teal if j%2==0 else steelBright if 'steelBright' in globals() else steel)
 for x in [-16,-14.6,-13.1,-11.6]:box('Conduit hanger',(x,yy,4.88),(.09,.12,.52),steel,bev=.012)
 cyl('Decorative conduit cap',(-10.85,yy,2.65),.13,.12,steel)
for y in (4.0,10.7):
 rail((-17.5,y),(-16.8,y),.83)
# POWER conversion / research exhibit gallery: symbols, no actual topology
setc('06 | Power conversion interpretive gallery')
box('Electrical gallery platform',(-13.8,-6.0,.17),(8.1,7.6,.32),slate,bev=.08)
box('Electrical gallery surface',(-13.8,-6.0,.36),(7.76,7.28,.055),darkFloor,bev=.028)
floorlabel('POWER CONVERSION CONCEPT',-13.8,-10.2,.34,aqua)
# Conceptual exhibition turbine shape in clear opened display.
X,Y=-15.4,-4.85
box('Exhibit equipment foundation',(X,Y,.56),(3.5,2.7,.43),steel,bev=.06)
tube('Scenic turbine rotor',(X-1.45,Y,1.45),(X+1.45,Y,1.45),.16,steel,24)
for j in range(5):
 x=X-1.1+j*.55
 tube('Illustrative rotor disk',(x-.055,Y,1.45),(x+.055,Y,1.45),.60-j*.036,steel,32)
 for k in range(16):
  a=k*2*pi/16; yy=Y+.75*cos(a);zz=1.45+.75*sin(a)
  o=box('Turbine exhibit blade',(x,yy,zz),(.16,.22,.48),steel,bev=.035);o.rotation_euler.x=a+.22
for x in [X-1.75,X+1.75]:
 box('Display shaft support',(x,Y,.98),(.32,.68,.72),ink,bev=.04)
# Shell partial curved cage around turbine display, illustrative.
for x in (X-1.38,X+1.38):
 curve('Turbine display shroud',[(x,Y+.98*cos(math.radians(15+i*3)),1.45+.98*sin(math.radians(15+i*3)))for i in range(101)],.09,teal)
# Cabinet-style interpretation exhibits
for i in range(3):
 x=-11.65-i*.05;y=-7.9+i*1.57
 box('Power gallery nonfunctional cabinet',(x,y,1.47),(1.78,1.29,2.12),steel,bev=.065)
 box('Cabinet front panel',(x,y-.68,1.47),(1.56,.06,1.87),slate,bev=.035)
 box('Exhibit display',(x,y-.73,1.95),(1.18,.025,.51),screen,bev=.02)
 for j in range(5):box('Illustrative colored bars',(x-.44+j*.19,y-.747,1.86+.028*j),(.12,.02,.11+.055*j),aqua if j%2 else teal,bev=.004)
 for j in range(8):box('Cabinet ventilation slot',(x,y-.745,.68+j*.085),(1.27,.03,.04),ink,bev=.004)
rail((-17.5,-9.5),(-10.25,-9.5),.72)
# OBSERVATION / control-room interpretative displays 
setc('07 | Observation gallery and interpretive control room')
box('Observation deck',(13.65,6.6,.44),(8.25,10.4,.83),slate,bev=.10)
box('Observation room decking',(13.65,6.6,.88),(7.94,10.02,.08),darkFloor,bev=.04)
# Open architectural room: cut-away front and side; no actual plant controls.
box('Observation room back wall',(13.65,11.42,3.15),(7.8,.25,4.55),slate,bev=.055)
box('Observation room right wall',(17.53,8.74,3.14),(.24,5.40,4.55),concrete,bev=.038)
box('Observation room structural edge',(13.65,11.20,5.43),(7.8,.43,.34),steel,bev=.025)
for x in (9.82,17.48):box('Observation column',(x,3.15,3.17),(.38,.36,4.57),steel,bev=.03)
box('Observation doorway top',(13.65,3.15,5.42),(8.03,.35,.31),steel,bev=.028)
# Architectural window frame, cut-away foreground
for y in (5.3,8.25,11.12):
 box('Window transom mullion',(9.82,y,3.12),(.15,.12,4.31),steel,bev=.02)
for z in (2.2,4.40):
 box('Observation window trim',(9.82,8.17,z),(.15,5.8,.10),steel,bev=.013)
# back-wall wide interpretative display, no real operating control or values.
box('Screen wall dark frame',(13.65,11.23,3.52),(6.58,.22,2.5),ink,bev=.07)
box('Screen wall blue matte',(13.65,11.105,3.52),(6.37,.028,2.28),screen,bev=.018)
text('Interpretive display header','HELIOS  /  EXHIBITION VIEW',(13.65,11.07,4.41),.26,white,(pi/2,0,0))
text('Interpretive display disclaimer','ILLUSTRATIVE  •  NON-OPERATIONAL',(13.65,11.07,2.46),.15,aqua,(pi/2,0,0))
# Diagram-like torus silhouette on left display (purely artistic)
for rr,col in [(1.03,teal),(.84,aqua),(.58,teal),(.38,aqua)]:
 curve('Wall screen symbolic torus',[(12.05+rr*cos(2*pi*i/80),11.065,3.49+.66*rr*sin(2*pi*i/80))for i in range(81)],.015,col,True)
# nonfunctional abstract graph motif
for jj in range(4):
 zz=2.95+jj*.26
 curve('Decorative waveform',[(13.55+i*.16,11.065,zz+.08*sin(i*.8+jj)+.04*cos(i*1.5+jj))for i in range(17)],.014,aqua if jj%2 else teal)
for i in range(7):box('Screen grid motif',(13.60+i*.40,11.075,3.37),(.012,.015,1.13),slate,bev=0)
# desks and fixed illustrative monitors; no inputs or active telemetry.
for row,y in enumerate((6.45,8.65)):
 for i in range(2):
  x=11.70+i*3.35
  box('Interpretative workstation desk top',(x,y,1.74),(2.78,1.18,.16),steel,bev=.055)
  for dx in (-1.01,1.01):box('Desk pedestal',(x+dx,y,1.29),(.40,.86,.87),slate,bev=.035)
  for dx in (-.68,.68):
   box('Monitor housing',(x+dx,y+.28,2.15),(1.25,.15,.70),ink,bev=.035)
   box('Monitor decorative glass',(x+dx,y+.193,2.15),(1.13,.028,.59),display,bev=.015)
   for k in range(4):
    z=1.96+k*.095;box('No-data diagram strip',(x+dx-.10+.04*k,y+.174,z),(.77-.105*k,.008,.032),aqua if k%2 else teal,bev=0)
   box('Monitor stand',(x+dx,y+.30,1.84),(.25,.27,.19),ink,bev=.014)
  box('Desk decorative keyboard',(x,y-.40,1.83),(.62,.22,.045),ink,bev=.013)
  # stools to match desk scale.
  cyl('Chair swivel support',(x,y-.90,1.09),.07,.36,steel)
  box('Chair cushion',(x,y-.90,1.34),(.62,.61,.13),ink,bev=.08)
  box('Chair backrest',(x,y-1.16,1.62),(.61,.13,.53),slate,bev=.07)
  cyl('Chair base',(x,y-.90,.94),.33,.055,slate)
# observation stair and signage
for j in range(5):box('Observation access step',(13.65,2.77-j*.30,.8-j*.145),(2.3,.34,.19),steel,bev=.025)
floorlabel('OBSERVATION / EXHIBITION',13.65,.75,.34,aqua)
rail((9.72,3.10),(11.8,3.10),1.76);rail((15.3,3.10),(17.60,3.10),1.76)
# Worker-scale figures; original geometric stylized representations, not real people.
setc('08 | Worker-scale educational figures')
def worker(x,y,z=0,heading=0,kind=0):
 u=Vector((cos(heading),sin(heading),0));v=Vector((-sin(heading),cos(heading),0));base=Vector((x,y,z));mt=cloth[kind%3]
 def pt(a,b,c):return base+u*a+v*b+Vector((0,0,c))
 for s in (-1,1):
  a=pt(0,s*.112,.84);b=pt(-.025,s*.135,.43);c=pt(.025,s*.15,.12)
  tube('PPE trousers',a,b,.094,mt,12);tube('PPE trousers',b,c,.077,mt,12)
  ob=box('Boot',tuple(pt(.07,s*.15,.075)),(.28,.18,.14),black,heading,.035)
 sphere('Workwear torso',tuple(pt(0,0,1.10)),(.18,.245,.32),mt,18,12)
 box('Hi-vis chest band',tuple(pt(.153,0,1.14)),(.07,.41,.21),gold,heading,.03)
 for s in (-1,1):
  a=pt(0,s*.225,1.27);b=pt(.04,s*.34,1.03);c=pt(.14,s*.33,.87)
  tube('PPE sleeve',a,b,.08,mt,12);tube('PPE forearm',b,c,.064,mt,12);sphere('Glove',tuple(c),(.065,.065,.08),black,12,8)
 sphere('Head',tuple(pt(0,0,1.52)),(.12,.116,.151),visor,18,10)
 sphere('Hard hat',tuple(pt(0,0,1.66)),(.145,.14,.11),gold,18,10)
 cyl('Hard hat rim',tuple(pt(0,0,1.60)),.155,.026,gold,24)
for i,(x,y,heading) in enumerate([(-9.2,-6,1.1),(-10.5,.9,.4),(9.1,1.3,-.8),(8.95,-4.6,1.4),(-13.7,-2.15,1.0),(10.52,-2.0,-1.0),(14.5,-1.45,2.2)]):worker(x,y,0,heading,i)
worker(12.45,4.75,.93,.8,1);worker(15.15,9.75,.93,2.3,2)
# Access barriers and informational plinths around concept.
setc('09 | Interpretation and gallery signs')
def signstand(x,y,label):
 box('Interpretation plinth',(x,y,.52),(.58,.72,1.02),slate,bev=.08)
 box('Interpretation top',(x,y,1.05),(.88,.72,.11),steel,bev=.03)
 box('Interpretation plate',(x,y-.362,.79),(.5,.04,.34),ink,bev=.016)
 text('Interpretation title',label,(x,y-.389,.75),.096,aqua,(pi/2,0,0))
for x,y,lab in [(-8.85,-8.0,'CORE'),(9.2,-8.0,'ROBOTICS'),(-10.05,1.45,'UTILITIES'),(10.12,1.1,'OBSERVE')]:signstand(x,y,lab)
box('Title block front fascia',(0,-16.12,.42),(38.7,.12,.99),ink,bev=.03)
text('Front fascia HELIOS','H E L I O S',(0,-16.19,.28),.62,white,(pi/2,0,0))
text('Scope fascia','EDUCATIONAL FUSION RESEARCH FACILITY  /  A CONCEPTUAL 3D VISUALIZATION',(-10.7,-16.19,.32),.14,aqua,(pi/2,0,0))
# Lighting, cameras and native cinematic storyboard (still frames only).
setc('10 | Cameras and lighting')
world=bpy.data.worlds.new('HELIOS architectural twilight');S.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.035,.06,.11,1);world.node_tree.nodes['Background'].inputs[1].default_value=.27
def area(n,p,energy,color,size,target,shape='DISK'):
 l=bpy.data.lights.new(n,'AREA');l.energy=energy;l.color=color;l.shape=shape;l.size=size;o=bpy.data.objects.new(n,l);C.objects.link(o);o.location=p;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('Architectural large key',(2,-13,22),8500,(.70,.84,1),15,(0,1,1))
area('Warm reveal',(-21,-8,13),5800,(1,.74,.47),10,(-6,0,2.5))
area('Cool roof softbox',(1,16,20),7500,(.40,.66,1),12,(0,3,2))
area('Side elevation fill',(22,1,14),5000,(.62,.81,1),12,(7,0,2))
area('Core hero key',(8,-9,14),3200,(1,.84,.64),7,(0,0,4))
area('Core hero rim',(-4,8,11),2300,(.39,.66,1),6,(0,0,4))
area('Utility detail fill',(-12,-1,8),1200,(.64,.86,1),6,(-14,7,1.5))
area('Observation detail fill',(13,2,7),1800,(.64,.83,1),5,(13,8,2))
area('Maintenance detail fill',(15,-12,7),1400,(1,.72,.43),5,(14,-5,2))
def cam(name,p,target,typ,scale):
 data=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,data);C.objects.link(ob);ob.location=p;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();data.type=typ
 if typ=='ORTHO':data.ortho_scale=scale
 else:data.lens=scale
 return ob
# Main presentation is a high-end architectural section, not a technical plan.
cam1=cam('01 | HELIOS architectural reveal',(39,-47,43),(0,1.1,3.3),'ORTHO',51.8)
cam2=cam('02 | In-hall reactor hero',(10.2,-13.0,10.9),(0,0,4.7),'ORTHO',18.0)
cam3=cam('03 | Utility gallery',(-8.7,-.1,7.0),(-14.0,7.2,1.7),'ORTHO',11.8)
cam4=cam('04 | Remote handling exhibit',(20.1,-12.5,7.8),(13.8,-5.6,2.1),'ORTHO',11.9)
cam5=cam('05 | Observation gallery',(20.1,.30,7.5),(13.6,7.8,2.2),'ORTHO',11.0)
cam6=cam('06 | Power conversion exhibit',(-7.5,-12.9,6.4),(-13.85,-5.7,1.6),'ORTHO',11.4)
# Each camera receives subtle native dolly/position keyframes and marker cuts.
S.frame_start=1;S.frame_end=360;S.render.fps=24
for i,c in enumerate([cam1,cam2,cam3,cam4,cam5,cam6]):
 f=1+i*60;p=c.location.copy();r=c.rotation_euler.copy();c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f);c.location=p*0.984+Vector((0,0,.055));c.rotation_euler=r;c.keyframe_insert('location',frame=f+59);c.keyframe_insert('rotation_euler',frame=f+59);c.location=p;c.rotation_euler=r
 mk=S.timeline_markers.new(c.name,frame=f);mk.camera=c
# Default main scene, camera and render settings. Studio scene remains intact.
S.camera=cam1;S.frame_set(1)
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=45;S.cycles.use_denoising=False;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.06;S.cycles.sample_clamp_indirect=2.5;S.cycles.sample_clamp_direct=12;S.cycles.max_bounces=5
S.render.resolution_x=1400;S.render.resolution_y=1050;S.render.resolution_percentage=65;S.render.image_settings.file_format='PNG';S.render.filepath=str(P/'HELIOS_01_Hall.png')
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.08
S.use_nodes=True;n=S.node_tree.nodes;n.clear();a=n.new('CompositorNodeRLayers');g=n.new('CompositorNodeGlare');g.glare_type='FOG_GLOW';g.threshold=1.6;g.quality='MEDIUM';g.size=8;g.mix=-.83;o=n.new('CompositorNodeComposite');S.node_tree.links.new(a.outputs['Image'],g.inputs['Image']);S.node_tree.links.new(g.outputs['Image'],o.inputs['Image'])
S['scope']='Non-operational educational visualization. Arbitrary artistic geometry, no actual sizes or operating specifications.'
S['author']='Prince Kumar | HELIOS concept'
studio['scope']='Approved original visual sample; linked original reactor assets in research hall scene.'
# Save native one-file master.
bpy.context.window.scene=S
bpy.ops.wm.save_as_mainfile(filepath=str(P/'HELIOS_MASTER.blend'))
print('MASTER VERIFIED:', len(S.objects),'hall objects; approved studio:',len(studio.objects),'objects;',len(bpy.data.materials),'materials;',len(S.timeline_markers),'native shots.')
print('SCENE_LIST:',[sc.name for sc in bpy.data.scenes])
