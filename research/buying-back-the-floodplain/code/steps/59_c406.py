import os, pickle, numpy as np
pass
import matplotlib.pyplot as plt
apply_figure_style(sizes=(9,8,7))
B='rev47/'
SM=pickle.load(open(B+'data/ppml_sim.pkl','rb')); SIM=SM['SIM']; gb=pickle.load(open(B+'data/bounds_exact.pkl','rb'))['Gbe']
# Methods: FigureOA1_ppml_simulation.png
# 1. Table 3 PPML turnover model re-estimated after removing the 96 matched acquisitions and G_T - 78 unmatched buyback-zone sales (2023Q1-2025Q4) drawn from the set E pool.
# 2. Propensity-weighted draws (logit of being matched; 1,000 per value) and uniform draws (500 per value); line = mean buyback-era effect, band = 2.5-97.5 percentiles across draws.
# 3. Dotted lines: 78 matched buyback-zone acquisitions and the additive break-even (with comparison-zone purchases at 18).
fig,ax=plt.subplots(figsize=(3.5,2.8))
for w,c,mk,lab in [('propensity','#1F4E79','o','Propensity-weighted'),('uniform','#B35806','s','Uniform')]:
    g=sorted(G for (ww,G) in SIM if ww==w); m=np.array([SIM[(w,G)]['mean'] for G in g])*100
    lo=np.array([SIM[(w,G)]['lo'] for G in g])*100; hi=np.array([SIM[(w,G)]['hi'] for G in g])*100
    ax.fill_between(g,lo,hi,color=c,alpha=0.2,lw=0); ax.plot(g,m,marker=mk,color=c,ms=3,lw=1.1,label=lab)
ax.axhline(0,color='#6B6B6B',ls='--',lw=0.8); ax.axvline(78,color='#6B6B6B',ls=':',lw=0.8); ax.axvline(gb,color='#6B6B6B',ls=':',lw=0.8)
ax.text(gb-8,90,f'{gb:.0f}',fontsize=7,ha='right'); ax.text(86,-60,'78',fontsize=7)
ax.set_xlabel('Government purchases in buyback zones'); ax.set_ylabel('Buyback-era turnover effect (%)')
lv=sorted(G for (w,G) in SIM if w=='propensity'); ev=[SIM[('propensity',G)]['mean'] for G in lv]; z=next(lv[i]+(lv[i+1]-lv[i])*ev[i]/(ev[i]-ev[i+1]) for i in range(len(lv)-1) if ev[i]>0>=ev[i+1])
ax.set_title(f'PPML effect reaches zero near {z:.0f}',loc='left'); ax.legend(loc='upper right',fontsize=7); ax.margins(x=0.04)
fig.tight_layout(); p=B+'figs/FigureOA1_ppml_simulation.png'; fig.savefig(p); check_figure(fig,p,final_width_in=3.5,min_pt=7); plt.close(fig)