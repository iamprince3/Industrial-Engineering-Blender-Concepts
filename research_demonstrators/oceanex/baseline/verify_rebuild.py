import bpy, csv, math,json,os
from pathlib import Path
p=Path(__file__).resolve().parent
checks={}
def chk(n,v):checks[n]=bool(v)
s=bpy.context.scene
chk("frame_rate_24",s.render.fps==24)
chk("replay_40_seconds",(s.frame_end-s.frame_start)/24==40)
chk("720p",s.render.resolution_x==1280 and s.render.resolution_y==720)
chk("64_panels",sum(o.name.startswith('PV laminate') for o in s.objects)==64)
chk("3_columns",sum(o.name.startswith('Flotation column') for o in s.objects)==3)
chk("3_blades",sum(o.name in ['Blade 1','Blade 2','Blade 3'] for o in s.objects)==3)
chk("no_linked_libraries",len(bpy.data.libraries)==0)
chk("no_external_image",not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images))
water=bpy.data.objects['Synthetic ocean surface']
chk("41_animated_ocean_keys",len(water.data.shape_keys.key_blocks)==42)
o=bpy.data.objects['Synthetic heave / pitch root']; rotor=bpy.data.objects['Blade rotor 10 RPM']
rows=list(csv.DictReader(open(p/'reference_timeseries.csv')))
errs=[]
for r in rows[::10]:
    s.frame_set(round(float(r['t_s'])*24)+1)
    errs.append((abs(o.location.z-float(r['heave_m'])),abs(o.rotation_euler.y-float(r['pitch_rad']))))
maxz=max(x[0] for x in errs);maxp=max(x[1] for x in errs)
chk("native_heave_match",maxz<1e-6)
chk("native_pitch_match",maxp<1e-6)
s.frame_set(1);a=rotor.rotation_euler.y;s.frame_set(961);b=rotor.rotation_euler.y
chk("rotor_10rpm",abs((b-a)-2*math.pi*10/60*40)<1e-4)
qa=json.load(open(p/'rebuild_numeric_summary.json'))
chk("constructed_static_balance",abs(qa['constructed_buoyancy_residual_N'])<1e-6)
for name in ['calm','reference','rough']:
    r=qa[name]
    chk(name+'_1601_rows',r['samples']==1601)
    chk(name+'_energy_balance',r['energy_residual_pct']<.01)
    chk(name+'_heave_refinement',r['step_halved_heave_max_diff_m']<1e-5)
    chk(name+'_pitch_refinement',r['step_halved_pitch_max_diff_rad']<1e-5)
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
for frame in [1,191,961]:
    s.frame_set(frame);bpy.context.view_layer.update()
    center=rotor.matrix_world.translation
    for n in ['Blade 1','Blade 2','Blade 3']:
        blade=bpy.data.objects[n]
        distances=[(blade.matrix_world@v.co-center).length for v in blade.data.vertices]
        chk(f'{n}_attachment_{frame}',min(distances)<1.2 and 16.8<max(distances)<17.3)
s.frame_set(191);bpy.context.view_layer.update()
coords=[world_to_camera_view(s,s.camera,o.matrix_world@Vector(v)) for o in s.objects if o.type=='MESH' and o!=water for v in o.bound_box]
chk('frame191_full_model',min(v.x for v in coords)>0 and max(v.x for v in coords)<1 and min(v.y for v in coords)>0 and max(v.y for v in coords)<1)
out={'checks':checks,'passed':sum(checks.values()),'total':len(checks),'objects':len(s.objects),'native_samples':len(errs),'max_heave_diff_m':maxz,'max_pitch_diff_rad':maxp,'rotor_delta_rad':b-a}
json.dump(out,open(p/'rebuild_native_QA.json','w'),indent=2)
print(json.dumps(out,indent=2))
if not all(checks.values()):raise RuntimeError('QA failed')
