import matplotlib.pyplot as plt, matplotlib.patches as mp
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
if 'REC' not in globals(): exec(COMMON, globals())
try:
    pass
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
NAVY='#1F3A68'; GREY='#8C8C8C'; DARK='#333333'; FOC=NAVY; CMP=GREY; ORG='#B35806'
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
box(28,56,27,17,'Risk designation','Resilient Homes\npriority zones P1–P4\n(June 2023)','#EEF2F8',NAVY)
box(28,24,27,17,'Public acquisition','Voluntary buyback at\npre-flood value,\noffers from Feb 2023','#EEF2F8',NAVY)
box(70,56,29,17,'Private market value','Price of homes sold,\nbuyback zones vs\nrest of the town','#F5F5F5',GREY)
box(70,24,29,17,'Transaction volume','Sales per 1,000 parcels,\nbuyback zones vs\nrest of the town','#F5F5F5',GREY)
arr((20.4,52),(27.6,62)); arr((20.4,45),(27.6,35)); arr((41.5,55.6),(41.5,41.4))
arr((55.4,64.5),(69.6,64.5),NAVY,lw=1.6); arr((55.4,32.5),(69.6,32.5),NAVY,lw=1.6)
hlab(62.5,68.6,'H2 (−)'); hlab(62.5,36.6,'H1 (+)')
box(14,1,40,14,'H3  Mechanism','Largest in P1–2; smaller once\nmatched buybacks are removed','#FFFFFF',NAVY)
box(64,1,35,14,'H4  Timing','Starts with the offers;\nfades as the programme closes','#FFFFFF',NAVY)
arr((55,10),(61,31.6),NAVY,ls=(0,(3,2))); arr((66,15.4),(64.5,31.6),NAVY,ls=(0,(3,2)))
ax.text(84.5,48.5,'Flood exposure lowers prices;\nthe programme adds turnover',ha='center',va='center',fontsize=8,style='italic',color=DARK)
fig.savefig(B+'rev43/figs/Figure1_conceptual_framework.png'); check_figure(fig,B+'rev43/figs/Figure1_conceptual_framework.png',final_width_in=7.2,min_pt=7); plt.close(fig)

# Figure 7 boundary design
BD=pickle.load(open(B+'rev43/data/res_b.pkl','rb'))['BD']
# Methods: Figure7_boundary_design.png
# 1. Parcels within 100, 250 or 500 m of a parcel of opposite treatment status (P1-3 vs P4/outside) in the same town; each parcel assigned to a 500 m boundary segment located at the midpoint to its nearest opposite parcel.
# 2. Units are segment x side; segments with both sides retained.
# 3. Turnover: Poisson pseudo-maximum-likelihood, unit and town-by-quarter fixed effects, log parcels as offset. Price: OLS of log price with unit, town-by-half-year and segment-by-period fixed effects.
# 4. Points are buyback-zone x period effects converted to per cent, 100(exp(b) - 1); bars are 95% intervals clustered by boundary segment.
fig,axs=plt.subplots(1,2,figsize=(7.2,3.0),sharex=True)
hs=[100,250,500]
for ax,(m,tt,yl) in zip(axs,[('T','Turnover rises at every bandwidth','Change in sales rate (%)'),('P','Price gap vanishes near the boundary','Change in sale price (%)')]):
    ax.axhline(0,color='#6B6B6B',lw=0.8)
    for j,(v,c,mk,off,lab) in enumerate([('hF',CMP,'s',-14,'Post-flood'),('hO','#7A93BF','^',0,'Offer phase'),('hC',FOC,'o',14,'Buyback era')]):
        b=np.array([BD[f'{m}_b{h}']['b'][X3.index(v)] for h in hs]); se=np.array([BD[f'{m}_b{h}']['se'][X3.index(v)] for h in hs])
        pc=100*(np.exp(b)-1); lo=100*(np.exp(b-1.96*se)-1); hi=100*(np.exp(b+1.96*se)-1)
        ax.errorbar(np.array(hs)+off*np.array([1,2.5,5])/5,pc,yerr=[pc-lo,hi-pc],fmt=mk,color=c,ms=4,lw=1,capsize=0,label=lab)
    ax.set_xticks(hs); ax.set_xticklabels(['100 m','250 m','500 m']); ax.set_xlabel('Bandwidth from boundary'); ax.set_ylabel(yl); ax.set_title(tt,loc='left'); ax.margins(x=0.08)
axs[0].legend(loc='upper left',fontsize=7)
panel_letter(axs[0],'a',dx=-0.24); panel_letter(axs[1],'b',dx=-0.24)
fig.subplots_adjust(wspace=0.36)
fig.savefig(B+'rev43/figs/Figure7_boundary_design.png'); check_figure(fig,B+'rev43/figs/Figure7_boundary_design.png',final_width_in=7.2,min_pt=7); plt.close(fig)