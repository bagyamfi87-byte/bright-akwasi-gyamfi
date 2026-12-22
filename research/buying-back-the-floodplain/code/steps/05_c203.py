apply_figure_style(sizes=(9,8,7))
# Methods: Figure3_raw_trends.png
# 1. Residential sales (price >= $50k), 2019-2025, in 1 km grid cells (>= 10 parcels) of Lismore, Casino, Woodburn/Coraki and Ballina.
# 2. Panel a: sales per 1,000 parcels per year, by half-year, pooled over buyback-zone cells (P1-3) and over comparison cells (P4 and outside zones).
# 3. Panel b: median sale price by half-year, divided by the group's 2019-2021 median (index = 100).
# 4. Dashed line: February 2022 flood; shaded span: buyback era (July 2023 onward).
fig,axs=plt.subplots(1,2,figsize=(7.2,3.0))
for ax,(dd,col,yl,tt) in zip(axs,[(g,'rate','Sales per 1,000 parcels a year','Sales spike in buyback zones'),(mpz,'idx','Median price (2019–21 = 100)','Prices in buyback zones lag')]):
    ax.axvspan(era,len(halves)-0.5,color='#ECECEC',lw=0,zorder=0); ax.axvline(fl,color='#6B6B6B',ls='--',lw=0.8)
    for hh,c,lab,mk in [(1,FOC,'Buyback zones (P1–3)','o'),(0,CMP,'P4 and outside zones','s')]:
        s=dd[dd.high==hh].sort_values('half'); ax.plot([xi[h] for h in s.half],s[col],color=c,marker=mk,ms=3.5,lw=1.4,label=lab)
    ax.set_xticks(range(0,len(halves),2)); ax.set_xticklabels([halves[i] for i in range(0,len(halves),2)],rotation=45,ha='right')
    ax.set_ylabel(yl); ax.set_title(tt,loc='left'); ax.margins(x=0.03)
axs[0].set_ylim(0,None)
fig.legend(hd,lb,loc='lower center',ncol=4,fontsize=8,bbox_to_anchor=(0.5,-0.01))
panel_letter(axs[0],'a',dx=-0.24); panel_letter(axs[1],'b',dx=-0.24)
fig.subplots_adjust(wspace=0.36,bottom=0.27)
fig.savefig('rev41/figs/Figure3_raw_trends.png'); check_figure(fig,'rev41/figs/Figure3_raw_trends.png',final_width_in=7.2,min_pt=7); plt.close(fig)

# ---------- Figure 4: event studies ----------
# Methods: Figure4_event_study.png
# 1. Same sample of grid cells and sales as Figure 3; treated cells are buyback zones (P1-3), comparison cells P4 and outside zones in the same town.
# 2. Panel a: Poisson pseudo-maximum-likelihood of sales per cell-quarter on treated-by-half-year indicators, cell and town-by-quarter fixed effects, log parcels as offset.
# 3. Panel b: OLS of log sale price on the same indicators, cell and town-by-half-year fixed effects.
# 4. Coefficients relative to 2021H2 (the half-year before the flood); bars are 95% confidence intervals clustered by cell.
x=ES.hb.values; lbl=ES.label.values
fig,axs=plt.subplots(1,2,figsize=(7.2,3.0))
for ax,(cb,cs,yl,tt,ptxt) in zip(axs,[('turn_b','turn_se','Effect on log sales rate','Turnover: surge peaks in 2023H2',f'Pre-flood joint test p = {wt[1]:.2f}'),
                                ('price_b','price_se','Effect on log sale price','Price: discount persists',f'Pre-flood joint test p = {wp[1]:.2f}')]):
    ax.axvspan(2.5,7.5,color='#ECECEC',lw=0,zorder=0); ax.axhline(0,color='#6B6B6B',lw=0.8); ax.axvline(-0.5,color='#6B6B6B',ls='--',lw=0.8)
    pre_=x<0
    ax.errorbar(x[pre_],ES[cb][pre_],yerr=1.96*ES[cs][pre_],fmt='o',mfc='white',mec=FOC,color=FOC,ms=4,lw=1,capsize=0)
    ax.errorbar(x[~pre_],ES[cb][~pre_],yerr=1.96*ES[cs][~pre_],fmt='o',color=FOC,ms=4,lw=1,capsize=0)
    ax.set_xticks(x[::2]); ax.set_xticklabels(lbl[::2],rotation=45,ha='right')
    ax.set_ylabel(yl); ax.set_title(tt,loc='left'); ax.margins(x=0.04)
    ax.text(0.02,0.04,ptxt,transform=ax.transAxes,fontsize=7,color='#4D4D4D')
axs[0].set_ylim(-1.4,2.1); axs[1].set_ylim(-0.8,0.4)
panel_letter(axs[0],'a',dx=-0.24); panel_letter(axs[1],'b',dx=-0.24)
fig.subplots_adjust(wspace=0.36)
fig.savefig('rev41/figs/Figure4_event_study.png'); check_figure(fig,'rev41/figs/Figure4_event_study.png',final_width_in=7.2,min_pt=7); plt.close(fig)