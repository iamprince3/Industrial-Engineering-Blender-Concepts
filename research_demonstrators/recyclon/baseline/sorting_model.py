"""Metadata-driven material sorting discrete-event demonstrator; no CV or robot dynamics."""
import random, json, csv
from pathlib import Path
from math import fsum
from dataclasses import dataclass, asdict
TICK_S=.25
STATIONS=3
WINDOW=18 # 4.5 s
CLASSES=('PET','HDPE','ALUMINIUM','STEEL','PAPER','RESIDUAL')
TARGETS=set(CLASSES[:-1])
@dataclass(frozen=True)
class Item:
    id:int; arrival:int; actual:str; observed:str; mass:float; overlap:int; service_ticks:int
def generate_items(n=2000,seed=41,period=3,mislabel=.035,overlap_weights=(.60,.30,.10)):
    rng=random.Random(seed);out=[];arrival=0
    for i in range(n):
        arrival+=max(1,period+rng.choice([-1,0,0,1]))
        cat=rng.choices(CLASSES,[22,14,14,13,24,13])[0]
        observed=cat if rng.random()>=mislabel else rng.choice([j for j in CLASSES if j!=cat])
        mass=round(rng.uniform(.025,.21) if cat in ('PET','HDPE','PAPER') else rng.uniform(.04,.42),5)
        overlap=rng.choices([0,1,2],overlap_weights)[0]
        service=4+overlap*2+rng.choice([0,1,2])
        out.append(Item(i,arrival,cat,observed,mass,overlap,service))
    return out
def trial_ok(seed,item_id,station,overlap,failure_scale=1):
    # Repeatable synthetic pick outcome; not calibrated.
    rng=random.Random(seed*1000003 + item_id*1009 + station*97)
    return rng.random() > min(.98,failure_scale*(.01+.055*overlap))
def run(items,policy='FIFO',seed=81,allow_fail=True,failure_scale=1):
    assert policy in ('FIFO','ADAPTIVE')
    # All object identities unique.
    assert len({i.id for i in items})==len(items)
    if not items:return dict(records=[],events=[],metrics={'count':0,'sorted':0,'rejected':0,'input_mass_kg':0,'sorted_mass_kg':0,'reject_mass_kg':0,'mass_error_kg':0,'purity_pct':0,'recovery_pct':0,'throughput_items_h':0,'failed_attempts':0,'resource_overlap':0,'processed_time_s':0})
    pool={x.id:x for x in items};active=set();terminal={};running=[None]*STATIONS;events=[]
    starts={}
    for i in items:starts.setdefault(i.arrival,[]).append(i.id)
    finish=max(i.arrival for i in items)+WINDOW*STATIONS+25
    for t in range(finish+1):
        active.update(starts.get(t,[]))
        for station,j in enumerate(running):
            if j and j['end']==t:
                it=pool[j['id']]
                ok=(not allow_fail) or trial_ok(seed,it.id,station,it.overlap,failure_scale)
                j['success']=ok;events.append(j);running[station]=None
                if ok:
                    terminal[it.id]=(it.observed,j['end'],station+1)
                    active.discard(it.id)
        in_flight={j['id'] for j in running if j}
        # Objects that have exited all station windows are routed to reject.
        for i in sorted(active-in_flight):
            it=pool[i]
            if t>=it.arrival+STATIONS*WINDOW:
                terminal[i]=('REJECT',t,0);active.discard(i)
        for station,j in enumerate(running):
            if j:continue
            eligible=[]
            for i in sorted(active-in_flight):
                it=pool[i];arrival=it.arrival+station*WINDOW;deadline=arrival+WINDOW
                if it.observed in TARGETS and arrival<=t and t+it.service_ticks<=deadline:
                    eligible.append(it)
            if not eligible:continue
            if policy=='FIFO':it=min(eligible,key=lambda x:(x.arrival,x.id))
            else:
                # decrease time per job and prioritize available material mass; deadline breaks ties.
                it=min(eligible,key=lambda x:(x.service_ticks/(.05+x.mass),x.arrival,x.id))
            running[station]={'id':it.id,'station':station+1,'start':t,'end':t+it.service_ticks,'class':it.observed,'mass_kg':it.mass,'overlap':it.overlap}
            in_flight.add(it.id)
        if len(terminal)==len(items):break
    assert len(terminal)==len(items)
    records=[]
    for i,it in sorted(pool.items()):
        route,end,station=terminal[i]
        records.append(dict(id=i,actual=it.actual,observed=it.observed,mass_kg=it.mass,arrival_tick=it.arrival,terminal_tick=end,station=station,route=route,correct=route==it.actual and route in TARGETS))
    inp=fsum(r['mass_kg'] for r in records);sorted_mass=fsum(r['mass_kg'] for r in records if r['route']!='REJECT');reject_mass=fsum(r['mass_kg'] for r in records if r['route']=='REJECT')
    correct=fsum(r['mass_kg'] for r in records if r['correct']);target=fsum(r['mass_kg'] for r in records if r['actual'] in TARGETS)
    duration=(max(r['terminal_tick'] for r in records)-min(x.arrival for x in items)+1)*TICK_S
    overlap=0
    for station in range(1,STATIONS+1):
        ee=sorted((e for e in events if e['station']==station),key=lambda e:e['start'])
        overlap+=sum(b['start']<a['end'] for a,b in zip(ee,ee[1:]))
    count=sum(r['route']!='REJECT' for r in records)
    metrics=dict(count=len(records),sorted=count,rejected=len(records)-count,input_mass_kg=inp,sorted_mass_kg=sorted_mass,reject_mass_kg=reject_mass,mass_error_kg=abs(inp-sorted_mass-reject_mass),purity_pct=100*correct/max(sorted_mass,1e-20),recovery_pct=100*correct/max(target,1e-20),throughput_items_h=3600*count/max(duration,1e-20),failed_attempts=sum(not e['success'] for e in events),resource_overlap=overlap,processed_time_s=duration)
    return dict(records=records,events=events,metrics=metrics)
