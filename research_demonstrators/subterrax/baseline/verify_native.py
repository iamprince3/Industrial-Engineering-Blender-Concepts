from pathlib import Path
import bpy,json,csv
P=Path(__file__).resolve().parent
d=json.loads((P/'metrics.json').read_text());csvrows=list(csv.DictReader((P/'clearance.csv').open()))
s=bpy.context.scene;r=[]
def check(n,c):
    r.append({'check':n,'pass':bool(c)});assert c,n
check('native Blender project opens',s.camera is not None)
check('38 route objects present',len([o for o in s.objects if o.name.startswith(('WATER-','POWER-','SEWER-','FIBER-','FEEDER-')) and len(o.name.split('-'))==2 and len(o.name.split('-')[-1])==2])==38)
check('14 overlap markers match nominal distinct route cases',len([o for o in s.objects if o.name.startswith('OVERLAP ')])==14)
check('all 3558 pair results present',len(csvrows)==3558)
check('no externally linked data',not bpy.data.libraries)
check('render resolution 1280 x 720',s.render.resolution_x==1280 and s.render.resolution_y==720)
check('all 19 numeric checks passed',len(d['tests'])==19 and all(t['pass'] for t in d['tests']))
(P/'native_qa.json').write_text(json.dumps({'blender':bpy.app.version_string,'objects':len(s.objects),'checks':r,'scope':'Native re-open and geometry-presence checks, not field validation.'},indent=2))
print('NATIVE QA',len(r),'/',len(r),flush=True)
