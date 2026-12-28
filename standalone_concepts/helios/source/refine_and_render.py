import bpy, pathlib
from mathutils import Vector
P=pathlib.Path(__file__).parent
S=bpy.context.scene
assert S.name.startswith('01')
# Refine the display composition from inspected preview.
cam1=bpy.data.objects['01 | HELIOS architectural reveal']
cam1.data.ortho_scale=58.2
for f in [1,60]:
 S.frame_set(f)
 cam1.rotation_euler=(Vector((0,1.1,3.95))-cam1.location).to_track_quat('-Z','Y').to_euler()
 cam1.keyframe_insert('rotation_euler',frame=f)
# Keep visual track beams behind the hero cutaway rather than obscuring it.
for o in S.objects:
 if o.name.startswith('Overhead gantry runway'):
  o.location.y=9.4;o.scale.y=14.4/24
 elif o.name.startswith('Runway bracket') and o.location.y<3:
  o.hide_render=True;o.hide_viewport=True
# Higher quality stills with adaptive sampling, retain sensible master defaults.
S.frame_set(1);S.camera=cam1
S.render.resolution_x=1400;S.render.resolution_y=1050;S.render.resolution_percentage=85
S.cycles.samples=84;S.cycles.adaptive_threshold=.045
S.render.filepath=str(P/'HELIOS_01_Hall.png')
bpy.ops.wm.save_as_mainfile(filepath=str(P/'HELIOS_MASTER.blend'))
# Separate actual still captures, not video. Main file remains at frame 1.
for frame,name in [(1,'HELIOS_01_Hall'),(61,'HELIOS_02_Core_In_Hall'),(121,'HELIOS_03_Utility_Gallery'),(181,'HELIOS_04_Remote_Handling'),(241,'HELIOS_05_Observation'),(301,'HELIOS_06_Energy_Gallery')]:
 S.frame_set(frame);S.render.filepath=str(P/(name+'.png'))
 if frame>1:
  S.cycles.samples=52;S.cycles.adaptive_threshold=.06
 print('RENDER',frame,S.camera.name,flush=True)
 bpy.ops.render.render(write_still=True)
 print('FINISHED',name,flush=True)
