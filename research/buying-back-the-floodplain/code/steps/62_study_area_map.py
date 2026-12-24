exec(COMMON, globals())
import matplotlib.patches as mp
os.makedirs('rev41/figs',exist_ok=True)
cols={1:'#67000D',2:'#67000D',3:'#E6550D',4:'#FDBE85',0:'#D0D0D0'}
names={1:'P1–2 buyback',3:'P3 indicative buyback',4:'P4 raise/retrofit',0:'Outside zones'}
towns=[('Lismore','Lismore'),('Casino','Casino'),('Woodburn_Coraki','Woodburn / Coraki'),('Ballina','Ballina')]
h=[mp.Patch(color=cols[k],label=names[k]) for k in [1,3,4,0]]
apply_figure_style(sizes=(9,8,7))
# Methods: Figure2_study_area_priority_zones.png
# 1. Cadastral lot centroids (NSW cadastre) for the four towns, coloured by the Resilient Homes Program priority read from the NRRC June 2023 maps (town map first, else regional map).
# 2. Priority 1-2 and 3 are buyback zones; priority 4 is raise or retrofit; grey parcels lie outside the mapped zones.
# 3. Each panel shows the central 98% of parcels in each direction.
fig,axs=plt.subplots(2,2,figsize=(7.2,6.6)); axs=axs.ravel()
for i,(ax,(t,tn)) in enumerate(zip(axs,towns)):
    d=P[P.town==t]
    lo,hi=d.lon.quantile([0.01,0.99]); la,lb=d.lat.quantile([0.01,0.99]); px=(hi-lo)*0.04; py=(lb-la)*0.04
    for pr in [0,4,3,2,1]:
        s=d[d.prio==pr]; ax.scatter(s.lon,s.lat,s=1.6 if pr else 1.0,c=cols[pr],lw=0,rasterized=True)
    ax.set_xlim(lo-px,hi+px); ax.set_ylim(la-py,lb+py)
    ax.set_aspect(1/np.cos(np.deg2rad(d.lat.mean())),adjustable='datalim'); ax.set_xticks([]); ax.set_yticks([]); set_frame(ax,'boxed')
    for sp in ax.spines.values(): sp.set_color('#BBBBBB'); sp.set_lw(0.6)
    nh=(d.prio.isin([1,2,3])).sum()
    ax.set_title(f'{tn}\n{len(d):,} parcels; {nh:,} in buyback zones (P1–3)',loc='left',fontsize=9)
    panel_letter(ax,'abcd'[i],dx=-0.07,dy=1.1)
    x0,x1=ax.get_xlim(); y0,y1=ax.get_ylim(); km=1/(111.32*np.cos(np.deg2rad(d.lat.mean())))
    bx=x1-(x1-x0)*0.06-km; by=y0+(y1-y0)*0.05
    ax.plot([bx,bx+km],[by,by],color='black',lw=1.5,solid_capstyle='butt')
    ax.text(bx+km/2,by+(y1-y0)*0.015,'1 km',ha='center',va='bottom',fontsize=7)
fig.legend(handles=h,loc='lower center',ncol=4,fontsize=8,bbox_to_anchor=(0.5,0.0),handlelength=1.2)
fig.subplots_adjust(wspace=0.14,hspace=0.24,bottom=0.06)
fig.savefig('rev41/figs/Figure2_study_area_priority_zones.png')
check_figure(fig,'rev41/figs/Figure2_study_area_priority_zones.png',final_width_in=7.2,min_pt=7); plt.close(fig)