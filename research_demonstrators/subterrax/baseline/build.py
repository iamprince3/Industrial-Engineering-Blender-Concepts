"""SUBTERRAX: synthetic utility centerline clearance and uncertainty demonstrator."""
from pathlib import Path
import sys,math,json,csv
import numpy as np
import bpy
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from visual import *
EPS=1e-12
def closest(a,b,c,d):
    # Ericson-style finite segment closest points, including degenerate endpoints.
    a,b,c,d=map(lambda x:np.array(x,dtype=float),(a,b,c,d))
    u=b-a;v=d-c;r=a-c
    aa=float(u@u);ee=float(v@v);f=float(v@r)
    if aa<=EPS and ee<=EPS:s=t=0.
    elif aa<=EPS:s=0.;t=float(np.clip(f/ee,0,1))
    else:
        cc=float(u@r)
        if ee<=EPS:t=0.;s=float(np.clip(-cc/aa,0,1))
        else:
            bb=float(u@v);den=aa*ee-bb*bb
            s=float(np.clip((bb*f-cc*ee)/den,0,1)) if den>EPS else 0.
            t=(bb*s+f)/ee
            if t<0:t=0.;s=float(np.clip(-cc/aa,0,1))
            elif t>1:t=1.;s=float(np.clip((bb-cc)/aa,0,1))
    p=a+s*u;q=c+t*v
    return float(np.linalg.norm(p-q)),p,q
def cle(a,b,r,c,d,s):return closest(a,b,c,d)[0]-r-s
tests=[]
def check(name,p,criterion=None):
    tests.append({'test':name,'pass':bool(p),'criterion':criterion});assert p,name
def near(v,e):return abs(v-e)<1e-9
check('perpendicular crossing',near(closest((-1,0,0),(1,0,0),(0,-1,0),(0,1,0))[0],0.))
check('parallel spacing',near(closest((0,0,0),(3,0,0),(0,2,0),(3,2,0))[0],2.))
check('finite endpoint spacing',near(closest((0,0,0),(1,0,0),(2,0,0),(3,0,0))[0],1.))
check('point segment degeneracy',near(closest((0,1,0),(0,1,0),(-1,0,0),(1,0,0))[0],1.))
check('two degenerate points',near(closest((1,2,3),(1,2,3),(1,2,5),(1,2,5))[0],2.))
check('3D skew crossing projection',near(closest((-1,0,0),(1,0,0),(0,-1,3),(0,1,3))[0],3.))
check('cylinder surface clearance',near(cle((0,0,0),(3,0,0),.5,(0,2,0),(3,2,0),.25),1.25))
check('known overlap negative',near(cle((0,0,0),(3,0,0),.8,(0,1,0),(3,1,0),.6),-.4))
check('exact touching at zero',near(cle((0,0,0),(3,0,0),.5,(0,1,0),(3,1,0),.5),0.))
# deterministic random symmetry and rigid translation fixtures
rng=np.random.default_rng(27)
for _ in range(24):
    pts=rng.normal(size=(4,3));delta=rng.normal(size=3)
    d=closest(*pts)[0]
    assert near(d,closest(pts[2],pts[3],pts[0],pts[1])[0])
    assert near(d,closest(*(pts+delta))[0])
check('24 symmetry fixtures',True)
check('24 translation fixtures',True)
# Synthetic routes deliberately chosen, no mapped locations.
# District 40m x 24m. z=0 is surface; utility depths visualized below.
route_specs=[]
for i,y in enumerate([-9,-3,3,9]):
    route_specs.append((f'WATER-{i+1:02d}','Water',(-18,y,-2.8),(18,y,-2.8),.34,.12))
for i,x in enumerate([-14,-7,0,7,14]):
    route_specs.append((f'POWER-{i+1:02d}','Electric', (x,-11,-1.30),(x,11,-1.30),.19,.10))
for i,y in enumerate([-7,0,7]):
    route_specs.append((f'SEWER-{i+1:02d}','Sewer',(-18,y,-4.4),(18,y,-4.4),.49,.16))
for i,x in enumerate([-17,-10,4,11,17]):
    route_specs.append((f'FIBER-{i+1:02d}','Fiber',(x,-11,-.70),(x,11,-.70),.10,.08))
