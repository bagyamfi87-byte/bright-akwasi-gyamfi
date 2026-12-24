apply_figure_style(sizes=(9,8,7))
# Methods: Figure6_buyback_mixture.png
# 1. Lismore residential sales; ratio = sale price / predicted 2022Q1 value from a pre-flood hedonic model (log price on log lot area and its square, 5 m elevation, priority zone, suburb, quarter; R2 = 0.36, n = 1,239). Flood zones = priority 1-4.
# 2. Panel a: boxes show median and interquartile range, whiskers 5th-95th percentiles, points individual sales; ratios above 2.0 lie beyond the axis.
# 3. Panel b: share of hidden buybacks among the 730 unmatched buyback-era flood-zone sales, from fitting their log-ratio distribution as a mixture of the matched-buyback distribution and the post-flood private distribution shifted by an assumed private recovery (0-25%).
# 4. Minimum-distance fit of empirical CDFs with the share bounded in [0, 1]; band = 95% bootstrap interval (1,000 draws). Squares: mean-based estimate shown where its interval stays within [0, 1.5].
M2=MIX[MIX.private_recovery<=0.25]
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
ax=axs[1]; dl=100*M2.private_recovery
ax.fill_between(dl,M2.pi_cdf_lo,M2.pi_cdf_hi,color='#C9D3E3',lw=0); ax.plot(dl,M2.pi_cdf,'o-',color=FOC,ms=4,lw=1.4,label='Distribution fit')
ok=M2.pi_mean_hi<=1.5; ax.plot(dl[ok],M2.pi_mean[ok],'s',color=CMP,ms=4,label='Mean-based')
ax.axvline(100*brk,color='#6B6B6B',ls='--',lw=0.8); ax.text(100*brk-0.5,0.98,'break-even\nrecovery 25%',fontsize=7,color='#4D4D4D',ha='right',va='top')
ax.set_xlabel('Assumed private price recovery (%)'); ax.set_ylabel('Implied hidden-buyback share'); ax.set_ylim(0,1.05); ax.set_xlim(-1.5,26.5)
ax.set_title('Share falls as private recovery rises',loc='left'); ax.legend(loc='lower left',fontsize=7)
panel_letter(axs[0],'a',dx=-0.42,dy=1.02); panel_letter(axs[1],'b',dx=-0.3,dy=1.02)
fig.subplots_adjust(wspace=0.38)
fig.savefig('rev42/figs/Figure6_buyback_mixture.png'); check_figure(fig,'rev42/figs/Figure6_buyback_mixture.png',final_width_in=7.2,min_pt=7); plt.close(fig)
# ---------- assemble table JSON ----------
def st(p): return '***' if p<0.01 else '**' if p<0.05 else '*' if p<0.1 else ''
def cf(r,k):
    if r is None or k not in r['xs']: return ['','']
    i=r['xs'].index(k); return [f"{r['b'][i]:.3f}{st(r['p'][i])}",f"({r['se'][i]:.3f})"]
def col(r):
    if r is None: return None
    out={k:cf(r,k) for k in ['hF','hO','hC']+XZ+['hFake']}
    i=r['xs'].index('hC') if 'hC' in r['xs'] else None
    out['pct']=f"{100*(np.exp(r['b'][i])-1):.1f}" if i is not None else ''
    out['n']=f"{r['n']:,}"; out['G']=f"{r['G']} ({r['Gh']})"; out['ncl']=str(r['ncl'])
    return out
J={k:col(v) for k,v in RES.items()}
J['EQ']={k:[f"{a:.3f}",f"{b:.3f}"] for k,(a,b) in EQ.items()}
J['MIX']=MIX.round(3).to_dict('records'); J['SIM']=SIM.round(3).to_dict('records'); J['brk']=round(float(brk),3)
J['RC']=RC.reset_index().to_dict('records')
J['grpn']=[int(R.loc[m,'ratio'].notna().sum()) for m,_ in grp]; J['grpmed']=[round(float(R.loc[m,'ratio'].median()),3) for m,_ in grp]
json.dump(J,open('rev42/data/tables.json','w'),indent=1,default=str)
print(J['grpn'],J['grpmed']); print(J['T_base']); print(J['T_plcdate'],J['P_plcdate'])