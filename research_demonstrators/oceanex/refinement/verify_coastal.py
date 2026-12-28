"""Fresh native V3 reopen verification. No rendering or source changes."""
import bpy,csv,math,json,hashlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT=Path(__file__).resolve().parent
O=ROOT/'original';D=ROOT/'final'
s=bpy.context.scene;checks={}
def chk(n,x):checks[n]=bool(x)
old=json.loads((D/'previous_object_names.json').read_text());orig=json.loads((O/'baseline_object_names.json').read_text())
chk('all_899_premium_objects_preserved',len(old)==899 and set(old).issubset(set(o.name for o in s.objects)))
chk('all_353_baseline_objects_preserved',len(orig)==353 and set(orig).issubset(set(o.name for o in s.objects)))
chk('source_blend_exact',hashlib.sha256((O/'OCEANEX_PREMIUM.blend').read_bytes()).hexdigest()=='ee1124cb3d5a55f15fab87d9a82c8f56dd0e116a22e0f17266175cda279099da')
chk('frame_rate_24',s.render.fps==24);chk('replay_40s',(s.frame_end-s.frame_start)/24==40);chk('720p',s.render.resolution_x==1280 and s.render.resolution_y==720)
chk('64_panels',sum(o.name.startswith('PV laminate') for o in s.objects)==64)
chk('3_columns',sum(o.name.startswith('Flotation column') for o in s.objects)==3)
chk('3_blades',sum(o.name in ['Blade 1','Blade 2','Blade 3'] for o in s.objects)==3)
chk('no_linked_libraries',len(bpy.data.libraries)==0);chk('no_external_images',not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images))
water=bpy.data.objects['Synthetic ocean surface'];plat=bpy.data.objects['Synthetic heave / pitch root'];rotor=bpy.data.objects['Blade rotor 10 RPM'];boat=bpy.data.objects['Illustrative service vessel bob']
chk('41_ocean_animated_keys',len(water.data.shape_keys.key_blocks)==42)
chk('display_wave_modifier_count',sum(m.name.startswith('V3 |') and m.type=='DISPLACE' for m in water.modifiers)==2)
def sig():
 out={}
 for datablock in [plat,rotor,boat,water.data.shape_keys]:
    a=datablock.animation_data
    if not a or not a.action:return {}
    f=[[c.data_path,c.array_index,[[float(k.co.x),float(k.co.y),k.interpolation] for k in c.keyframe_points]] for c in a.action.fcurves]
    out[datablock.name]=hashlib.sha256(json.dumps(f,sort_keys=True).encode()).hexdigest()
 return out
stored=json.loads((D/'animation_before_after_sha256.json').read_text())
chk('all_original_primary_curve_fingerprints_match',stored['equal'] and sig()==stored['before'])
rows=list(csv.DictReader((O/'baseline/reference_timeseries.csv').open()))
errs=[]
for r in rows[::10]:
    s.frame_set(round(float(r['t_s'])*24)+1)
    errs.append((abs(plat.location.z-float(r['heave_m'])),abs(plat.rotation_euler.y-float(r['pitch_rad']))))
maxz=max(x[0] for x in errs);maxp=max(x[1] for x in errs)
chk('161_native_replay_points',len(errs)==161)
chk('native_heave_match',maxz<1e-6);chk('native_pitch_match',maxp<1e-6)
s.frame_set(1);a=rotor.rotation_euler.y;s.frame_set(961);b=rotor.rotation_euler.y
chk('10rpm_rotor',abs((b-a)-2*math.pi*10/60*40)<1e-4)
qa=json.loads((O/'baseline/rebuild_numeric_summary.json').read_text())
chk('constructed_static_balance',abs(qa['constructed_buoyancy_residual_N'])<1e-6)
for label in ['calm','reference','rough']:
    q=qa[label];chk(label+'_1601_rows',q['samples']==1601);chk(label+'_energy_balance',q['energy_residual_pct']<.01);chk(label+'_heave_refinement',q['step_halved_heave_max_diff_m']<1e-5);chk(label+'_pitch_refinement',q['step_halved_pitch_max_diff_rad']<1e-5)
