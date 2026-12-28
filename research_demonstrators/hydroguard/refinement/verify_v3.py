import bpy,csv,json,math,ast,pathlib,hashlib,sys
P=pathlib.Path(__file__).resolve().parent
kind=sys.argv[sys.argv.index('--')+1].upper();root=P/kind;out=P/(kind+'_V3');S=bpy.context.scene
integrity=json.loads((out/'V3_pre_save_integrity.json').read_text())
assert pathlib.Path(bpy.data.filepath).name==kind+'_V3.blend'
S.frame_set(integrity['frame'])
def fseq(v):return [round(float(x),10) for x in v]
def objsig(o):
 a=o.animation_data.action if o.animation_data else None;action=[]
 if a:
  for f in a.fcurves:
   action.append([f.data_path,f.array_index,[(fseq(k.co),fseq(k.handle_left),fseq(k.handle_right),k.interpolation) for k in f.keyframe_points]])
 geom=None
 if o.type=='MESH':geom=hashlib.sha256(json.dumps([[(round(v.co.x,8),round(v.co.y,8),round(v.co.z,8)) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons]],separators=(',',':')).encode()).hexdigest()
 elif o.type=='FONT':geom=o.data.body
 return hashlib.sha256(json.dumps([o.type,fseq(o.location),fseq(o.rotation_euler),fseq(o.scale),o.parent.name if o.parent else None,geom,[m.name for m in o.data.materials] if hasattr(o.data,'materials') else [],action,{k:str(o[k]) for k in sorted(o.keys())}],sort_keys=True,separators=(',',':')).encode()).hexdigest()
old=integrity['original_signatures'];matched=0
for n,sig in old.items():
 assert n in S.objects and objsig(S.objects[n])==sig,('Mismatch on native re-open',n)
 matched+=1
assert len(S.objects)==integrity['new_count']
assert all(str(S[k])==v for k,v in integrity['scene_original'].items() if k != 'cycles') # Blender engine IDPropertyGroup is intentionally render-configured; its repr contains process-local pointer
assert S.camera.name=='V3 | Portfolio overview'
assert S.render.resolution_x==1280 and S.render.resolution_y==720
assert len(bpy.data.collections['V3 | Presentation detail (illustrative)'].objects)==integrity['added_count']
checks=0
if kind=='HYDROGUARD':
 sys.path.insert(0,str(root));from hydrology import accessibility
 rows=list(csv.DictReader((root/'animated_depths.csv').open()));objects={ast.literal_eval(o.name.split(' | ')[1]):o for o in S.objects if o.name.startswith('Animated depth | ')}
 assert len(objects)==144
 for t in sorted({int(float(r['time_s'])) for r in rows}):
  S.frame_set(1+t//300*24)
  lookup={(int(r['x']),int(r['y'])):r for r in rows if int(float(r['time_s']))==t}
  path=accessibility({p:float(r['depth_m']) for p,r in lookup.items()})[1]
  for p,o in objects.items():
   h=float(lookup[p]['depth_m'])*.55
   assert abs(o.scale.z-max(.00001,h))<1e-5,(p,t,o.scale.z,h)
   assert o.hide_render==(h<.002),(p,t);checks+=2
  for o in S.objects:
   if o.name.startswith('Dynamic closure marker '):
    p=ast.literal_eval(o.name[len('Dynamic closure marker '):].split('.')[0]);assert o.hide_render==(float(lookup[p]['depth_m'])<.15),(p,t);checks+=1
   elif o.name.startswith('Path link '):
    p,q=map(ast.literal_eval,o.name[len('Path link '):].split(' to '));assert o.hide_render==(not any({u,v}=={p,q} for u,v in zip(path,path[1:])));checks+=1
 assert S.frame_end==289 and checks==5863
 extra={'animated_depth_objects':len(objects)}
else:
 items={int(r['id']):r for r in csv.DictReader((root/'item_metadata.csv').open()) if int(r['arrival'])<=65}
 records={int(r['id']):r for r in csv.DictReader((root/'adaptive_records.csv').open())};replay={int(o.name.split(' ')[-1]):o for o in S.objects if o.name.startswith('Replay ID ')}
 assert set(items)==set(replay)
 for i,o in replay.items():
  r=records[i];it=items[i]
  assert o['actual_metadata']==it['actual'] and o['observed_metadata']==it['observed']
  assert int(o['terminal_tick'])==int(r['terminal_tick']) and o['route']==r['route'];checks+=4
  S.frame_set(1+6*(int(it['arrival'])-1));assert all(c.hide_render for c in o.children);checks+=1
  S.frame_set(1+6*int(it['arrival']));assert all(not c.hide_render for c in o.children);checks+=1
  S.frame_set(1+6*int(r['terminal_tick'])+6);assert all(c.hide_render for c in o.children);checks+=1
 for st in (1,2,3):
  arms=[o for o in S.objects if o.name.startswith('Articulated arm '+str(st)+' segment')]
  assert len(arms)==4 and all(o.animation_data and o.animation_data.action for o in arms);checks+=1
 assert checks==150 and S.frame_end==721
 extra={'replayed_items':len(replay)}
res={'original_objects_matched':matched,'original_objects':len(old),'all_original_object_fingerprints_match':matched==len(old),'added_objects':integrity['added_count'],'new_objects_total':len(S.objects),'old_verification_assertions_retested':checks,'old_scene_numeric_properties_unchanged':True,'scene_materials':len(bpy.data.materials),'scope':'Real native Blender 4.3.2 reopen and existing data-linked animation checks; no physical model validation or new results.',**extra}
(out/'V3_native_reopen_verification.json').write_text(json.dumps(res,indent=2))
print('V3_NATIVE_VERIFICATION',res,flush=True)
