import bpy,pathlib,csv,json
P=pathlib.Path(__file__).resolve().parent;S=bpy.context.scene
items={int(r['id']):r for r in csv.DictReader((P/'item_metadata.csv').open()) if int(r['arrival'])<=65}
records={int(r['id']):r for r in csv.DictReader((P/'adaptive_records.csv').open())};ee=list(csv.DictReader((P/'adaptive_events.csv').open()));replay={int(o.name.split(' ')[-1]):o for o in S.objects if o.name.startswith('Replay ID ')}
assert set(items)==set(replay),(len(replay),len(items))
checks=0
for i,o in replay.items():
 r=records[i];it=items[i]
 assert o['actual_metadata']==it['actual'] and o['observed_metadata']==it['observed']
 assert int(o['terminal_tick'])==int(r['terminal_tick']) and o['route']==r['route'];checks+=4
 S.frame_set(1+6*(int(it['arrival'])-1));assert all(c.hide_render for c in o.children);checks+=1
 S.frame_set(1+6*int(it['arrival']));assert all(not c.hide_render for c in o.children);checks+=1
 S.frame_set(1+6*int(r['terminal_tick'])+6); assert all(c.hide_render for c in o.children); checks+=1
for st in (1,2,3):
 arms=[o for o in S.objects if o.name.startswith('Articulated arm '+str(st)+' segment')]
 assert len(arms)==4 and all(o.animation_data and o.animation_data.action for o in arms);checks+=1
report=dict(objects=len(S.objects),replayed_items=len(replay),material_count=len(bpy.data.materials),sample_assertions=checks,scope='Native reopen metadata, visibility and robot segment actions; not IK, collision or field validation.')
(P/'native_v2_verification.json').write_text(json.dumps(report,indent=2));print(report)
