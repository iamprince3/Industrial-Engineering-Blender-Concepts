import bpy,pathlib
from mathutils import Vector
P=pathlib.Path(__file__).parent;S=bpy.context.scene
cam=bpy.data.objects['05 | Observation gallery'];cam.data.ortho_scale=10.7
for f,offset in [(241,Vector((0,0,0))),(300,Vector((0,.18,-.04)))]:
 S.frame_set(f);cam.location=Vector((13.65,5.0,5.6))+offset;cam.rotation_euler=(Vector((13.65,8.6,3.0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
S.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(P/'HELIOS_MASTER.blend'))
S.frame_set(241);S.render.resolution_percentage=75;S.cycles.samples=44;S.cycles.adaptive_threshold=.065;S.render.filepath=str(P/'HELIOS_05_Observation.png');bpy.ops.render.render(write_still=True)
