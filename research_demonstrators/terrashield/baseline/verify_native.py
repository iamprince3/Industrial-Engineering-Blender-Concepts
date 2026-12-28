from pathlib import Path
import bpy, json,csv, math
P=Path(__file__).resolve().parent
data=json.loads((P/'metrics.json').read_text())
rows=list(csv.DictReader((P/'response.csv').open()))
s=bpy.context.scene
results=[]
def chk(n,c):
    results.append({'check':n,'pass':bool(c)});assert c,n
groups=[o for o in s.objects if o.type=='EMPTY' and 'response x9' in o.name or o.type=='EMPTY' and 'displacement x9' in o.name]
chk('native Blender project opens',s.camera is not None)
chk('17 independently animated native response groups',len(groups)==17)
chk('all have 289 position keyframes',all(len(o.animation_data.action.fcurves[0].keyframe_points)==289 for o in groups))
for f in [1,37,146,289]:
    s.frame_set(f); i=min(len(rows)-1,round((f-1)/24/.01));r=rows[i]
    for o in groups:
        n=o.name
        if 'ISOLATED BASE' in n:col='isolated_base_rel_m'
        else:
            key=n.split(' | ')[0].lower();floor=n.split('floor ')[1].split(' | ')[0]
            col=f'{key}_floor_{floor}_rel_m'
        expected=float(r[col])*9*1.13/3.1
        assert abs(o.location.x-expected)<1e-6,(n,f,o.location.x,expected)
    chk(f'all group positions match numerical CSV frame {f}',True)
chk('no externally linked data',not bpy.data.libraries)
chk('native still resolution 1280 x 720',s.render.resolution_x==1280 and s.render.resolution_y==720)
chk('all 26 numeric tests passed',len(data['tests'])==26 and all(t['pass'] for t in data['tests']))
(P/'native_qa.json').write_text(json.dumps({'blender':bpy.app.version_string,'objects':len(s.objects),'checks':results,'scope':'Native re-open and numeric-animation linkage only'},indent=2))
print('NATIVE QA',len(results),'/',len(results),flush=True)
