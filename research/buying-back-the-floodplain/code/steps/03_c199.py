apply_figure_style(sizes=(9,8,7))
FOC='#1F3A68'; CMP='#8C8C8C'
# ---------- Figure 3: raw trends ----------
# Methods: Figure3_raw_trends.png
# 1. Residential sales (price >= $50k), 2019-2025, in 1 km grid cells (>= 10 parcels) of Lismore, Casino, Woodburn/Coraki and Ballina.
# 2. Panel a: sales per 1,000 parcels per year, by half-year, pooled over buyback-zone cells (P1-3) and over comparison cells (P4 and outside zones).
# 3. Panel b: median sale price by half-year, divided by the group's 2019-2021 median (index = 100).
# 4. Dashed line: February 2022 flood; shaded span: buyback era (July 2023 onward).
d0['half']=d0.q.dt.year.astype(str)+'H'+np.where(d0.q.dt.quarter<=2,'1','2')
g=d0.groupby(['high','half']).agg(n=('n','sum'),parc=('parcels','sum')).reset_index()   # parcels summed over 2 quarters
g['rate']=g.n/(g.parc/2)*2*1000
halves=sorted(d0.half.unique()); xi={h:i for i,h in enumerate(halves)}
Sp['half']=Sp.contract_date.dt.year.astype(str)+'H'+np.where(Sp.contract_date.dt.month<=6,'1','2')
mpz=Sp.groupby(['high','half']).price.median().reset_index()
base=Sp[Sp.contract_date<'2022-01-01'].groupby('high').price.median()
mpz['idx']=100*mpz.price/mpz.high.map(base)
fl=xi['2022H1']-0.5; era=xi['2023H2']-0.5
fig,axs=plt.subplots(1,2,figsize=(7.2,2.9))
for ax,(dd,col,yl,tt) in zip(axs,[(g,'rate','Sales per 1,000 parcels per year','Buyback-zone sales triple in the buyback era'),(mpz,'idx','Median price (2019–21 = 100)','Buyback-zone prices lag the rest of town')]):
    ax.axvspan(era,len(halves)-0.5,color='#ECECEC',lw=0,zorder=0); ax.axvline(fl,color='#6B6B6B',ls='--',lw=0.8)
    for hh,c,lab,mk in [(0,CMP,'P4 and outside','s'),(1,FOC,'Buyback zones (P1–3)','o')]:
        s=dd[dd.high==hh].sort_values('half'); ax.plot([xi[h] for h in s.half],s[col],color=c,marker=mk,ms=3.5,lw=1.4,label=lab)
    ax.set_xticks(range(0,len(halves),2)); ax.set_xticklabels([halves[i] for i in range(0,len(halves),2)],rotation=45,ha='right')
    ax.set_ylabel(yl); ax.set_title(tt,loc='left'); ax.margins(x=0.03)
axs[0].legend(loc='upper left',fontsize=8); axs[0].set_ylim(0,None)
axs[0].text(era+0.2,axs[0].get_ylim()[1]*0.97,'buyback era',fontsize=7,color='#4D4D4D',va='top')
panel_letter(axs[0],'a'); panel_letter(axs[1],'b')
fig.subplots_adjust(wspace=0.32)
fig.savefig('rev41/figs/Figure3_raw_trends.png'); check_figure(fig,'rev41/figs/Figure3_raw_trends.png',final_width_in=7.2,min_pt=7); plt.close(fig)
print(g.pivot(index='half',columns='high',values='rate').round(1).T.to_string())