import bpy,csv,json,math,ast,pathlib
P=pathlib.Path(__file__).resolve().parent
S=bpy.context.scene
import sys;sys.path.insert(0,str(P));from hydrology import accessibility
rows=list(csv.DictReader((P/'animated_depths.csv').open())); checks=0
objects={ast.literal_eval(o.name.split(' | ')[1]):o for o in S.objects if o.name.startswith('Animated depth | ')}
assert len(objects)==144
for t in sorted({int(float(r['time_s'])) for r in rows}):
    S.frame_set(1+t//300*24)
    lookup={(int(r['x']),int(r['y'])):r for r in rows if int(float(r['time_s']))==t}
    path=accessibility({p:float(r["depth_m"]) for p,r in lookup.items()})[1]
    for p,o in objects.items():
        h=float(lookup[p]['depth_m'])*.55
        assert abs(o.scale.z-max(.00001,h))<1e-5,(p,t,o.scale.z,h)
        assert o.hide_render==(h<.002),(p,t)
        checks+=2
    for o in S.objects:
        if o.name.startswith('Dynamic closure marker '):
            p=ast.literal_eval(o.name[len('Dynamic closure marker '):].split('.')[0]);assert o.hide_render==(float(lookup[p]['depth_m'])<.15),(p,t);checks+=1
        elif o.name.startswith('Path link '):
            p,q=map(ast.literal_eval,o.name[len('Path link '):].split(' to ')); assert o.hide_render==(not any({u,v}=={p,q} for u,v in zip(path,path[1:])));checks+=1
assert S.frame_end==289
report=dict(objects=len(S.objects),animated_depth_objects=len(objects),sample_assertions=checks,material_count=len(bpy.data.materials),scope='Native reopen sampled exact depth scales and closure visibility; route edge visibility vs reconstructed model path asserted.')
(P/'native_v2_verification.json').write_text(json.dumps(report,indent=2)); print(report)
