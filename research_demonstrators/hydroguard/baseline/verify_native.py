import bpy,json,pathlib
P=pathlib.Path(__file__).resolve().parent;S=bpy.context.scene
check={}
check['native_scene']=S.name.startswith('HYDROGUARD')
check['camera']=bool(S.camera)
check['144_terrain_cells']=sum(o.name.startswith('Terrain cell ') for o in S.objects)==144
check['depth_overlays']=sum(o.name.startswith('Flood depth | ') for o in S.objects)>0
check['road_markers']=sum(o.name.startswith('Closed road marker') for o in S.objects)==2*S['closed_road_cells']
check['native_model_properties']=S['test_pass_count']==16 and S['rain_mm_h']==100 and S['blocked']==1 and S['route_threshold_m']==.15
check['correct_mass_residual']=abs(S['mass_residual_m3'])<1e-7
check['no_external_libraries']=len(bpy.data.libraries)==0
check['no_external_images']=not any(i.source=='FILE' and i.filepath and not i.packed_file for i in bpy.data.images)
check['render_exists']=(P/'HYDROGUARD_render.png').stat().st_size>0
out={'blender_version':bpy.app.version_string,'objects':len(S.objects),'materials':len(bpy.data.materials),'checks':check,'passed':sum(check.values()),'total':len(check)}
(P/'native_verification.json').write_text(json.dumps(out,indent=2));print(out);assert all(check.values())
