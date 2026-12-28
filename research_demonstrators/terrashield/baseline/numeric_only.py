"""TERRASHIELD: independent reduced-order synthetic structural response demonstration."""
from pathlib import Path
import sys, json,csv,math
import numpy as np
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
N=8; mass=180000.; k_story=18e6; base_mass=260000.; k_base=1.5e6
def assemble(isolated):
    n=N+int(isolated); M=np.diag(([base_mass] if isolated else [])+[mass]*N);K=np.zeros((n,n))
    for j in range(n):
        spring=k_base if j==0 and isolated else k_story
        K[j,j]+=spring
        if j: K[j-1,j-1]+=spring;K[j,j-1]-=spring;K[j-1,j]-=spring
    eig=np.linalg.eigvals(np.linalg.solve(M,K));omega=np.sqrt(np.sort(eig))
    # Fit mass+stiffness proportional damping at first two modes, target 5%.
    a,b=np.linalg.solve([[1/(2*omega[0]),omega[0]/2],[1/(2*omega[1]),omega[1]/2]],[.05,.05])
    C=a*M+b*K
    return M,C,K,omega
def excitation(t,pattern="broadband"):
    # Smooth synthetic broadband pulse: arbitrary illustrative amplitudes, not measured ground motion.
    env=np.sin(np.pi*np.minimum(t/10,1))**2 if np.ndim(t)==0 else np.sin(np.pi*np.minimum(t/10,1))**2
    if pattern=='long_period': return env*(.60*np.sin(2*np.pi*.16*t)+.25*np.sin(2*np.pi*.30*t))
    if pattern=='high_frequency': return env*(1.65*np.sin(2*np.pi*2.3*t)+.65*np.sin(2*np.pi*4.1*t+.2))
    if pattern=='double_pulse': return .9*np.exp(-((t-3)/.9)**2)*np.sin(2*np.pi*.55*t)+.8*np.exp(-((t-7.5)/1.2)**2)*np.sin(2*np.pi*1.15*t)
    return env*(1.20*np.sin(2*np.pi*.8*t)+.55*np.sin(2*np.pi*1.9*t+.4)+.25*np.sin(2*np.pi*3.1*t))
def solve(isolated,dt=.01,duration=12.,zero=False,pattern="broadband"):
    M,C,K,w=assemble(isolated);n=len(M);t=np.arange(0,duration+dt/2,dt)
    u=np.zeros((len(t),n));v=u.copy();a=u.copy();g=excitation(t,pattern) if not zero else np.zeros_like(t); gamma=np.ones(n)
    a[0]=np.linalg.solve(M,-M@gamma*g[0])
    b=.25;gm=.5;A=M+gm*dt*C+b*dt*dt*K
    for i in range(len(t)-1):
        up=u[i]+dt*v[i]+dt*dt*(.5-b)*a[i]
        vp=v[i]+dt*(1-gm)*a[i]
        a[i+1]=np.linalg.solve(A,-M@gamma*g[i+1]-C@vp-K@up)
        u[i+1]=up+b*dt*dt*a[i+1];v[i+1]=vp+gm*dt*a[i+1]
    p=(-g[:,None]*(M@gamma)[None,:]);res=a@M.T+v@C.T+u@K.T-p
    assert np.isfinite(u).all()
    return t,g,u,v,a,w,float(np.max(np.abs(res))/max(1.,np.max(np.abs(p))))
def metrics(r,isolated):
    t,g,u,v,a,w,res=r
    floors=u[:,1:] if isolated else u
    base=u[:,[0]] if isolated else np.zeros((len(t),1))
    drift=np.diff(np.concatenate([base,floors],axis=1),axis=1)/3.1
    return {'first_mode_hz':float(w[0]/(2*np.pi)), 'roof_relative_peak_m':float(np.max(np.abs(floors[:,-1]))),'base_relative_peak_m':float(np.max(np.abs(base))), 'max_interstorey_drift_ratio':float(np.max(np.abs(drift))), 'roof_absolute_accel_peak_m_s2':float(np.max(np.abs(a[:,-1]+g))), 'relative_equilibrium_residual':res}
results={};tests=[]
def check(name,value,threshold=None):
    passed=bool(value);tests.append({'test':name,'pass':passed,'criterion':threshold});assert passed,name
