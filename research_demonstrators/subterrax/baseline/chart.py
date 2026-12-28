from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
d=json.loads((P/'metrics.json').read_text())['scenario_summary']
plt.style.use('seaborn-v0_8-whitegrid')
f,ax=plt.subplots(1,2,figsize=(12,5),gridspec_kw={'width_ratios':[2,1]})
f.suptitle('SUBTERRAX | Computed synthetic clearance',weight='bold',fontsize=20)
names=list(d);vals=[d[n]['minimum_clearance_m'] for n in names]
bars=ax[0].bar(names,vals,color=['#b34e32' if v<0 else '#397c91' for v in vals])
ax[0].axhline(0,color='#333',lw=1.1);ax[0].set_ylabel('Minimum nominal clearance (m)')
ax[0].bar_label(bars,labels=[f'{v:+.3f}' for v in vals],padding=4);ax[0].set_ylim(-1.4,3.7)
p=d['E04']['probability_any_overlap']
ax[1].bar(['Overlap','No overlap'],[int(p*1000),1000-int(p*1000)],color=['#b34e32','#397c91'])
ax[1].set_ylim(0,1000);ax[1].set_ylabel('Draw count');ax[1].set_title('E04 · 1000 seeded draws')
ax[1].text(0,p*1000+25,str(int(p*1000)),ha='center')
ax[1].text(1,1000-int(p*1000)+25,str(1000-int(p*1000)),ha='center')
f.text(.5,.02,'Illustrative near-pass, assumed Gaussian route shifts; no actual strike-risk claim.',ha='center',color='#48586b')
f.tight_layout(rect=[.02,.08,.98,.89]);f.savefig(P/'clearance_plot.png',dpi=140);plt.close(f)
