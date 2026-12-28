import bpy,json,pathlib
P=pathlib.Path(__file__).resolve().parent;S=bpy.context.scene
test={}
test['native_scene']=S.name.startswith('RECYCLON')
test['camera']=bool(S.camera)
test['three_robot_pedestals']=sum(o.name.startswith('Robot pedestal') for o in S.objects)==3
test['six_bins']=sum(o.name.startswith('Bin floor ') for o in S.objects)==6
test['fixture_size']=S['metadata_items']==2000
test['exact_result_count']=S['test_pass_count']==19 and S['stress_run_count']==18
o=next(x for x in S.objects if x.name.startswith('DATA-DRIVEN PICK DEMO'))
S.frame_set(1);a=tuple(o.location);S.frame_set(110);b=tuple(o.location)
test['native_keyframes_move']=bool(o.animation_data and o.animation_data.action) and a!=b
test['no_external_libraries']=len(bpy.data.libraries)==0
test['no_external_images']=not any(i.source=='FILE' and i.filepath and not i.packed_file for i in bpy.data.images)
test['render_exists']= (P/'RECYCLON_render.png').stat().st_size>0
out={'blender_version':bpy.app.version_string,'objects':len(S.objects),'materials':len(bpy.data.materials),'animation_actions':len(bpy.data.actions),'checks':test,'passed':sum(test.values()),'total':len(test)}
(P/'native_verification.json').write_text(json.dumps(out,indent=2));print(out);assert all(test.values())
