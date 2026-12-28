import bpy, json, pathlib
P=pathlib.Path(__file__).parent
S=bpy.data.scenes['01 | HELIOS - research hall'];T=bpy.data.scenes['02 | HELIOS - approved core cutaway']
assert bpy.context.scene==S and S.camera.name.startswith('01')
assert len(S.objects)>=1200 and len(T.objects)==426
assert len(bpy.data.libraries)==0
assert not [im.filepath for im in bpy.data.images if im.source=='FILE' and not im.packed_file]
cams=[m.camera for m in S.timeline_markers];frames=[m.frame for m in S.timeline_markers]
assert frames==[1,61,121,181,241,301] and len(set(cams))==6 and all(c.animation_data and c.animation_data.action for c in cams)
for f,c in zip(frames,cams):
 S.frame_set(f);assert S.camera==c
shared=set(T.objects)&set(S.objects)
assert len(shared)>400
cats=[c.name for c in S.collection.children]
assert len(cats)==10
S.frame_set(1)
d={'blender_version':bpy.app.version_string,'file':'HELIOS_MASTER.blend','scope':'Original conceptual educational visualization only. No operating reactor or engineering certification.', 'scene_count':len(bpy.data.scenes),'hall_objects':len(S.objects),'approved_studio_objects':len(T.objects),'shared_approved_objects':len(shared),'materials':len(bpy.data.materials),'collections':cats,'linked_external_libraries':len(bpy.data.libraries),'external_unpacked_images':0,'camera_markers':[{'frame':f,'name':c.name,'native_action':c.animation_data.action.name}for f,c in zip(frames,cams)],'frame_range':[S.frame_start,S.frame_end],'fps':S.render.fps,'passed':['Opened native .blend in a fresh Blender process','Active hall scene and default camera verified','Approved studio scene retained, linked shared reactor asset objects verified','Ten organized main-scene collections verified','All six marker-selected cameras and native camera keyframe actions verified','No external linked .blend libraries or unpacked file image dependencies']}
(P/'HELIOS_NATIVE_QA.json').write_text(json.dumps(d,indent=2));print(json.dumps(d,indent=2))
