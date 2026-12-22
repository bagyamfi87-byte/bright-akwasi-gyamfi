apply_figure_style(sizes=(9,8,7))
# Methods: Figure3_raw_trends.png
# 1. Residential sales (price >= $50k), 2019-2025, in 1 km grid cells (>= 10 parcels) of Lismore, Casino, Woodburn/Coraki and Ballina.
# 2. Panel a: sales per 1,000 parcels per year, by half-year, pooled over buyback-zone cells (P1-3) and over comparison cells (P4 and outside zones).
# 3. Panel b: median sale price by half-year, divided by the group's 2019-2021 median (index = 100).
# 4. Dashed line: February 2022 flood; shaded span: buyback era (July 2023 onward).
fig,axs=plt.subplots(1,2,figsize=(7.2,3.1))
for ax,(dd,col,yl,tt) in zip(axs,[(g,'rate','Sales per 1,000 parcels per year','Sales spike in buyback zones'),(mpz,'idx','Median price (2019–21 = 100)','Prices in buyback zones lag')]):
    ax.axvspan(era,len(halves)-0.5,color='#ECECEC',lw=0,zorder=0); ax.axvline(fl,color='#6B6B6B',ls='--',lw=0.8)
    for hh,c,lab,mk in [(1,FOC,'Buyback zones (P1–3)','o'),(0,CMP,'P4 and outside zones','s')]:
        s=dd[dd.high==hh].sort_values('half'); ax.plot([xi[h] for h in s.half],s[col],color=c,marker=mk,ms=3.5,lw=1.4,label=lab)
    ax.set_xticks(range(0,len(halves),2)); ax.set_xticklabels([halves[i] for i in range(0,len(halves),2)],rotation=45,ha='right')
    ax.set_ylabel(yl); ax.set_title(tt,loc='left'); ax.margins(x=0.03)
axs[0].set_ylim(0,None)
hd,lb=axs[0].get_legend_handles_labels()
hd+= [mp.Patch(color='#ECECEC',label='Buyback era'),plt.Line2D([],[],color='#6B6B6B',ls='--',lw=0.8)]; lb+=['Buyback era (2023H2–)','Flood (Feb 2022)']
fig.legend(hd,lb,loc='lower center',ncol=4,fontsize=8,bbox_to_anchor=(0.5,-0.02))
panel_letter(axs[0],'a'); panel_letter(axs[1],'b')
fig.subplots_adjust(wspace=0.3,bottom=0.3)
fig.savefig('rev41/figs/Figure3_raw_trends.png'); check_figure(fig,'rev41/figs/Figure3_raw_trends.png',final_width_in=7.2,min_pt=7); plt.close(fig)