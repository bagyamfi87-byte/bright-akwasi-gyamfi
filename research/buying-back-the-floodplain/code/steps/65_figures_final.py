import os, pickle, numpy as np, pandas as pd
pass
import matplotlib.pyplot as plt, matplotlib.patches as mp
apply_figure_style(sizes=(9,8,7))
FOC='#1F3A68'; ORG='#B35806'
# ---------------- Figure 3
ES=pd.read_csv('rev41/data/event_study_turnover_price.csv'); x=ES.hb.values; lbl=ES.label.values
# Methods: Figure3_event_study.png
# 1. Residential sales (price >= $50k) 2019-2025 in 1 km grid cells (>= 10 parcels) of Lismore, Casino, Woodburn/Coraki and Ballina; treated cells are buyback zones (P1-3), comparison cells P4 and outside zones in the same town.
# 2. Panel a: Poisson pseudo-maximum-likelihood of sales per cell-quarter on treated-by-half-year indicators, cell and town-by-quarter fixed effects, log parcels as offset.
# 3. Panel b: OLS of log sale price on the same indicators, cell and town-by-half-year fixed effects.
# 4. Coefficients relative to 2021H2; bars are 95% confidence intervals clustered by cell; pre-flood joint Wald tests p = 0.129 (turnover) and 0.285 (price), as in Table 2.
fig,axs=plt.subplots(1,2,figsize=(7.2,3.0))
for ax,(cb,cs,yl,tt,ptxt) in zip(axs,[('turn_b','turn_se','Effect on log sales rate','Turnover rises once offers begin','Pre-flood joint test\np = 0.129'),
                                ('price_b','price_se','Effect on log sale price','Price discount opens at the flood','Pre-flood joint test\np = 0.285')]):
    ax.axvspan(2.5,7.5,color='#ECECEC',lw=0,zorder=0); ax.axhline(0,color='#6B6B6B',lw=0.8)
    ax.axvline(-0.5,color='#6B6B6B',ls='--',lw=0.8); ax.axvline(1.62,color=ORG,ls=':',lw=1.2)
    pre_=x<0
    ax.errorbar(x[pre_],ES[cb][pre_],yerr=1.96*ES[cs][pre_],fmt='o',mfc='white',mec=FOC,color=FOC,ms=4,lw=1,capsize=0)
    ax.errorbar(x[~pre_],ES[cb][~pre_],yerr=1.96*ES[cs][~pre_],fmt='o',color=FOC,ms=4,lw=1,capsize=0)
    ax.set_xticks(x[::2]); ax.set_xticklabels(lbl[::2],rotation=45,ha='right')
    ax.set_ylabel(yl); ax.set_title(tt,loc='left'); ax.margins(x=0.04)
axs[0].text(0.03,0.97,'Pre-flood joint test\np = 0.129',transform=axs[0].transAxes,fontsize=7,color='#4D4D4D',va='top')
axs[1].text(0.03,0.04,'Pre-flood joint test\np = 0.285',transform=axs[1].transAxes,fontsize=7,color='#4D4D4D',va='bottom')
axs[0].set_ylim(-1.4,2.2); axs[1].set_ylim(-0.8,0.45)
hd=[plt.Line2D([],[],color='#6B6B6B',ls='--',lw=0.8),plt.Line2D([],[],color=ORG,ls=':',lw=1.2),mp.Patch(color='#ECECEC')]
fig.legend(hd,['Flood (Feb 2022)','First buyback offers (Feb 2023)','Buyback era (Jul 2023–)'],loc='lower center',ncol=3,fontsize=8,bbox_to_anchor=(0.5,-0.01))
panel_letter(axs[0],'a',dx=-0.24); panel_letter(axs[1],'b',dx=-0.24)
fig.subplots_adjust(wspace=0.36,bottom=0.3)
fig.savefig('Figure3_event_study.png'); check_figure(fig,'Figure3_event_study.png',final_width_in=7.2,min_pt=7); plt.close(fig)
# ---------------- Figure 6
B='rev47/'
Y=pickle.load(open(B+'data/yellow_part1.pkl','rb')); BN=Y['BN']; th0=Y['th0']; NT=3068; NC=25886; k=1000/12
FB=pickle.load(open(B+'data/final_bounds.pkl','rb')); nT,nC=FB['nT'],FB['nC']
U=FB['RES'][('M3. 96 locality-validated matches','U')]; BN['U']={'min':{'theta':U['lo']},'max':{'theta':U['hi']}}
# Methods: Figure6_bounds_frontier.png
# 1. Estimand: DiD in sales per 1,000 parcels per quarter (buyback zones, priority 1-3, 3,068 parcels, 649 sales in 2023-25; comparison zones 25,886 parcels, 2,786 sales), 2023-25 vs 2019-21, after removing G_T and G_C government purchases.
# 2. Panel a: identified sets from linear programming (continuous relaxation) under set U (recorded sales only) and cumulative sets A0-F; dot = matched acquisitions removed (78, 18).
# 3. Panel b: break-even frontier G_T* = 430.9 + 0.1185 G_C; shaded = allocations admissible under A1 (allocated total 656) and under A1 with the comparison-share cap G_C <= (18/78) G_T.
fig,axs=plt.subplots(1,2,figsize=(7.2,3.3),gridspec_kw=dict(width_ratios=[1,1.1]))
ax=axs[0]; labs=['U. Recorded sales only','A0. + programme total (793)','A1. + LGA allocation (656)','B. + LGA-specific totals','C. + comparison-share cap','D. + offer timing','E. + auxiliary exclusions','F. E + coverage cap']
thM=th0-78*k/NT+18*k/NC
for i,s in enumerate(['U','A0','A1','B','C','D','E','F']):
    y=len(labs)-1-i; ax.plot([BN[s]['min']['theta'],BN[s]['max']['theta']],[y,y],color='#1F4E79',lw=3,solid_capstyle='butt')
