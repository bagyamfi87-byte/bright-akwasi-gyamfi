import os, numpy as np, pandas as pd
pass
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
apply_figure_style(sizes=(9,8,7))
D='rev47/data/'
Rd=pd.read_csv(D+'honestdid_RM_grid.csv'); Rw=pd.read_csv(D+'honestdid_RM_widegrid.csv')
m=Rd.merge(Rw,on=['nm','tg','M'],suffixes=('_d','_w'))
lim=m.groupby(['nm','tg']).apply(lambda g: max(g.lb_d.abs().max(),g.ub_d.abs().max())).rename('lim').reset_index(); m=m.merge(lim,on=['nm','tg'])
m['lb']=np.where(np.isclose(m.lb_d.abs(),m.lim),m.lb_w,m.lb_d); m['ub']=np.where(np.isclose(m.ub_d.abs(),m.lim),m.ub_w,m.ub_d)
m[['nm','tg','M','lb','ub']].to_csv(D+'honestdid_RM_merged.csv',index=False); print(m[['nm','tg','M','lb','ub']].round(2).to_string())
RM=m; SD=pd.read_csv(D+'honestdid_SD.csv'); OR=pd.read_csv(D+'honestdid_original.csv'); BK=pd.read_csv(D+'honestdid_RM_breakdown.csv')
# Methods: Figure8_honestdid.png
# 1. Half-year PPML event study of buyback-zone turnover (cell and town-by-quarter fixed effects, cell-clustered covariance), reference 2021H2; all pre-periods and with 2020 dropped.
# 2. Sensitivity intervals from the HonestDiD R package (v0.2.8, Rambachan and Roth 2023), built from its GitHub source.
# 3. Top: relative-magnitude restriction, C-LF 95% intervals for each Mbar; endpoints from the default grid, or from a +/-25 log-point grid where the default grid was reached. Bottom: smoothness restriction, FLCI 95% intervals.
# 4. Targets: average effect 2023H2-2025H2 (left) and 2023H2 peak (right), log points; "Orig." is the conventional 95% interval (dashed).
fig,axs=plt.subplots(2,2,figsize=(7.2,5.6))
cols={'full':'#1F4E79','nocovid':'#B35806'}; lab={'full':'All pre-periods','nocovid':'2020 excluded'}
for c,(tg,ttl) in enumerate([('avg','Average effect, 2023H2–2025H2'),('peak','Peak effect, 2023H2')]):
    for r,(kind,df,xl) in enumerate([('RM',RM,'M\u0304 (relative magnitudes)'),('SD',SD[SD.method=='FLCI'],'M (smoothness, log points per half-year\u00b2)')]):
        ax=axs[r,c]; txt=[]
        for j,nm in enumerate(['full','nocovid']):
            g=df[(df.nm==nm)&(df.tg==tg)]; o=OR[(OR.nm==nm)&(OR.tg==tg)].iloc[0]; x=np.arange(len(g))+1; off=(j-0.5)*0.18
            ax.vlines(x+off,g.lb,g.ub,color=cols[nm],lw=1.4); ax.vlines([off],[o.lb],[o.ub],color=cols[nm],lw=1.4,linestyles='dashed')
            if kind=='RM': txt.append(f"{lab[nm]}: {BK[(BK.nm==nm)&(BK.tg==tg)].iloc[0].brk_lo:.2f}")
        ax.axhline(0,color='#6B6B6B',lw=0.8,ls='--'); ax.set_xticks(np.arange(len(g)+1)); ax.set_xticklabels(['Orig.']+[f'{v:g}' for v in g['M']])
        ax.set_xlabel(xl); ax.margins(x=0.04)
        if kind=='RM': ax.text(0.02,0.97,'Breakdown M\u0304\n'+'\n'.join(txt),transform=ax.transAxes,fontsize=7,va='top',ha='left')
        if r==0: ax.set_title(ttl,loc='left')
axs[0,0].set_ylim(-12.5,17); axs[0,1].set_ylim(-7.5,13)
for r in range(2): axs[r,0].set_ylabel('Effect, log points (95% CI)')
hd=[Line2D([0],[0],color=cols[n],lw=1.4) for n in ['full','nocovid']]+[Line2D([0],[0],color='#6B6B6B',lw=1.4,ls='--')]
fig.legend(hd,[lab['full'],lab['nocovid'],'Conventional interval (Orig.)'],loc='lower center',ncol=3,fontsize=7,bbox_to_anchor=(0.5,0))
for a,l in zip(axs.flat,'abcd'): panel_letter(a,l,dx=-0.17,dy=1.03)
fig.tight_layout(rect=(0,0.04,1,1))
p='rev47/figs/Figure8_honestdid.png'; fig.savefig(p); check_figure(fig,p,final_width_in=7.2,min_pt=7); plt.close(fig)