for i in range(21):
    x=-17.5+i*1.65;typ=['Water','Electric','Sewer','Fiber'][i%4]
    z={'Water':-2.8,'Electric':-1.3,'Sewer':-4.4,'Fiber':-.7}[typ]
    radius={'Water':.21,'Electric':.12,'Sewer':.29,'Fiber':.08}[typ]
    route_specs.append((f'FEEDER-{i+1:02d}',typ,(x,11.8,z),(x+.3,17.6,z+.12),radius,.09))
paths={}; segments=[]
for route,typ,a,b,r,sigma in route_specs:
    a=np.array(a,dtype=float);b=np.array(b,dtype=float)
    if route.startswith('FEEDER-'):
        pts=[a,a+np.array([0,1.1,0]),a+np.array([.3,2.1,.12]),a+np.array([.3,3.4,.12]),b]
        nsplit=2
    else:pts=[a,b];nsplit=25
    paths[route]=pts;j=0
    for aa,bb in zip(pts[:-1],pts[1:]):
        for k in range(nsplit):
            j+=1
            segments.append({'id':f'{route}-{j:02d}','route':route,'type':typ,'a':aa+(bb-aa)*k/nsplit,'b':aa+(bb-aa)*(k+1)/nsplit,'radius':r,'sigma':sigma})
exc=[
 {'id':'E01','a':np.array([-11.,-10.,-2.8]),'b':np.array([-11.,10.,-2.8]),'radius':.55},
 {'id':'E02','a':np.array([-16.,-5.,-1.30]),'b':np.array([16.,-5.,-1.30]),'radius':.36},
 {'id':'E03','a':np.array([-18.,11.,-5.9]),'b':np.array([18.,11.,-5.9]),'radius':.28},
 {'id':'E04','a':np.array([3.43,-10.,-.9]),'b':np.array([3.43,10.,-.9]),'radius':.48},
 {'id':'E05','a':np.array([-18.,15.2,-1.18]),'b':np.array([18.,15.2,-1.18]),'radius':.23},
 {'id':'E06','a':np.array([-18.,-8.,-7.3]),'b':np.array([18.,-8.,-7.3]),'radius':.35}]
rows=[];summary={}; clash_locations=[]
for e in exc:
    own=[]
    for t in segments:
        d,p,q=closest(t['a'],t['b'],e['a'],e['b']);c=d-t['radius']-e['radius']
        row={'excavation':e['id'],'segment':t['id'],'route':t['route'],'type':t['type'],'centerline_distance_m':d,'surface_clearance_m':c,'nominal_overlap':bool(c<0)}
        own.append(row);rows.append(row)
        if c<0:clash_locations.append((e['id'],t['route'],(p+q)*.5,c))
    summary[e['id']]={'minimum_clearance_m':min(r['surface_clearance_m'] for r in own),'overlapping_segments':sum(r['nominal_overlap'] for r in own),'overlapping_routes':len(set(r['route'] for r in own if r['nominal_overlap']))}
check('E01 crosses four nominal water routes',summary['E01']['overlapping_routes']==4)
check('E02 crosses five nominal electrical routes',sum(1 for k in set(x['route'] for x in rows if x['excavation']=='E02' and x['nominal_overlap'] and x['type']=='Electric'))==5)
check('E03 separated from all utilities',summary['E03']['overlapping_segments']==0)
check('all pair count',len(rows)==len(segments)*len(exc))
truth={'E01':{f'WATER-{i:02d}' for i in range(1,5)},'E02':{f'POWER-{i:02d}' for i in range(1,6)},'E03':set(),'E04':set(),'E05':{f'FEEDER-{i:02d}' for i in [2,6,10,14,18]},'E06':set()}
pred={(r['excavation'],r['route']) for r in rows if r['nominal_overlap']}
known={(eid,route) for eid,rr in truth.items() for route in rr}
tp=len(pred&known);fp=len(pred-known);fn=len(known-pred);tn=len(exc)*len(route_specs)-tp-fp-fn
check('expanded segments >=500',len(segments)>=500)
check('independent synthetic orthogonal route pairs',pred==known)
ground_truth={'tp':tp,'fp':fp,'fn':fn,'tn':tn,'precision':tp/max(tp+fp,1),'recall':tp/max(tp+fn,1),'expected_pairs':sorted(known),'scope':'hand-constructed synthetic fixture only'}
# uncertainty on selected close pass E04: consistent translation per route per draw.
# Radius and excavation exact, sigma supplied synthetic independent axes; compute any clash over full district
def trial_prob(seed,n):
    gen=np.random.default_rng(seed);e=exc[3]; hits=0;perroute={}
    for _ in range(n):
        overlap=False
        for route,typ,a,b,r,sigma in route_specs:
            sh=gen.normal(0,sigma,size=3);pts=paths[route];cl=min(cle(aa+sh,bb+sh,r,e['a'],e['b'],e['radius']) for aa,bb in zip(pts[:-1],pts[1:]))
            if cl<0:
                overlap=True;perroute[route]=perroute.get(route,0)+1
        hits+=overlap
    return hits,perroute
