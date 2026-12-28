import bpy, pathlib, shutil
from mathutils import Vector
P=pathlib.Path(__file__).parent
S=bpy.context.scene
assert S.name.startswith('01')
shutil.copy2(P/'HELIOS_MASTER.blend',P/'HELIOS_MASTER_CAMERA_CHECKPOINT.blend')
fixes=[(121,'03 | Utility gallery',(-14.1,1.2,8.6),(-13.8,7.3,2.05),11.8,'HELIOS_03_Utility_Gallery'),
 (181,'04 | Remote handling exhibit',(13.8,-13,8.9),(13.8,-5.7,2.25),12.0,'HELIOS_04_Remote_Handling'),
 (241,'05 | Observation gallery',(13.62,3.35,6.1),(13.65,7.9,2.35),10.1,'HELIOS_05_Observation')]
for f,name,p,target,scale,file in fixes:
 cam=bpy.data.objects[name]
 cam.data.ortho_scale=scale
 for fr,offset in [(f,Vector((0,0,0))),(f+59,Vector((.01,.20,-.05)))]:
  S.frame_set(fr);cam.location=Vector(p)+offset;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=fr);cam.keyframe_insert('rotation_euler',frame=fr)
S.frame_set(1);S.render.filepath=str(P/'HELIOS_01_Hall.png');bpy.ops.wm.save_as_mainfile(filepath=str(P/'HELIOS_MASTER.blend'))
for f,name,p,target,scale,file in fixes:
 S.frame_set(f);S.render.resolution_percentage=75;S.cycles.samples=44;S.cycles.adaptive_threshold=.065;S.render.filepath=str(P/(file+'.png'))
 print('REVISED',file,flush=True);bpy.ops.render.render(write_still=True);print('FINISHED',file,flush=True)
