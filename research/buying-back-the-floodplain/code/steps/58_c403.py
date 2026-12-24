import os, pickle, numpy as np
pass
import matplotlib.pyplot as plt
apply_figure_style(sizes=(9,8,7))
B='rev47/'
Y=pickle.load(open(B+'data/yellow_part1.pkl','rb')); BN=Y['BN']; th0=Y['th0']; NT=3068; NC=25886; k=1000/12
# Methods: Figure9_bounds_frontier.png
# 1. Estimand: DiD in sales per 1,000 parcels per quarter (buyback zones, priority 1-3, 3,068 parcels; comparison zones 25,886 parcels), 2023-25 vs 2019-21, after removing G_T and G_C government purchases.
# 2. Panel a: identified sets from linear programming under set U (recorded sales only) and nested restriction sets A0 (programme-wide 793 only) to F; dot = matched acquisitions removed (78, 18).
# 3. Panel b: break-even frontier where the DiD equals zero, G_T* = 431.5 + 0.1185 G_C; shaded = allocations admissible under set A1 (allocated total 656) and set C (comparison share at most 18/96).
fig,axs=plt.subplots(1,2,figsize=(7.2,3.3),gridspec_kw=dict(width_ratios=[1,1.1]))
ax=axs[0]; labs=['U. Recorded sales only','A0. Programme total (793)','A1. + LGA allocation (656)','B. + LGA totals','C. + eligibility','D. + timing','E. + institutional','F. E + coverage cap']
thM=th0-78*k/NT+18*k/NC
FB=pickle.load(open(B+'data/final_bounds.pkl','rb')); BN['U']={'min':{'theta':FB['RES'][('M3. 96 locality-validated matches','U')]['lo']},'max':{'theta':FB['RES'][('M3. 96 locality-validated matches','U')]['hi']}}
for i,(s,l) in enumerate(zip(['U','A0','A1','B','C','D','E','F'],labs)):
    y=len(labs)-1-i; ax.plot([BN[s]['min']['theta'],BN[s]['max']['theta']],[y,y],color='#1F4E79',lw=3,solid_capstyle='butt')
ax.plot([thM]*len(labs),range(len(labs)),'o',color='#B35806',ms=3.5,label='Matched acquisitions removed')
ax.axvline(0,color='#6B6B6B',ls='--',lw=0.8); ax.set_yticks(range(len(labs))[::-1]); ax.set_yticklabels(labs); ax.tick_params(axis='y',length=0)
ax.set_xlabel('DiD, sales per 1,000 parcels per quarter'); ax.set_title('Every identified set includes zero',loc='left')
ax.legend(loc='lower left',fontsize=7,bbox_to_anchor=(0,-0.03)); ax.set_ylim(-1.2,len(labs)-0.5); ax.margins(x=0.05)
ax=axs[1]; GT=np.linspace(78,669,400)
up1=np.minimum(656-GT,2955); upC=np.minimum(up1,GT*18/78)
ax.fill_between(GT,18,np.maximum(up1,18),color='#B35806',alpha=0.15,lw=0,label='Admissible, set A1')
ax.fill_between(GT,18,np.maximum(upC,18),color='#1F4E79',alpha=0.3,lw=0,label='Admissible, set C')
GC=np.linspace(0,600,10); ax.plot((th0+GC*k/NC)*NT/k,GC,color='black',lw=1.4,label='Private response = 0')
ax.plot(78,18,'o',color='#B35806',ms=4); ax.annotate('Matched (78, 18)',(78,18),xytext=(95,140),fontsize=7,arrowprops=dict(arrowstyle='-',lw=0.6,color='#6B6B6B'))
ax.text(380,560,'positive',fontsize=7,ha='right'); ax.text(540,560,'negative',fontsize=7,ha='left')
ax.set_xlim(60,800); ax.set_ylim(0,600)
ax.set_xlabel('Government purchases in buyback zones, G\u1d40'); ax.set_ylabel('Purchases in comparison zones, G\u1d9c')
ax.set_title(f"Break-even frontier: {BN['A1']['frontier']['min']['GT']:.0f}\u2013{BN['A0']['frontier']['max']['GT']:.0f} purchases",loc='left'); ax.legend(loc='center right',fontsize=7,bbox_to_anchor=(1.0,0.55))
panel_letter(axs[0],'a',dx=-0.7,dy=1.04); panel_letter(axs[1],'b',dx=-0.22,dy=1.04)
fig.tight_layout(w_pad=1.2)
p=B+'figs/Figure9_bounds_frontier.png'; fig.savefig(p); check_figure(fig,p,final_width_in=7.2,min_pt=7); plt.close(fig)