import matplotlib.pyplot as plt, matplotlib.patches as mp
try:
    pass
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(sizes=(9,8,7)); os.makedirs('rev42/figs',exist_ok=True)
FOC='#1F3A68'; CMP='#8C8C8C'; ORG='#B35806'
ES=pd.read_csv('rev41/data/event_study_turnover_price.csv'); x=ES.hb.values; lbl=ES.label.values
# Methods: Figure4_event_study.png
# 1. Residential sales (price >= $50k) 2019-2025 in 1 km grid cells (>= 10 parcels) of Lismore, Casino, Woodburn/Coraki and Ballina; treated cells are buyback zones (P1-3), comparison cells P4 and outside zones in the same town.
# 2. Panel a: Poisson pseudo-maximum-likelihood of sales per cell-quarter on treated-by-half-year indicators, cell and town-by-quarter fixed effects, log parcels as offset.
# 3. Panel b: OLS of log sale price on the same indicators, cell and town-by-half-year fixed effects.
# 4. Coefficients relative to 2021H2; bars are 95% confidence intervals clustered by cell.
# 5. Dashed line: February 2022 flood; dotted line: first buyback offers (16 Feb 2023); shaded span: buyback era (July 2023 onward).
fig,axs=plt.subplots(1,2,figsize=(7.2,3.0))
for ax,(cb,cs,yl,tt,ptxt) in zip(axs,[('turn_b','turn_se','Effect on log sales rate','Turnover rises once offers begin','Pre-flood joint test p = 0.10'),
                                ('price_b','price_se','Effect on log sale price','Price discount opens at the flood','Pre-flood joint test p = 0.21')]):
    ax.axvspan(2.5,7.5,color='#ECECEC',lw=0,zorder=0); ax.axhline(0,color='#6B6B6B',lw=0.8)
    ax.axvline(-0.5,color='#6B6B6B',ls='--',lw=0.8); ax.axvline(1.62,color=ORG,ls=':',lw=1.2)
    pre_=x<0
    ax.errorbar(x[pre_],ES[cb][pre_],yerr=1.96*ES[cs][pre_],fmt='o',mfc='white',mec=FOC,color=FOC,ms=4,lw=1,capsize=0)
    ax.errorbar(x[~pre_],ES[cb][~pre_],yerr=1.96*ES[cs][~pre_],fmt='o',color=FOC,ms=4,lw=1,capsize=0)
    ax.set_xticks(x[::2]); ax.set_xticklabels(lbl[::2],rotation=45,ha='right')
    ax.set_ylabel(yl); ax.set_title(tt,loc='left'); ax.margins(x=0.04)
    ax.text(0.97,0.03,ptxt,transform=ax.transAxes,fontsize=7,color='#4D4D4D',ha='right')
axs[0].set_ylim(-1.4,2.2); axs[1].set_ylim(-0.8,0.45)
hd=[plt.Line2D([],[],color='#6B6B6B',ls='--',lw=0.8),plt.Line2D([],[],color=ORG,ls=':',lw=1.2),mp.Patch(color='#ECECEC')]
fig.legend(hd,['Flood (Feb 2022)','First buyback offers (Feb 2023)','Buyback era (Jul 2023–)'],loc='lower center',ncol=3,fontsize=8,bbox_to_anchor=(0.5,-0.01))
panel_letter(axs[0],'a',dx=-0.24); panel_letter(axs[1],'b',dx=-0.24)
fig.subplots_adjust(wspace=0.36,bottom=0.3)
fig.savefig('rev42/figs/Figure4_event_study.png'); check_figure(fig,'rev42/figs/Figure4_event_study.png',final_width_in=7.2,min_pt=7); plt.close(fig)

# Methods: Figure5_robustness.png
# 1. Buyback-era difference-in-differences estimates (2023Q3-2025Q4) for buyback zones (P1-3) from every specification in Tables 3-5.
# 2. Turnover: Poisson pseudo-maximum-likelihood with cell and town-by-quarter fixed effects; price: OLS of log price with cell (or property) and town-by-half-year fixed effects.
# 3. Converted to per cent as 100(exp(b) - 1); bars are 95% confidence intervals (clustered by cell, or by 5 km block where stated).
specs=[('Baseline','base'),('Excl. matched buybacks','excl'),('Drop Lismore','dropLis'),('Drop Casino','dropCas'),('Drop Woodburn/Coraki','dropWoo'),
       ('Drop 2020','no2020'),('Comparison: P4 only','p4'),('Boundary ≤ 250 m','bound'),('Grid 500 m','g500'),('Grid 2 km','g2000'),
       ('5 km block clusters','blk'),('Repeat sales','rs'),('Lismore + elevation','lisel')]
fig,axs=plt.subplots(1,2,figsize=(7.2,4.0),sharey=True); yy=np.arange(len(specs))[::-1]
for ax,(m,tt,xl) in zip(axs,[('T','Turnover rises in every specification','Buyback-era change in sales rate (%)'),('P','Price discount is not buyback-specific','Buyback-era change in sale price (%)')]):
    ax.axvline(0,color='#6B6B6B',lw=0.8)
    for y,(nm,k) in zip(yy,specs):
        r=RES.get(f'{m}_{k}')
        if r is None: ax.text(0,y,'n.a.',fontsize=7,color='#6B6B6B',ha='center',va='center'); continue
        i=r['xs'].index('hC'); b,se=r['b'][i],r['se'][i]
        pc=100*(np.exp(b)-1); lo=100*(np.exp(b-1.96*se)-1); hi=100*(np.exp(b+1.96*se)-1)
        c=FOC if nm=='Baseline' else ('#6B6B6B' if k in ('p4','bound','lisel') else '#4A6FA5')
        ax.errorbar(pc,y,xerr=[[pc-lo],[hi-pc]],fmt='D' if k in ('p4','bound','lisel') else 'o',color=c,ms=4,lw=1,capsize=0)
    ax.set_title(tt,loc='left'); ax.set_xlabel(xl); ax.margins(x=0.05)
axs[0].set_yticks(yy); axs[0].set_yticklabels([s[0] for s in specs]); axs[0].tick_params(axis='y',length=0)
panel_letter(axs[0],'a',dx=-0.06,dy=1.03); panel_letter(axs[1],'b',dx=-0.06,dy=1.03)
fig.subplots_adjust(wspace=0.12)
fig.savefig('rev42/figs/Figure5_robustness.png'); check_figure(fig,'rev42/figs/Figure5_robustness.png',final_width_in=7.2,min_pt=7); plt.close(fig)