def generate(path):
    p=Path(path);p.mkdir(parents=True,exist_ok=True)
    items=generate_items();lots=[(name,run(items,name)) for name in ('FIFO','ADAPTIVE')]
    tests=[]
    def check(name,cond,obs):
        tests.append(dict(test=name,passed=bool(cond),observed=obs));assert cond,name
    for name,result in lots:
        m=result['metrics'];r=result['records'];e=result['events']
        check(f'{name} all 2000 unique terminal IDs',len(r)==2000 and len({x['id'] for x in r})==2000,len(r))
        check(f'{name} mass ledger closure < 1e-9 kg',m['mass_error_kg']<1e-9,m['mass_error_kg'])
        check(f'{name} robot token occupancy no overlaps',m['resource_overlap']==0,m['resource_overlap'])
        check(f'{name} no accepted pick twice',len({x['id'] for x in e if x['success']})==m['sorted'],m['sorted'])
        check(f'{name} legitimate station windows',all(items[x['id']].arrival+(x['station']-1)*WINDOW<=x['start']<x['end']<=items[x['id']].arrival+x['station']*WINDOW for x in e),len(e))
        check(f'{name} all class labels valid',all(x['route'] in TARGETS|{'REJECT'} for x in r),True)
        check(f'{name} metrics bounded',0<=m['purity_pct']<=100 and 0<=m['recovery_pct']<=100,[m['purity_pct'],m['recovery_pct']])
    check('Empty queue gives no output',run([])['metrics']['count']==0,0)
    residual=[Item(0,0,'RESIDUAL','RESIDUAL',.2,0,4)]
    check('Residual bypasses all robots',run(residual)['records'][0]['route']=='REJECT',run(residual)['records'][0]['route'])
    known=[Item(0,0,'PET','PET',.3,0,4),Item(1,0,'PAPER','PAPER',.2,0,4)]
    k=run(known,allow_fail=False)['metrics'];check('Two-item no-fault fixture purity and recovery both 100%',k['purity_pct']==100 and k['recovery_pct']==100,[k['purity_pct'],k['recovery_pct']])
    check('Determinism',run(items,'ADAPTIVE')['metrics']==lots[1][1]['metrics'],True)
    stress=[]
    for period in (1,2,3,5):
        for seed in (1,2,3):
            for regime,weights,fail in [('nominal',(.6,.3,.1),1),('congested',(.15,.4,.45),1),('degraded',(.15,.4,.45),3)]:
                fixture=generate_items(150,seed=seed,period=period,overlap_weights=weights)
                for name in ('FIFO','ADAPTIVE'):
                    sr=run(fixture,name,failure_scale=fail);m=sr['metrics']
                    ok=m['resource_overlap']==0 and m['mass_error_kg']<1e-9 and m['count']==150 and len({r['id'] for r in sr['records']})==150
                    stress.append(dict(period_ticks=period,seed=seed,regime=regime,failure_scale=fail,policy=name,passed=ok,**m))
    check('72 additional 150-item congestion/failure trials',all(x['passed'] for x in stress),sum(x['passed'] for x in stress))
    with (p/'item_metadata.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(asdict(items[0])));w.writeheader();w.writerows(asdict(x) for x in items)
    for name,res in lots:
        for k in ('records','events'):
            with (p/f'{name.lower()}_{k}.csv').open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(res[k][0]));w.writeheader();w.writerows(res[k])
    with (p/'stress_scenarios.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(stress[0]));w.writeheader();w.writerows(stress)
    summaries=[dict(policy=name,**res['metrics']) for name,res in lots]
    with (p/'scenario_summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(summaries[0]));w.writeheader();w.writerows(summaries)
    report={'scope':'Synthetic metadata and deterministic discrete-event sorting; not vision, dynamics or physical safety validation.','tick_s':TICK_S,'window_ticks':WINDOW,'station_count':STATIONS,'fixtures':summaries,'tests':tests,'passed':sum(x['passed'] for x in tests),'total':len(tests),'stress_runs':len(stress)}
    (p/'verification.json').write_text(json.dumps(report,indent=2))
    return items,lots,report
if __name__=='__main__':
    _,_,r=generate(Path(__file__).parent);print(f"{r['passed']}/{r['total']} assertions passed; {r['stress_runs']} additional stress trials")
