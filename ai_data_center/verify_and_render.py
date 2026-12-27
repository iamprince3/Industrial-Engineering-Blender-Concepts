import bpy,math,json,sys,hashlib
from pathlib import Path
from mathutils import Vector
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--folder',default='.')
parser.add_argument('--scene',default='all');parser.add_argument('--threads',type=int,default=3);args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
P=Path(args.folder).resolve()
KEYS=['ai_data_center','wafer_fab','offshore_hvdc','pumped_hydro','electric_container_port'] if args.scene=='all' else [args.scene]
EXPECTED={
 'wafer_fab':{'sealed wafer pod':10,'Overhead transport trolley':1,'Process chamber':4},
 'offshore_hvdc':{'rotor axis':6,'Converter transformer tank':2,'Generic modular valve level':32},
 'ai_data_center':{' server tray':208,'CDU skid base':2,'Axial fan rotor':8,'Plate exchanger end frame':4,'Technology cooling loop overhead':4},
 'pumped_hydro':{'Upper reservoir water':1,'Lower water basin':1,'Motor-generator enclosure':2,'Illustrative flow direction marker':1},
 'electric_container_port':{'STS traversing trolley':2,'Battery AGV ':3,'AGV DC charger shell':3,'Shore power connecting station shell':2}}
# exact prefix is not always enough: Blender gives numerical suffixes and components may share prefixes.
for key in KEYS:
    bpy.ops.wm.open_mainfile(filepath=str(P/(key+'.blend')));s=bpy.context.scene
    report=json.loads((P/(key+'_validation.json')).read_text());checks=[]
    def record(n,ok,observed):checks.append({'check':n,'status':'PASS' if ok else 'FAIL','observed':observed})
    record('Native independent reopen',s.get('Scene ID')==key, s.name)
    record('No external linked .blend libraries',len(bpy.data.libraries)==0,len(bpy.data.libraries))
    file_images=[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
    record('No unpacked external image references',not file_images,file_images)
    record('Finite transforms / native mesh coordinates',all(all(math.isfinite(t) for t in tuple(o.location)+tuple(o.rotation_euler)+tuple(o.scale)) and (o.type!='MESH' or all(all(math.isfinite(c) for c in v.co) for v in o.data.vertices)) for o in s.objects),'all objects/vertices')
    record('Nonempty native meshes',all(len(o.data.vertices)>0 and len(o.data.polygons)>0 for o in s.objects if o.type=='MESH'),sum(o.type=='MESH' for o in s.objects))
    record('All native meshes assigned material',all(len(o.data.materials)>0 for o in s.objects if o.type=='MESH'),'every mesh material slot')
    for n,want in EXPECTED[key].items():
      if n=='Battery AGV ':found=sum(o.type=='EMPTY' and o.name.startswith(n) for o in s.objects)
      else:found=sum(n in o.name for o in s.objects)
      record('Asset count: '+n,found==want,{'observed':found,'expected':want})
    # Frame-linked animation and independent motion sampling from the native saved data.
    animated=[o for o in s.objects if o.animation_data and o.animation_data.action]
    samples={}
    for f in (1,17,49,97,145,192):
       s.frame_set(f);bpy.context.view_layer.update()
       samples[f]={o.name:list(o.location)+list(o.rotation_euler) for o in animated}
    moving=[o.name for o in animated if any(any(abs(a-b)>1e-5 for a,b in zip(samples[1][o.name],samples[f][o.name])) for f in (17,49,97,145,192))]
    record('Animated native object transform changed at sampled frames',len(moving)==len(animated) and len(animated)>0,{'moving':moving,'native_action_nodes':len(animated)})
    s.frame_set(1);firstcam=s.camera.name;s.frame_set(97);secondcam=s.camera.name
    record('Frame camera bookmarks correctly switch',firstcam.startswith('01 Overview') and secondcam.startswith('02 Technical detail'),[firstcam,secondcam])
    report['native_reopen']='PASS' if checks[0]['status']=='PASS' else 'FAIL';report['verification']=checks;report['animation_sample_frames']=[1,17,49,97,145,192];report['motion_scope']='Sampled keyframed transforms only; not physical/collision/PLC/kinematic certification.'
    report['native_verification_passed']=sum(c['status']=='PASS' for c in checks);report['native_verification_total']=len(checks);report['renders']=[]
    print('QA',key,report['native_verification_passed'],len(checks),[c for c in checks if c['status']!='PASS'],flush=True)
    (P/(key+'_validation.json')).write_text(json.dumps(report,indent=2))
    if not all(c['status']=='PASS' for c in checks):continue
    s.cycles.use_denoising=False;s.cycles.samples=64;s.cycles.adaptive_threshold=.025;s.render.resolution_x=1440;s.render.resolution_y=892;s.render.threads_mode='FIXED';s.render.threads=args.threads;s.frame_set(1)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(P/(key+'.blend')),compress=True)
    for suffix,frame in [('overview',1),('detail',97)]:
       s.frame_set(frame);s.render.filepath=str(P/(key+'_'+suffix+'.png'));bpy.ops.render.render(write_still=True)
       report['renders'].append({'file':Path(s.render.filepath).name,'frame':frame,'camera':s.camera.name,'width':s.render.resolution_x,'height':s.render.resolution_y})
    report['blend_sha256']=hashlib.sha256((P/(key+'.blend')).read_bytes()).hexdigest();(P/(key+'_validation.json')).write_text(json.dumps(report,indent=2));print('FINAL_RENDER_DONE',key,flush=True)
