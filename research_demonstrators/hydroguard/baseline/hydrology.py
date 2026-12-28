"""Reduced-order closed synthetic basin. Not a calibrated hydraulic solver."""
from math import fsum, exp
from collections import deque
import json, csv
from pathlib import Path

N=12
DX=25.0
AREA=DX*DX
DT=5.0
DURATION=3600
CONDUCTANCE=0.01 # s^-1, illustrative head-relaxation coefficient
THRESHOLD=0.15 # m, demonstrator threshold only
C= [(x,y) for y in range(N) for x in range(N)]
ROAD={p for p in C if p[0] in (3,8) or p[1] in (2,7,10)}
SOURCE=(0,2); TARGET=(8,10)
BLOCKED={p for p in ROAD if 5<=p[0]<=10 and 5<=p[1]<=10}
EDGES=[(p,q) for p in C for q in [(p[0]+1,p[1]),(p[0],p[1]+1)] if q in C]

def elevation(x,y):
    return 0.075*x + 0.022*y + 0.75 - 1.15*exp(-((x-8)**2+(y-7)**2)/9)

def accessibility(depth, threshold=THRESHOLD):
    allowed={p for p in ROAD if depth[p]<threshold}
    if SOURCE not in allowed or TARGET not in allowed:return False,[]
    q=deque([SOURCE]); prev={SOURCE:None}
    while q:
        p=q.popleft()
        if p==TARGET:
            path=[]
            while p is not None:path.append(p);p=prev[p]
            return True,list(reversed(path))
        x,y=p
        for nxt in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
            if nxt in allowed and nxt not in prev:prev[nxt]=p;q.append(nxt)
    return False,[]

def redistribute(vol,z,dt=DT,k=CONDUCTANCE,edges=EDGES,area=AREA):
    # Nonnegative donor-capped transfers; identical debit/credit.
    wants=[]; sums={p:0. for p in vol}
    for p,q in edges:
        dh=(z[p]+vol[p]/area)-(z[q]+vol[q]/area)
        if abs(dh)<=1e-12:continue
        src,dst=(p,q) if dh>0 else (q,p)
        transfer=area*k*abs(dh)*dt
        wants.append((src,dst,transfer));sums[src]+=transfer
    scale={p:min(1.,vol[p]/sums[p]) if sums[p]>0 else 1. for p in vol}
    delta={p:0. for p in vol}
    for src,dst,amount in wants:
        actual=amount*scale[src];delta[src]-=actual;delta[dst]+=actual
    return {p:max(0.,v+delta[p]) for p,v in vol.items()}

def simulate(mm_h,blocked=False,duration=DURATION,dt=DT,drain_enabled=True,flat=False,block_cells=None):
    z={p:0. if flat else elevation(*p) for p in C}
    vol={p:0. for p in C};rain_total=inf_total=drain_total=0.;history=[]
    seconds=0.
    snapshots=[dict(time_s=0,depth={p:0. for p in C},path=accessibility({p:0. for p in C})[1])]
    while seconds<duration:
        step=min(dt,duration-seconds)
        rain=mm_h/1000/3600*step*AREA
        for p in C:
            vol[p]+=rain;rain_total+=rain
            infiltration=min(vol[p], (2 if p in ROAD else 14)/1000/3600*step*AREA)
            vol[p]-=infiltration;inf_total+=infiltration
            if drain_enabled and p in ROAD and not (blocked and p in (BLOCKED if block_cells is None else block_cells)):
                drain=min(vol[p],110/1000/3600*step*AREA)
                vol[p]-=drain;drain_total+=drain
        vol=redistribute(vol,z,step)
        seconds+=step
        if round(seconds)%300==0 or seconds>=duration:
            depth={p:v/AREA for p,v in vol.items()}
            access,path=accessibility(depth)
            snapshots.append(dict(time_s=seconds,depth=depth.copy(),path=path))
            history.append(dict(time_s=seconds,storage_m3=fsum(vol.values()),max_depth_m=max(depth.values()),closed_road_cells=sum(depth[p]>=THRESHOLD for p in ROAD),route_open=access))
    depth={p:v/AREA for p,v in vol.items()}
    storage=fsum(vol.values())
    err=rain_total-inf_total-drain_total-storage
    access,path=accessibility(depth)
    return dict(rain_mm_h=mm_h,blocked=blocked,rain_m3=rain_total,infiltration_m3=inf_total,drain_m3=drain_total,storage_m3=storage,mass_residual_m3=err,mass_error_pct=100*abs(err)/max(1.,rain_total),max_depth_m=max(depth.values()),mean_depth_m=storage/(len(C)*AREA),closed_road_cells=sum(depth[p]>=THRESHOLD for p in ROAD),route_open=access,path=path,depth=depth,elevation=z,history=history,snapshots=snapshots)

