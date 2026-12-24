apply_figure_style(sizes=(9,8,7))
# Methods: Figure7_boundary_design.png
# 1. Parcels within 100, 250 or 500 m of a parcel of opposite treatment status (P1-3 vs P4/outside) in the same town; each parcel assigned to a 500 m boundary segment located at the midpoint to its nearest opposite parcel.
# 2. Units are segment x side; segments with both sides retained.
# 3. Turnover: Poisson pseudo-maximum-likelihood, unit and town-by-quarter fixed effects, log parcels as offset. Price: OLS of log price with unit, town-by-half-year and segment-by-period fixed effects.
# 4. Points are buyback-zone x period effects converted to per cent, 100(exp(b) - 1); bars are 95% intervals clustered by boundary segment.
fig,axs=plt.subplots(1,2,figsize=(7.2,3.1))
for ax,(m,tt,yl) in zip(axs,[('T','Turnover rises at every bandwidth','Change in sales rate (%)'),('P','Price gap vanishes near the boundary','Change in sale price (%)')]):
    ax.axhline(0,color='#6B6B6B',lw=0.8)
    for v,c,mk,off,lab in [('hF',CMP,'s',-0.22,'Post-flood (2022)'),('hO','#7A93BF','^',0,'Offer phase (2023H1)'),('hC',FOC,'o',0.22,'Buyback era (2023H2–2025)')]:
        b=np.array([BD[f'{m}_b{h}']['b'][X3.index(v)] for h in hs]); se=np.array([BD[f'{m}_b{h}']['se'][X3.index(v)] for h in hs])
        pc=100*(np.exp(b)-1); lo=100*(np.exp(b-1.96*se)-1); hi=100*(np.exp(b+1.96*se)-1)
        ax.errorbar(np.arange(3)+off,pc,yerr=[pc-lo,hi-pc],fmt=mk,color=c,ms=4.5,lw=1.1,capsize=0,label=lab)
    ax.set_xticks(range(3)); ax.set_xticklabels(['100 m','250 m','500 m']); ax.set_xlabel('Bandwidth from boundary'); ax.set_ylabel(yl); ax.set_title(tt,loc='left'); ax.set_xlim(-0.5,2.5)
hd,lb=axs[0].get_legend_handles_labels(); fig.legend(hd,lb,loc='lower center',ncol=3,fontsize=8,bbox_to_anchor=(0.5,-0.01))
panel_letter(axs[0],'a',dx=-0.24); panel_letter(axs[1],'b',dx=-0.24)
fig.subplots_adjust(wspace=0.36,bottom=0.27)
fig.savefig(B+'rev43/figs/Figure7_boundary_design.png'); check_figure(fig,B+'rev43/figs/Figure7_boundary_design.png',final_width_in=7.2,min_pt=7); plt.close(fig)

# Figure 5 updated forest
v2=pickle.load(open(B+'rev42/data/results.pkl','rb'))['RES']; RA=pickle.load(open(B+'rev43/data/res_a.pkl','rb'))['RA']
ALL=dict(v2); ALL.update({k:v for k,v in RA.items()}); ALL.update(BD)
# Methods: Figure5_robustness.png
# 1. Buyback-era (2023Q3-2025Q4) difference-in-differences estimates for buyback zones (P1-3) from every specification in Tables 3-6.
# 2. Turnover: Poisson pseudo-maximum-likelihood with cell (or segment-side) and town-by-quarter fixed effects; price: OLS of log price with cell, property or segment-side and town-by-half-year fixed effects.
# 3. Converted to per cent as 100(exp(b) - 1); bars are 95% intervals clustered by cell, 5 km block or boundary segment as stated in the tables.
# 4. Diamonds mark specifications that change the comparison group or add physical controls; squares mark the corrected matched-buyback exclusions.
specs=[('Baseline','base'),('Excl. 96 valid matched buybacks','excl96'),('Excl. 77 strict matched buybacks','excl74'),('Drop Lismore','dropLis'),('Drop Casino','dropCas'),('Drop Woodburn/Coraki','dropWoo'),
       ('Drop 2020','no2020'),('Comparison: P4 only','p4'),('Boundary 100 m','b100'),('Boundary 250 m','b250'),('Boundary 500 m','b500'),('Grid 500 m','g500'),('Grid 2 km','g2000'),
       ('5 km block clusters','blk'),('Repeat sales','rs'),('Lismore + elevation','lisel')]
fig,axs=plt.subplots(1,2,figsize=(7.2,4.6),sharey=True); yy=np.arange(len(specs))[::-1]
for ax,(m,tt,xl) in zip(axs,[('T','Turnover rises in every specification','Buyback-era change in sales rate (%)'),('P','Price discount is not buyback-specific','Buyback-era change in sale price (%)')]):
    ax.axvline(0,color='#6B6B6B',lw=0.8)
    for y,(nm,k) in zip(yy,specs):
        r=ALL.get(f'{m}_{k}')
        if r is None: ax.text(0,y,'n.a.',fontsize=7,color='#6B6B6B',ha='center',va='center'); continue
        i=r['xs'].index('hC'); b,se=r['b'][i],r['se'][i]
        pc=100*(np.exp(b)-1); lo=100*(np.exp(b-1.96*se)-1); hi=100*(np.exp(b+1.96*se)-1)
        if k in ('p4','b100','b250','b500','lisel'): c,mk='#6B6B6B','D'
        elif k in ('excl96','excl74'): c,mk='#2E7D32','s'
        elif k=='base': c,mk=FOC,'o'
        else: c,mk='#4A6FA5','o'
        ax.errorbar(pc,y,xerr=[[pc-lo],[hi-pc]],fmt=mk,color=c,ms=4,lw=1,capsize=0)
    ax.set_title(tt,loc='left'); ax.set_xlabel(xl); ax.margins(x=0.05)
axs[0].set_yticks(yy); axs[0].set_yticklabels([s[0] for s in specs]); axs[0].tick_params(axis='y',length=0)
panel_letter(axs[0],'a',dx=-0.06,dy=1.03); panel_letter(axs[1],'b',dx=-0.06,dy=1.03)
fig.subplots_adjust(wspace=0.12)
fig.savefig(B+'rev43/figs/Figure5_robustness.png'); check_figure(fig,B+'rev43/figs/Figure5_robustness.png',final_width_in=7.2,min_pt=7); plt.close(fig)