for frame in [1,191,961]:
    s.frame_set(frame);bpy.context.view_layer.update();center=rotor.matrix_world.translation
    for n in ['Blade 1','Blade 2','Blade 3']:
        o=bpy.data.objects[n];dist=[(o.matrix_world@v.co-center).length for v in o.data.vertices]
        chk(f'{n}_attachment_{frame}',min(dist)<1.2 and 16.8<max(dist)<17.3)
new=[o for o in s.objects if o.name not in old]
meshnew=[o for o in new if o.type=='MESH']
chk('new_objects_nonempty',len(new)>100)
chk('materials_all_new_meshes',all(o.data.materials for o in meshnew))
chk('finite_new_mesh_vertices',all(math.isfinite(v) for o in meshnew for q in o.data.vertices for v in q.co))
chk('parented_new_meshes_to_existing_platform_or_boat',all(o.parent in [plat,boat] for o in meshnew))
chk('deck_detail_PV_edges_256',sum(o.name.startswith('Premium PV ') for o in s.objects)==256)
chk('all_four_prior_cameras_preserved',sum(o.name.startswith('Premium ') and o.type=='CAMERA' for o in s.objects)==4)
chk('two_new_cameras',sum(o.name.startswith('V3 |') and o.type=='CAMERA' for o in s.objects)==2)
chk('original_overview_active',s.camera.name=='Overview')
chk('sea_native_two_bump_nodes',sum(n.type=='BUMP' for n in bpy.data.materials['Ocean spectral proxy'].node_tree.nodes)>=2)
chk('PV_native_cell_shader',any(n.type=='MIX_RGB' for n in bpy.data.materials['PV laminate'].node_tree.nodes))
chk('horizon_skirt_retained',bpy.data.objects['Far-sea horizon skirt'].type=='MESH')
s.frame_set(1);z0=boat.location.z;s.frame_set(25);z1=boat.location.z
chk('boat_prescribed_motion_nonzero',abs(z1-z0)>.01)
chk('boat_geometry_parented',sum(o.parent==boat and o.type=='MESH' for o in s.objects)>=25)
def bound(cam,objs,frames):
 q=[]
 for f in frames:
    s.frame_set(f);bpy.context.view_layer.update();q.extend(world_to_camera_view(s,cam,o.matrix_world@Vector(v)) for o in objs for v in o.bound_box)
 return [min(v.x for v in q),max(v.x for v in q),min(v.y for v in q),max(v.y for v in q)]
full=[o for o in s.objects if o.type=='MESH' and o.name not in ('Synthetic ocean surface','Far-sea horizon skirt')];focus=[o for o in s.objects if o.name in ('Working deck','Crew transfer sculpted hull','Service module enclosure','Flotation column 1','Flotation column 2','Flotation column 3') or o.name.startswith('PV laminate ')]
bounds={}
for camname,objects,frames in [('Overview',full,[191]),('Premium hero | low maritime three-quarter',full,[191]),('V3 | Coastal panorama',full,[1,191,481,721,961]),('V3 | Deck & crew vessel',focus,[191])]:
 q=bound(bpy.data.objects[camname],objects,frames);bounds[camname]=q
 chk(camname+'_projection_fit',q[0]>=0 and q[1]<=1 and q[2]>=0 and q[3]<=1)
s.frame_set(191)
result={'checks':checks,'passed':sum(checks.values()),'total':len(checks),'objects':len(s.objects),'old_objects':len(old),'new_objects':len(new),'native_samples':len(errs),'max_heave_error_m':maxz,'max_pitch_error_rad':maxp,'rotor_delta_rad':b-a,'camera_bounds':bounds,'visual_scope':'Synthetic visualization, no marine dynamic/physical/electrical validation.'}
(D/'native_v3_verification.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
if not all(checks.values()):raise RuntimeError('V3 native reopen failed')
