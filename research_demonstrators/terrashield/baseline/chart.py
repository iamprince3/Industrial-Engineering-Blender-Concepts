from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
d=np.genfromtxt(P/'response.csv',delimiter=',',names=True)
plt.style.use('seaborn-v0_8-whitegrid')
f,ax=plt.subplots(3,1,figsize=(12,9),sharex=True)
f.suptitle('TERRASHIELD | Computed synthetic response',fontsize=21,weight='bold',y=.985)
ax[0].plot(d['time_s'],d['ground_accel_m_s2'],color='#65748b',lw=1.6,label='Synthetic ground pulse')
ax[0].set_ylabel('Ground acceleration\n(m/s²)');ax[0].legend(loc='upper right')
for label,color in [('fixed','#193f6b'),('isolated','#c4822d')]:
    ax[1].plot(d['time_s'],d[label+'_floor_8_rel_m'],label=label.title(),color=color,lw=1.8)
    ax[2].plot(d['time_s'],d[label+'_roof_abs_accel_m_s2'],label=label.title(),color=color,lw=1.6)
ax[1].set_ylabel('Roof relative position\n(m)');ax[2].set_ylabel('Roof absolute accel.\n(m/s²)')
for a in ax[1:]:a.legend(loc='upper right')
ax[2].set_xlabel('Simulated time (s)')
f.text(.5,.012,'Illustrative linear model, synthetic input; not physical building validation.',ha='center',color='#48586b')
f.tight_layout(rect=[.02,.04,.98,.94]);f.savefig(P/'response_plot.png',dpi=130);plt.close(f)