hits,route_hits=trial_prob(20261227,1000);hits2,route2=trial_prob(20261227,1000)
check('Monte Carlo deterministic same seed',hits==hits2 and route_hits==route2)
check('Monte Carlo probability bounds and useful nontrivial near-pass',0<hits<1000)
summary['E04']['uncertainty_draws']=1000
summary['E04']['probability_any_overlap']=hits/1000
summary['E04']['binomial_sampling_SE']=math.sqrt((hits/1000)*(1-hits/1000)/1000)
summary['E04']['route_hit_counts']=route_hits
with (P/'metrics.json').open('w') as f:json.dump({'scope':'synthetic geometry only','segments':len(segments),'routes':len(route_specs),'excavation_routes':len(exc),'pairwise_clearance_evaluations':len(rows),'scenario_summary':summary,'tests':tests,'ground_truth':ground_truth,'model_notes':'Finite centerline segments with swept-radius capsules, not exact excavation rectangular trench. Independent Gaussian route translation, one offset per route per draw. Parameters illustrative.'},f,indent=2)
with (P/'clearance.csv').open('w',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
with (P/'utility_geometry.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['segment','route','type','ax_m','ay_m','az_m','bx_m','by_m','bz_m','radius_m','synthetic_sigma_m'])
    for t in segments:wr.writerow([t['id'],t['route'],t['type'],*t['a'],*t['b'],t['radius'],t['sigma']])
print('SUBTERRAX TESTS',len(tests),json.dumps(summary),flush=True)
# Native original geometry with cutaway strata and selected excavation E01/E02/E04.
s=reset();basalt=mat('Basalt plinth',(.10,.15,.20)); earth=mat('Clay stratum',(.32,.20,.11));sand=mat('Sand stratum',(.66,.47,.28));rock=mat('Slate stratum',(.21,.26,.32));asphalt=mat('Asphalt',(.19,.23,.28));slab=mat('Concrete edge',(.68,.72,.73));white=mat('Warm white',(.93,.95,.98));muted=mat('Slate caption',(.56,.66,.78)); roadline=mat('Road white',(.83,.85,.78));red=mat('Clash amber red',(.90,.24,.14));gold=mat('Proposed excavations',(.94,.72,.16));cyan=mat('Water teal',(.13,.66,.82));orange=mat('Power orange',(.93,.48,.12));sewer=mat('Sewer olive',(.40,.65,.36));fiber=mat('Fiber violet',(.62,.34,.84));building=mat('Architectural cream',(.78,.80,.81));roof=mat('Roof slate',(.26,.37,.48));roadlight=mat('Street detail',(.50,.63,.70));clear=mat('Clear alternative',(.35,.75,.75))
colors={'Water':cyan,'Electric':orange,'Sewer':sewer,'Fiber':fiber}
# Four metre wall segments form an open top front cutaway; utility depths visually exaggerated by 1.35.
def vv(x):return (x[0],x[1],x[2]*1.35)
box('Presentation plinth',(0,3,-8.85),(43,33,.7),basalt,.24)
box('Bedrock',(0,3,-8.30),(40,30,.55),rock,.03)
# rear and side small retaining pieces keep all utility routes visible through a clear cutaway
for z,m in [(-7,rock),(-4.8,earth),(-2.5,sand)]:
    box('Exposed rear geological stratum',(0,18.1,z),(40,.30,2.2),m,.02)
    box('Left geological strata',(-19.8,3,z),(.27,30,2.2),m,.02)
    box('Right geological strata',(19.8,3,z),(.27,30,2.2),m,.02)
# rear surface roadway strip only; subterranean viewing window open
box('Rear street deck',(0,17.2,-.15),(40,2.1,.30),asphalt,.05)
for x in range(-17,18,5):box('Road marking',(x,17.2,.012),(2.2,.12,.022),roadline,.005)
for x in [-16,-8,8,16]:
    box('Rear sidewalk building footprint',(x,18.8,.04),(4.8,2.3,.12),slab,.01)
    h=1.6+(x%3)*.4
    box('Synthetic building mass',(x,18.8,h/2+.08),(4.2,2.0,h),building,.07)
    box('Roof',(x,18.8,h+.16),(4.5,2.2,.15),roof,.03)
    for xx in [x-1.2,x,x+1.2]:
        box('Glazing',(xx,17.78,.85),(.63,.03,.62),roadlight,.018)
for route,typ,a,b,r,sigma in route_specs:
    if route.startswith('FEEDER-'):
        tube(route,[vv(q) for q in paths[route]],r,colors[typ])
        for pt in paths[route][1:3]:
            cylinder(route+' collar',vv(pt-np.array([0,.07,0])),vv(pt+np.array([0,.07,0])),r*1.18,slab,20)
    else:
        cylinder(route,vv(a),vv(b),r,colors[typ],32)
        for frac in [.25,.5,.75]:
            pt=np.array(a)+(np.array(b)-np.array(a))*frac;axis=(np.array(b)-np.array(a));axis=axis/np.linalg.norm(axis)
            cylinder(route+' joint',vv(pt-axis*.07),vv(pt+axis*.07),r*1.14,slab,20)
# excavation centerlines shown as dashed cylinders with endpoints, labels plus red clash pins
for e in exc:
    a=e['a'];b=e['b'];v=b-a;length=np.linalg.norm(v)
    color=clear if summary[e['id']]['overlapping_routes']==0 else gold
    for n in range(int(length//1.6)+1):
        t=n*1.6/length
        if t>=1:break
        t2=min(1,t+.58/length)
        cylinder(e['id']+' proposed swept axis',vv(a+v*t),vv(a+v*t2),.13,color,16)
    for end in [a,b]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.24,location=vv(end))
        assign(bpy.context.object,color)
    # label on front/rear edge
    label(e['id']+' name',e['id'],vv(a)+np.array([0,-.3,.5]),.46,color,rotation=(math.pi/2,0,0))
# mark one clash per route/exc pair rather than duplicate joints
seen=set()
for eid,route,pt,cval in clash_locations:
    if (eid,route) in seen:continue
    seen.add((eid,route));p=vv(pt)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.30,location=p)
    o=bpy.context.object;o.name=f'OVERLAP {eid} | {route} {cval:.3f} m';assign(o,red)
    cylinder('Clash flag',(p[0],p[1],p[2]),(p[0],p[1],p[2]+.75),.045,red,12)
    box('Clash flag tab',(p[0]+.19,p[1],p[2]+.75),(.41,.10,.22),red,.025)
# native depth scale on right-front
for i,z in enumerate([0,-1.3,-2.8,-4.4,-5.9]):
    p=(19,-12,z*1.35);box('Depth tick',(p[0],p[1],p[2]),(.5,.2,.07),white,.01)
    label('Depth annotation',f'{z:g} m',(18.3,-12.12,z*1.35),.30,white,rotation=(math.pi/2,0,0))
c=cam('Underground cutaway',(31,-48,34),(0,3,-3),69)
camera_label(c,'Header','SUBTERRAX',-17.4,16.5,-15,1.45,white)
camera_label(c,'Subheader','SYNTHETIC UTILITY CONFLICT ANALYSIS',10.3,16.45,-15,.78,muted)
# Legend: colored text in camera-space
for x,typ,col in [(-18,'WATER',cyan),(-9,'ELECTRIC',orange),(0,'SEWER',sewer),(9,'FIBER',fiber),(18,'CLASH',red)]:
    camera_label(c,'Legend '+typ,typ,x,-12.9,-15,.82,col)
camera_label(c,'Data',f'{len(segments)} SEGMENTS   /   {len(rows)} CLEARANCE CHECKS   /   {len(tests)} TESTS PASSED',0,-14.5,-15,.72,white)
camera_label(c,'Data note',f'E04 uncertainty experiment: {hits}/1000 overlap draws (synthetic)   |   Vertical depth ×1.35',0,-15.85,-15,.62,muted)
camera_label(c,'Scope note','Illustrative district. No survey data or excavation authorization.',0,-16.92,-15,.61,muted)
s['scope']='Synthetic geometry and clearance model; no surveyed utilities';s['tests']=len(tests)
setup(s,P/'SUBTERRAX_preview.png')
bpy.ops.wm.save_as_mainfile(filepath=str(P/'SUBTERRAX.blend'))
print('NATIVE',len(s.objects),'objects',flush=True)
