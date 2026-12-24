import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
if 'X3' not in globals(): exec(COMMON, globals())
try:
    pass
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
os.makedirs(B+'rev45/figs',exist_ok=True)
NAVY='#1F3A68'; GREY='#8C8C8C'; DARK='#333333'; FOC=NAVY; CMP=GREY
apply_figure_style(sizes=(9,8,7))
# Methods: Figure1_conceptual_framework.png
# 1. Schematic of the study's causal chain and hypotheses; no data are plotted.
fig,ax=plt.subplots(figsize=(7.2,4.4)); ax.set_xlim(0,100); ax.set_ylim(0,76); ax.axis('off')
def box(x,y,w,h,title,body,fc,ec):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.3,rounding_size=1.2',fc=fc,ec=ec,lw=1.1))
    ax.text(x+w/2,y+h-1.6,title,ha='center',va='top',fontsize=9,fontweight='bold',color=ec if ec!=GREY else DARK)
    ax.text(x+w/2,y+h-6.6,body,ha='center',va='top',fontsize=8,color=DARK,linespacing=1.3)
def arr(p0,p1,col=GREY,ls='-',lw=1.1):
    ax.add_patch(FancyArrowPatch(p0,p1,arrowstyle='-|>',mutation_scale=11,lw=lw,color=col,ls=ls,shrinkA=0,shrinkB=0))
def hlab(x,y,t): ax.text(x,y,t,fontsize=8,color='white',ha='center',va='center',fontweight='bold',bbox=dict(boxstyle='round,pad=0.3',fc=NAVY,ec=NAVY))
box(0.8,40,19,17,'Flood shock','Feb–Mar 2022\nrecord Wilsons and\nRichmond floods','#EEF2F8',NAVY)
box(28,56,27,17,'Risk designation','Flood exposure;\nResilient Homes\npriority zones P1–P4','#EEF2F8',NAVY)
box(28,24,27,17,'Public acquisition','Voluntary buyback at\npre-flood value,\noffers from Feb 2023','#EEF2F8',NAVY)
box(70,56,29,17,'Observed sale prices','All recorded sales,\nincluding inferred\ngovernment purchases','#F5F5F5',GREY)
box(70,24,29,17,'Transaction volume','Sales per 1,000 parcels,\nbuyback zones vs\nrest of the town','#F5F5F5',GREY)
arr((20.4,52),(27.6,62)); arr((20.4,45),(27.6,35)); arr((41.5,55.6),(41.5,41.4))
arr((55.4,64.5),(69.6,64.5),NAVY,lw=1.6); arr((55.4,32.5),(69.6,32.5),NAVY,lw=1.6)
hlab(62.5,68.6,'H2 (−)'); hlab(62.5,36.6,'H1 (+)')
box(14,1,40,14,'H3  Mechanism','Acquisitions contribute: larger in P1–2;\nsmaller once matched buybacks removed','#FFFFFF',NAVY)
box(64,1,35,14,'H4  Timing','Starts with the offers;\npeaks, then declines from its peak','#FFFFFF',NAVY)
arr((55,10),(61,31.6),NAVY,ls=(0,(3,2))); arr((66,15.4),(64.5,31.6),NAVY,ls=(0,(3,2)))
ax.text(84.5,48.5,'Primary outcome: turnover\nComplementary: prices',ha='center',va='center',fontsize=8,style='italic',color=DARK)
fig.savefig(B+'rev45/figs/Figure1_conceptual_framework.png'); check_figure(fig,B+'rev45/figs/Figure1_conceptual_framework.png',final_width_in=7.2,min_pt=7); plt.close(fig)
# Boundary figure (now Figure 6)
BD=pickle.load(open(B+'rev43/data/res_b.pkl','rb'))['BD']; hs=[100,250,500]
# Methods: Figure6_boundary_design.png
# 1. Parcels within 100, 250 or 500 m of a parcel of opposite treatment status (P1-3 vs P4/outside) in the same town; each parcel assigned to a 500 m boundary segment located at the midpoint to its nearest opposite parcel; segments with both sides retained.
# 2. Turnover: Poisson pseudo-maximum-likelihood, unit and town-by-quarter fixed effects, log parcels as offset. Price: OLS of log price with unit, town-by-half-year and segment-by-period fixed effects.
# 3. Points are buyback-side x period effects converted to per cent, 100(exp(b) - 1); bars are 95% intervals clustered by boundary segment.
fig,axs=plt.subplots(1,2,figsize=(7.2,3.1))
for ax,(m,tt,yl) in zip(axs,[('T','Turnover rises at every bandwidth','Change in sales rate (%)'),('P','Price differences narrow near the boundary','Change in sale price (%)')]):
    ax.axhline(0,color='#6B6B6B',lw=0.8)
    for v,c,mk,off,lab in [('hF',CMP,'s',-0.22,'Post-flood (2022)'),('hO','#7A93BF','^',0,'Offer phase (2023H1)'),('hC',FOC,'o',0.22,'Buyback era (2023H2–2025)')]:
        b=np.array([BD[f'{m}_b{h}']['b'][X3.index(v)] for h in hs]); se=np.array([BD[f'{m}_b{h}']['se'][X3.index(v)] for h in hs])
        pc=100*(np.exp(b)-1); lo=100*(np.exp(b-1.96*se)-1); hi=100*(np.exp(b+1.96*se)-1)
        ax.errorbar(np.arange(3)+off,pc,yerr=[pc-lo,hi-pc],fmt=mk,color=c,ms=4.5,lw=1.1,capsize=0,label=lab)
    ax.set_xticks(range(3)); ax.set_xticklabels(['100 m','250 m','500 m']); ax.set_xlabel('Bandwidth from boundary'); ax.set_ylabel(yl); ax.set_title(tt,loc='left'); ax.set_xlim(-0.5,2.5)