for iso,key in [(False,'fixed'),(True,'isolated')]:
    fine=solve(iso,.01);coarse=solve(iso,.02);very=solve(iso,.005);zero=solve(iso,.02,1,True)
    a=metrics(fine,iso);c=metrics(coarse,iso);v=metrics(very,iso)
    c_err=abs(c['roof_relative_peak_m']-a['roof_relative_peak_m'])/a['roof_relative_peak_m']
    f_err=abs(v['roof_relative_peak_m']-a['roof_relative_peak_m'])/v['roof_relative_peak_m']
    a['roof_peak_dt_0p02_vs_0p01_fraction']=c_err;a['roof_peak_dt_0p01_vs_0p005_fraction']=f_err
    results[key]=(fine,a)
    M,C,K,w=assemble(iso)
    check(key+' mass positive definite',np.min(np.linalg.eigvalsh(M))>0)
    check(key+' stiffness positive definite',np.min(np.linalg.eigvalsh(K))>0)
    check(key+' damping positive definite',np.min(np.linalg.eigvalsh(C))>0)
    check(key+' equilibrium residual < 1e-9',a['relative_equilibrium_residual']<1e-9)
    check(key+' zero excitation -> zero displacement',np.max(np.abs(zero[2]))<1e-14)
    check(key+' step convergence (<2% roof peak)',c_err<.02 and f_err<.02)
analytic=2*math.sqrt(k_story/mass)*math.sin(math.pi/(4*N+2))/(2*math.pi)
check('fixed first frequency vs uniform shear-chain analytic',abs(results['fixed'][1]['first_mode_hz']-analytic)<1e-8)
check('isolated first frequency below fixed',results['isolated'][1]['first_mode_hz']<results['fixed'][1]['first_mode_hz'])
scenario_results={'broadband':{k:v[1] for k,v in results.items()}}
for pattern in ('long_period','high_frequency','double_pulse'):
    scenario_results[pattern]={}
    for iso,key in ((False,'fixed'),(True,'isolated')):
        fine=solve(iso,.01,pattern=pattern);coarse=solve(iso,.02,pattern=pattern);very=solve(iso,.005,pattern=pattern)
        mf,mc,mv=metrics(fine,iso),metrics(coarse,iso),metrics(very,iso)
        ec=abs(mc['roof_relative_peak_m']-mf['roof_relative_peak_m'])/max(mf['roof_relative_peak_m'],1e-15)
        ev=abs(mv['roof_relative_peak_m']-mf['roof_relative_peak_m'])/max(mv['roof_relative_peak_m'],1e-15)
        check(pattern+' '+key+' equilibrium residual all step sizes',max(mf['relative_equilibrium_residual'],mc['relative_equilibrium_residual'],mv['relative_equilibrium_residual'])<1e-9)
        check(pattern+' '+key+' convergence both steps < 2%',ec<.02 and ev<.02)
        mf['roof_peak_dt_0p02_vs_0p01_fraction']=ec;mf['roof_peak_dt_0p01_vs_0p005_fraction']=ev
        scenario_results[pattern][key]=mf
        t,g,u,v,a,w,res=fine
        with (P/(pattern+'_'+key+'.csv')).open('w',newline='') as f:
            wr=csv.writer(f);wr.writerow(['time_s','ground_accel_m_s2']+(['base_rel_m'] if iso else [])+[f'floor_{j+1}_rel_m' for j in range(N)]+['roof_absolute_accel_m_s2'])
            for j,tt in enumerate(t):wr.writerow([tt,g[j],*u[j],a[j,-1]+g[j]])
with (P/'metrics.json').open('w') as f:json.dump({'scope':'synthetic reduced linear model only','parameters':{'floors':8,'floor_mass_kg':mass,'story_stiffness_N_m':k_story,'base_mass_kg':base_mass,'isolation_stiffness_N_m':k_base,'story_height_m':3.1,'input':'smooth synthetic pulse, 12 s','integrator':'Newmark average acceleration; gamma=0.5 beta=0.25','fine_dt_s':.01},'metrics':{k:v[1] for k,v in results.items()},'tests':tests,'scenario_results':scenario_results},f,indent=2)
with (P/'response.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['time_s','ground_accel_m_s2']+[f'fixed_floor_{i+1}_rel_m' for i in range(N)]+['isolated_base_rel_m']+[f'isolated_floor_{i+1}_rel_m' for i in range(N)]+['fixed_roof_abs_accel_m_s2','isolated_roof_abs_accel_m_s2','fixed_max_drift_ratio','isolated_max_drift_ratio'])
    rf=results['fixed'][0];ri=results['isolated'][0]
    for i,t in enumerate(rf[0]):wr.writerow([f'{t:.3f}',f'{rf[1][i]:.9g}',*rf[2][i],*ri[2][i],rf[4][i,-1]+rf[1][i],ri[4][i,-1]+ri[1][i],np.max(np.abs(np.diff(np.r_[0.,rf[2][i]])))/3.1,np.max(np.abs(np.diff(ri[2][i])))/3.1])
print('TERRASHIELD TESTS',len(tests),json.dumps({k:v[1] for k,v in results.items()}),flush=True)
