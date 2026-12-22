apply_figure_style(sizes=(9,8,7))
R=pd.read_pickle(B+'rev43/data/R_lismore.pkl'); MX=pickle.load(open(B+'rev43/data/res_mix.pkl','rb'))
fz=(R.in_map==True)&R.priority.isin([1,2,3,4])
grp=[(fz&(R.per=='A'),CMP),(fz&(R.per=='B'),CMP),(fz&(R.per=='C')&~R.mb,FOC),(fz&(R.per=='C')&R.mb,ORG),((~fz)&(R.per=='C')&~R.mb,CMP)]
labs6=['Flood zones:\nbefore flood','Flood zones:\npost-flood','Flood zones, buyback\nera: other sales','Flood zones, buyback\nera: matched buybacks','Outside flood zones:\nbuyback era']
# Methods: Figure6_buyback_mixture.png
# 1. Lismore residential sales; ratio = sale price / predicted 2022Q1 value from a pre-flood hedonic model (log price on log lot area and its square, 5 m elevation, priority zone, suburb, quarter; R2 = 0.36, n = 1,239). Matched buybacks use the corrected reconciliation (wrong-town matches removed).
# 2. Panel a: boxes show median and interquartile range, whiskers 5th-95th percentiles, points individual sales; ratios above 2.0 lie beyond the axis.
# 3. Panel b: share of hidden buybacks among unmatched buyback-era sales, from a minimum-distance fit of empirical CDFs to a mixture of the matched-buyback distribution and a private reference distribution shifted by the assumed private recovery; four definitions (flood zones P1-4 or P1-3; reference = all post-flood private sales or only those contracted before the first offer, Mar 2022-15 Feb 2023).
# 4. Band: 95% bootstrap interval (500 draws) for the P1-4, post-flood reference version. Dashed grey: falsification test applying the same estimator to sales outside the flood zones, where no buybacks are expected.
fig,axs=plt.subplots(1,2,figsize=(7.2,3.6),gridspec_kw=dict(width_ratios=[1.5,1])); ax=axs[0]; rng2=np.random.default_rng(1)
for i,(m,c) in enumerate(grp):
    v=R.loc[m,'ratio'].dropna().values; y=len(grp)-1-i
    ax.scatter(v,y+rng2.uniform(-0.18,0.18,len(v)),s=3,color=c,alpha=0.35,lw=0)
    q=np.percentile(v,[5,25,50,75,95])
    ax.plot([q[0],q[1]],[y,y],color=c,lw=1); ax.plot([q[3],q[4]],[y,y],color=c,lw=1)
    ax.add_patch(mp.Rectangle((q[1],y-0.27),q[3]-q[1],0.54,fc='none',ec=c,lw=1.3)); ax.plot([q[2]]*2,[y-0.27,y+0.27],color=c,lw=2.2)
    ax.text(1.98,y+0.3,f'median {q[2]:.2f}, n = {len(v)}',fontsize=7,color='#333333',ha='right',va='bottom')
ax.set_yticks(range(len(grp))[::-1]); ax.set_yticklabels(labs6); ax.tick_params(axis='y',length=0)
ax.set_xlim(0,2.0); ax.set_ylim(-0.6,len(grp)-0.15); ax.set_xlabel('Sale price ÷ predicted 2022Q1 value'); ax.set_title('Price signature by group (Lismore)',loc='left')
ax=axs[1]
base=pd.DataFrame(MX['P1-4, post-flood ref']['rows']); ax.fill_between(100*base.dl,base.lo,base.hi,color='#C9D3E3',lw=0)
for k,c,mk,ls in [('P1-4, post-flood ref',FOC,'o','-'),('P1-3, post-flood ref','#4A6FA5','s','-'),('P1-4, pre-offer ref',ORG,'^','-'),('P1-3, pre-offer ref','#7A5195','v','-')]:
    d=pd.DataFrame(MX[k]['rows']); ax.plot(100*d.dl,d.pi,marker=mk,color=c,ms=3.5,lw=1.2,ls=ls,label=k.replace(' ref',' reference'))
fo=pd.DataFrame(MX['falsification_outside']['rows']); ax.plot(100*fo.dl,fo.pi,'x--',color='#6B6B6B',ms=4,lw=1,label='Falsification: outside zones')
ax.set_xlabel('Assumed private price recovery (%)'); ax.set_ylabel('Implied hidden-buyback share'); ax.set_ylim(-0.02,1.05); ax.set_xlim(-1.5,26.5)
ax.set_title('Share across definitions',loc='left'); ax.legend(loc='lower left',fontsize=6.5,bbox_to_anchor=(0,0.0))
panel_letter(axs[0],'a',dx=-0.42,dy=1.02); panel_letter(axs[1],'b',dx=-0.3,dy=1.02)
fig.subplots_adjust(wspace=0.38)
fig.savefig(B+'rev43/figs/Figure6_buyback_mixture.png'); check_figure(fig,B+'rev43/figs/Figure6_buyback_mixture.png',final_width_in=7.2,min_pt=6.5); plt.close(fig)
print([int(R.loc[m,'ratio'].notna().sum()) for m,_ in grp],[round(float(R.loc[m,'ratio'].median()),3) for m,_ in grp])