ax.plot([thM]*len(labs),range(len(labs)),'o',color=ORG,ms=3.5,label='Matched acquisitions removed')
ax.axvline(0,color='#6B6B6B',ls='--',lw=0.8); ax.set_yticks(range(len(labs))[::-1]); ax.set_yticklabels(labs); ax.tick_params(axis='y',length=0)
ax.set_xlabel('DiD, sales per 1,000 parcels per quarter'); ax.set_title('Every identified set includes zero',loc='left')
ax.legend(loc='lower left',fontsize=7,bbox_to_anchor=(0,-0.03)); ax.set_ylim(-1.2,len(labs)-0.5); ax.margins(x=0.05)
ax=axs[1]; GT=np.linspace(78,nT,400)
up1=np.minimum(655.75-GT,nC); upC=np.minimum(up1,GT*18/78)
ax.fill_between(GT,18,np.maximum(up1,18),color=ORG,alpha=0.15,lw=0,label='Admissible, set A1')
ax.fill_between(GT,18,np.maximum(upC,18),color='#1F4E79',alpha=0.3,lw=0,label='A1 + comparison-share cap')
GC=np.linspace(0,600,10); ax.plot((th0+GC*k/NC)*NT/k,GC,color='black',lw=1.4,label='Private-turnover contrast = 0')
ax.plot(78,18,'o',color=ORG,ms=4); ax.annotate('Matched (78, 18)',(78,18),xytext=(95,140),fontsize=7,arrowprops=dict(arrowstyle='-',lw=0.6,color='#6B6B6B'))
ax.text(380,560,'positive',fontsize=7,ha='right'); ax.text(540,560,'negative',fontsize=7,ha='left')
ax.set_xlim(60,700); ax.set_ylim(0,600)
ax.set_xlabel('Government purchases in buyback zones, G\u1d40'); ax.set_ylabel('Purchases in comparison zones, G\u1d9c')
ax.set_title(f"Break-even under sets A0\u2013F: {BN['A1']['frontier']['min']['GT']:.0f}\u2013{BN['A0']['frontier']['max']['GT']:.0f}",loc='left'); ax.legend(loc='center right',fontsize=7,bbox_to_anchor=(1.0,0.55))
panel_letter(axs[0],'a',dx=-0.7,dy=1.04); panel_letter(axs[1],'b',dx=-0.22,dy=1.04)
fig.tight_layout(w_pad=1.2)
fig.savefig('Figure6_bounds_frontier.png'); check_figure(fig,'Figure6_bounds_frontier.png',final_width_in=7.2,min_pt=7); plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(7.2,3.7),gridspec_kw=dict(width_ratios=[1,1.1]))
ax=axs[0]
for i,s in enumerate(['U','A0','A1','B','C','D','E','F']):
    y=len(labs)-1-i; ax.plot([BN[s]['min']['theta'],BN[s]['max']['theta']],[y,y],color='#1F4E79',lw=3,solid_capstyle='butt')
ax.plot([thM]*len(labs),range(len(labs)),'o',color=ORG,ms=3.5,label='Matched acquisitions removed')
ax.axvline(0,color='#6B6B6B',ls='--',lw=0.8); ax.set_yticks(range(len(labs))[::-1]); ax.set_yticklabels(labs); ax.tick_params(axis='y',length=0)
ax.set_xlabel('DiD, sales per 1,000 parcels per quarter'); ax.set_title('Every identified set includes zero',loc='left')
ax.legend(loc='upper center',fontsize=7,bbox_to_anchor=(0.5,-0.2)); ax.set_ylim(-0.6,len(labs)-0.5); ax.margins(x=0.05)
ax=axs[1]
ax.fill_between(GT,18,np.maximum(up1,18),color=ORG,alpha=0.15,lw=0,label='Admissible, set A1')
ax.fill_between(GT,18,np.maximum(upC,18),color='#1F4E79',alpha=0.3,lw=0,label='A1 + comparison-share cap')
ax.plot((th0+GC*k/NC)*NT/k,GC,color='black',lw=1.4,label='Private-turnover contrast = 0')
ax.plot(78,18,'o',color=ORG,ms=4); ax.annotate('Matched (78, 18)',(78,18),xytext=(95,140),fontsize=7,arrowprops=dict(arrowstyle='-',lw=0.6,color='#6B6B6B'))
ax.text(380,560,'positive',fontsize=7,ha='right'); ax.text(540,560,'negative',fontsize=7,ha='left')
ax.set_xlim(60,700); ax.set_ylim(0,600)
ax.set_xlabel('Government purchases in buyback zones, G\u1d40'); ax.set_ylabel('Purchases in comparison zones, G\u1d9c')
ax.set_title(f"Break-even under sets A0\u2013F: {BN['A1']['frontier']['min']['GT']:.0f}\u2013{BN['A0']['frontier']['max']['GT']:.0f}",loc='left')
ax.legend(loc='upper center',fontsize=7,bbox_to_anchor=(0.5,-0.2),ncol=1)
panel_letter(axs[0],'a',dx=-0.7,dy=1.04); panel_letter(axs[1],'b',dx=-0.22,dy=1.04)
fig.tight_layout(w_pad=1.2)
fig.savefig('Figure6_bounds_frontier.png'); check_figure(fig,'Figure6_bounds_frontier.png',final_width_in=7.2,min_pt=7); plt.close(fig)