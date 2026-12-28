import bpy,pathlib,sys,time,json
P=pathlib.Path(__file__).resolve().parent
kind=sys.argv[sys.argv.index('--')+1].upper(); mode=sys.argv[sys.argv.index('--')+2] if len(sys.argv)>sys.argv.index('--')+2 else 'overview'
S=bpy.context.scene;out=P/(kind+'_V3')
assert pathlib.Path(bpy.data.filepath).name==kind+'_V3.blend'
S.frame_set(289 if kind=='HYDROGUARD' else 225)
if mode=='detail':
 S.camera=bpy.data.objects['V3 | Neighbourhood detail' if kind=='HYDROGUARD' else 'V3 | Robotic workcell detail']
S.render.engine='CYCLES';S.cycles.samples=64;S.cycles.use_denoising=False
S.render.threads_mode='FIXED';S.render.threads=2
S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.filepath=str(out/(kind+'_V3_'+mode.title()+'.png'))
t=time.time();bpy.ops.render.render(write_still=True)
print('V3_RENDER_OK',kind,mode,'sec',round(time.time()-t,2),S.render.filepath,flush=True)