hd,lb=axs[0].get_legend_handles_labels(); fig.legend(hd,lb,loc='lower center',ncol=3,fontsize=8,bbox_to_anchor=(0.5,-0.01))
panel_letter(axs[0],'a',dx=-0.24); panel_letter(axs[1],'b',dx=-0.24)
fig.subplots_adjust(wspace=0.36,bottom=0.27)
fig.savefig(B+'rev45/figs/Figure6_boundary_design.png'); check_figure(fig,B+'rev45/figs/Figure6_boundary_design.png',final_width_in=7.2,min_pt=7); plt.close(fig)
# JSON for v5
a=pickle.load(open(B+'rev43/data/res_v5a.pkl','rb')); ZE=pickle.load(open(B+'rev43/data/res_v5_zoneedge.pkl','rb'))
def st(p): return '***' if p<0.01 else '**' if p<0.05 else '*' if p<0.1 else ''
def col(r):
    out={}
    for k in X3:
        i=r['xs'].index(k); out[k]=[f"{r['b'][i]:.3f}{st(r['p'][i])}",f"({r['se'][i]:.3f})"]
    out['pct']=f"{100*(np.exp(r['b'][2])-1):.1f}"; out['n']=f"{r['n']:,}"; out['ncl']=str(r['ncl'])
    return out
K5={k:col(v) for k,v in ZE.items() if isinstance(v,dict)}
K5['segs']={h:ZE[f'segs{h}'] for h in [100,250,500]}; K5['parc']={h:ZE[f'parc{h}'] for h in [100,250,500]}
K5['EQ5']={k:dict(b=f"{v['b']:.1f}",ci=f"[{v['lo']:.1f}, {v['hi']:.1f}]",p=f"{v['p']:.3f}") for k,v in a['EQ5'].items()}
K5['FALS']=[dict(dl=r['dl'],pi=f"{r['pi']:.3f}",ci=f"[{r['lo']:.3f}, {r['hi']:.3f}]") for r in a['FALS']]
K5['RECON']=a['RECON']
json.dump(K5,open(B+'rev45/tables_v5.json','w'),indent=1,default=str); print(K5['FALS'],K5['EQ5'])