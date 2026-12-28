import bpy,time,json
from pathlib import Path
R=Path(__file__).resolve().parent/'final'
s=bpy.context.scene
s.render.threads_mode='FIXED';s.render.threads=2
s.frame_set(191)
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.cycles.samples=40;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.055
s.cycles.device='CPU';s.cycles.use_denoising=False
s.render.image_settings.file_format='PNG'
stats=[]
for cam,filename in [('V3 | Coastal panorama','OCEANEX_V3_COASTAL_HERO.png'),('V3 | Deck & crew vessel','OCEANEX_V3_DECK_DETAIL.png')]:
 s.camera=bpy.data.objects[cam];s.render.filepath=str(R/filename)
 start=time.monotonic();bpy.ops.render.render(write_still=True)
 stats.append({'camera':cam,'frame':s.frame_current,'resolution':[1280,720],'cpu_threads':2,'cycles_samples':40,'elapsed_seconds':time.monotonic()-start,'image':filename})
 (R/'render_stats.json').write_text(json.dumps(stats,indent=2))
