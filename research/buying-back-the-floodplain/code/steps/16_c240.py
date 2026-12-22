apply_figure_style(sizes=(9,8,7))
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
    ax.text(0.02,0.97,ptxt,transform=ax.transAxes,fontsize=7,color='#4D4D4D',va='top')
axs[0].set_ylim(-1.4,2.2); axs[1].set_ylim(-0.8,0.45)
fig.legend(hd,['Flood (Feb 2022)','First buyback offers (Feb 2023)','Buyback era (Jul 2023–)'],loc='lower center',ncol=3,fontsize=8,bbox_to_anchor=(0.5,-0.01))
panel_letter(axs[0],'a',dx=-0.24); panel_letter(axs[1],'b',dx=-0.24)
fig.subplots_adjust(wspace=0.36,bottom=0.3)
fig.savefig('rev42/figs/Figure4_event_study.png'); check_figure(fig,'rev42/figs/Figure4_event_study.png',final_width_in=7.2,min_pt=7); plt.close(fig)

# Methods: Figure6_buyback_mixture.png
# 1. Lismore residential sales; ratio = sale price / predicted 2022Q1 value from a pre-flood hedonic model (log price on log lot area and its square, 5 m elevation, priority zone, suburb, quarter; R2 = 0.36, n = 1,239). Flood zones = priority 1-4.
# 2. Panel a: boxes show median and interquartile range, whiskers 5th-95th percentiles, points individual sales; ratios above 2.0 lie beyond the axis.
# 3. Panel b: share of hidden buybacks among the 730 unmatched buyback-era flood-zone sales, from fitting their log-ratio distribution as a mixture of the matched-buyback distribution and the post-flood private distribution shifted by an assumed private recovery.
# 4. Minimum-distance fit of empirical CDFs with the share bounded in [0, 1]; band = 95% bootstrap interval (1,000 draws). Squares: mean-based estimate shown where its interval stays within [0, 1.5].
labs6=['Flood zones:\nbefore flood','Flood zones:\npost-flood','Flood zones, buyback\nera: other sales','Flood zones, buyback\nera: matched buybacks','Outside flood zones:\nbuyback era']
grp=[(R.fz&(R.per=='A'),CMP),(R.fz&(R.per=='B'),CMP),(R.fz&(R.per=='C')&(R.confirmed_buyback!=True),FOC),
     (R.fz&(R.per=='C')&(R.confirmed_buyback==True),ORG),((~R.fz)&(R.per=='C')&(R.confirmed_buyback!=True),CMP)]
fig,axs=plt.subplots(1,2,figsize=(7.2,3.5),gridspec_kw=dict(width_ratios=[1.5,1])); ax=axs[0]; rng2=np.random.default_rng(1)
for i,(m,c) in enumerate(grp):
    v=R.loc[m,'ratio'].dropna().values; y=len(grp)-1-i
    ax.scatter(v,y+rng2.uniform(-0.18,0.18,len(v)),s=3,color=c,alpha=0.35,lw=0)
    q=np.percentile(v,[5,25,50,75,95])
    ax.plot([q[0],q[1]],[y,y],color=c,lw=1); ax.plot([q[3],q[4]],[y,y],color=c,lw=1)
    ax.add_patch(mp.Rectangle((q[1],y-0.27),q[3]-q[1],0.54,fc='none',ec=c,lw=1.3)); ax.plot([q[2]]*2,[y-0.27,y+0.27],color=c,lw=2.2)
    ax.text(1.98,y+0.3,f'median {q[2]:.2f}, n = {len(v)}',fontsize=7,color='#333333',ha='right',va='bottom')
ax.set_yticks(range(len(grp))[::-1]); ax.set_yticklabels(labs6); ax.tick_params(axis='y',length=0)
ax.set_xlim(0,2.0); ax.set_ylim(-0.6,len(grp)-0.15); ax.set_xlabel('Sale price ÷ predicted 2022Q1 value'); ax.set_title('Price signature by group (Lismore)',loc='left')
ax=axs[1]; dl=100*MIX.private_recovery
ax.fill_between(dl,MIX.pi_cdf_lo,MIX.pi_cdf_hi,color='#C9D3E3',lw=0); ax.plot(dl,MIX.pi_cdf,'o-',color=FOC,ms=4,lw=1.4,label='Distribution fit')
ok=MIX.pi_mean_hi<=1.5; ax.plot(dl[ok],MIX.pi_mean[ok],'s',color=CMP,ms=4,label='Mean-based')
ax.axvline(100*brk,color='#6B6B6B',ls='--',lw=0.8); ax.text(100*brk-0.5,0.98,'break-even\nrecovery 25%',fontsize=7,color='#4D4D4D',ha='right',va='top')
ax.set_xlabel('Assumed private price recovery (%)'); ax.set_ylabel('Implied hidden-buyback share'); ax.set_ylim(0,1.05)
ax.set_title('Share falls as private recovery rises',loc='left'); ax.legend(loc='lower left',fontsize=7)
panel_letter(axs[0],'a',dx=-0.42,dy=1.02); panel_letter(axs[1],'b',dx=-0.3,dy=1.02)
fig.subplots_adjust(wspace=0.38)
fig.savefig('rev42/figs/Figure6_buyback_mixture.png'); check_figure(fig,'rev42/figs/Figure6_buyback_mixture.png',final_width_in=7.2,min_pt=7); plt.close(fig)