def generate(path):
    path=Path(path);path.mkdir(parents=True,exist_ok=True)
    scenarios=[simulate(r,b) for r in (40,100,180) for b in (False,True)]
    tests=[]
    def check(name,condition,observed):
        tests.append({'test':name,'pass':bool(condition),'observed':observed})
        assert condition,name
    dry=simulate(0,False)
    check('Zero rainfall gives zero storage',dry['storage_m3']==0,dry['storage_m3'])
    check('All six mass balances < 1e-7 percent',all(i['mass_error_pct']<1e-7 for i in scenarios),max(i['mass_error_pct'] for i in scenarios))
    check('All cell depths nonnegative',all(min(i['depth'].values())>=0 for i in scenarios),min(min(i['depth'].values()) for i in scenarios))
    check('All three blocked scenarios retain no less water',all(scenarios[i+1]['storage_m3']>=scenarios[i]['storage_m3']-1e-7 for i in (0,2,4)),[round(scenarios[i+1]['storage_m3']-scenarios[i]['storage_m3'],6) for i in (0,2,4)])
    # Analytical rainfall and infiltration in flat closed basin without drainage/conductance:
    flat=simulate(100,False,duration=600,flat=True,drain_enabled=False)
    exact_rain=0.1/3600*600*AREA*len(C)
    check('Rainfall volume agrees with analytical input',abs(flat['rain_m3']-exact_rain)<1e-7,flat['rain_m3']-exact_rain)
    p,q=(0,0),(1,0)
    v=redistribute({p:100.,q:0.},{p:1.,q:0.},dt=1000,k=0.2,edges=[(p,q)])
    check('Donor cap and pair transfer conservation',v[p]>=0 and abs(sum(v.values())-100)<1e-9,list(v.values()))
    eq=redistribute({p:AREA*.2,q:AREA*.1},{p:0.,q:.1},edges=[(p,q)])
    check('Equal hydraulic heads give zero transfer',abs(eq[p]-AREA*.2)<1e-12,eq[p])
    check('Dry road grid connects gate to hospital',accessibility({p:0. for p in C})[0],True)
    blockeddepth={p:0. for p in C};blockeddepth[SOURCE]=THRESHOLD
    check('Flooded gate blocks access',not accessibility(blockeddepth)[0],True)
    finer=simulate(180,True,dt=2.5)
    diff=abs(finer['max_depth_m']-scenarios[-1]['max_depth_m'])
    check('Time step sensitivity recorded and <=0.02 m for selected model',diff<=0.02,diff)
    for s in scenarios:
        check(f"Finite water accounting {s['rain_mm_h']} blocked={s['blocked']}",s['rain_m3']>=s['infiltration_m3']+s['drain_m3']-1e-8,s['mass_error_pct'])
    summaries=[{k:v for k,v in s.items() if k not in ('depth','elevation','history','path','snapshots')} for s in scenarios]
    payload={'scope':'Synthetic 300 m by 300 m, closed boundary, no field data','grid':N,'cell_m':DX,'area_m2':AREA,'duration_s':DURATION,'dt_s':DT,'threshold_m':THRESHOLD,'conductance_per_s':CONDUCTANCE,'scenarios':summaries,'tests':tests,'passed':sum(t['pass'] for t in tests),'total':len(tests)}
    (path/'verification.json').write_text(json.dumps(payload,indent=2))
    with (path/'scenario_summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=summaries[0]);w.writeheader();w.writerows(summaries)
    with (path/'cell_results.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['rain_mm_h','blocked','x','y','ground_m','depth_m','road','blocked_drain','closed_road'])
        for s in scenarios:
            for p in C:w.writerow([s['rain_mm_h'],s['blocked'],*p,s['elevation'][p],s['depth'][p],p in ROAD,p in BLOCKED and s['blocked'],p in ROAD and s['depth'][p]>=THRESHOLD])
    with (path/'timeseries.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['rain_mm_h','blocked']+list(scenarios[0]['history'][0]));w.writeheader()
        for s in scenarios:
            for row in s['history']:w.writerow({'rain_mm_h':s['rain_mm_h'],'blocked':s['blocked'],**row})
    return scenarios,payload

if __name__=='__main__':
    _,res=generate(Path(__file__).parent)
    print(f"{res['passed']}/{res['total']} assertions passed")
