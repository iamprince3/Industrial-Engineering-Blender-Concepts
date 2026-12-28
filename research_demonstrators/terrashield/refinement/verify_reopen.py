import bpy, json, hashlib, sys
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
assert len(args)==3
project, path, refscript=args
out=Path(path).resolve()
qa=json.loads((out/'build_qa.json').read_text())
source=Path(refscript).read_text()
exec(source[source.index('def vec(v):'):source.index('before={')])
s=bpy.context.scene
s.frame_set(qa['frame']);bpy.context.view_layer.update()
original=qa['source_before_geometry_fingerprints']
actual={n:fingerprint(s.objects[n]) for n in original if n in s.objects}
assert actual==original, [n for n in original if original[n]!=actual.get(n)]
assert len(s.objects)==qa['total_objects']
assert len([o for o in s.objects if o.animation_data and o.animation_data.action])==qa['source_animation_objects']
assert s.camera.name==qa['camera']
assert [s.render.resolution_x,s.render.resolution_y]==qa['resolution']
assert s.cycles.samples==qa['samples'] and s.render.threads==qa['threads']
assert s.render.engine=='CYCLES'
assert len([o for o in s.objects if o.name.startswith('V3 |') and o.type=='CAMERA'])==3
checks={'source_geometry_and_actions':True,'object_count':True,'source_animation_count':True,'camera':True,'resolution':True,'render_samples_threads':True,'cycles':True,'three_native_cameras':True}
(out/'reopen_qa.json').write_text(json.dumps({'project':project,'checks':checks,'pass_count':sum(checks.values()),'source_geometry_and_action_count':len(actual),'scope':'native file integrity/visual scene checks; no physical validation'},indent=2))
print('V3_REOPEN_OK',project,len(actual),len(checks),flush=True)
import os
if os.environ.get('V3_DETAIL_RENDER')=='1':
    target='V3 | isolator mechanism close-up' if project=='TERRASHIELD' else 'V3 | utility connection detail'
    assert s.objects.get(target) is not None
    s.camera=s.objects[target]
    s.render.resolution_x=1152;s.render.resolution_y=768
    s.cycles.samples=32;s.render.threads=2
    s.render.filepath=str(out/(project+'_V3_Detail_Actual.png'))
    bpy.ops.render.render(write_still=True)
    png=out/(project+'_V3_Detail_Actual.png')
    assert png.is_file() and png.stat().st_size>1000
    print('V3_DETAIL_OK',project,png.stat().st_size,hashlib.sha256(png.read_bytes()).hexdigest(),flush=True)
