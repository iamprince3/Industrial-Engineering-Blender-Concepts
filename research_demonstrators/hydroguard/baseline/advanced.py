from hydrology import *
def extended(path):
    path=Path(path)
    configs={'open':set(),'local':BLOCKED,'corridor':{p for p in ROAD if p[1]==7},'all roads':ROAD}
    results=[]
    for rainfall in (25,40,75,100,150,180):
        for name,cells in configs.items():
            base=simulate(rainfall,bool(cells),block_cells=cells)
            fine=simulate(rainfall,bool(cells),block_cells=cells,dt=2.5)
            error=max(abs(base['depth'][p]-fine['depth'][p]) for p in C)
            row=dict(rain_mm_h=rainfall,block_config=name,coarse_max_depth=base['max_depth_m'],fine_max_depth=fine['max_depth_m'],max_cell_difference_m=error,coarse_mass_error_pct=base['mass_error_pct'],fine_mass_error_pct=fine['mass_error_pct'],storage_m3=base['storage_m3'],closed_cells=base['closed_road_cells'],route_open=base['route_open'])
            assert max(row['coarse_mass_error_pct'],row['fine_mass_error_pct'])<1e-7
            assert min(base['depth'].values())>=0 and min(fine['depth'].values())>=0
            results.append(row)
    with (path/'extended_trials.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
    (path/'extended_verification.json').write_text(json.dumps(dict(trials=len(results),simulations=2*len(results),mass_checks_pass=len(results)*2,nonnegative_checks_pass=len(results)*2,max_cell_difference_m=max(r['max_cell_difference_m'] for r in results),note='Not externally calibrated; convergence sensitivity, not external benchmark.'),indent=2))
    selected=simulate(100,True)
    with (path/'animated_depths.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['time_s','x','y','depth_m','route']);w.writerows((s['time_s'],*p,h,p in s['path']) for s in selected['snapshots'] for p,h in s['depth'].items())
    return selected
if __name__=='__main__': extended(Path(__file__).parent)
