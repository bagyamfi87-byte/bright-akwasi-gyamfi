import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
if 'REC' not in globals(): exec(COMMON, globals())
try:
    pass
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
NAVY='#1F3A68'; GREY='#8C8C8C'; DARK='#333333'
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
box(28,56,27,17,'Flood exposure and\nrisk designation','Resilient Homes\npriority zones P1–P4','#EEF2F8',NAVY)
box(28,24,27,17,'Public acquisition','Voluntary buyback at\npre-flood value,\noffers from Feb 2023','#EEF2F8',NAVY)
box(70,56,29,17,'Observed sale prices','All recorded sales,\nincluding inferred\ngovernment purchases','#F5F5F5',GREY)
box(70,24,29,17,'Transaction volume','Sales per 1,000 parcels,\nbuyback zones vs\nrest of the town','#F5F5F5',GREY)
arr((20.4,52),(27.6,62)); arr((20.4,45),(27.6,35)); arr((41.5,55.6),(41.5,41.4))
arr((55.4,64.5),(69.6,64.5),NAVY,lw=1.6); arr((55.4,32.5),(69.6,32.5),NAVY,lw=1.6)
hlab(62.5,68.6,'H2 (−)'); hlab(62.5,36.6,'H1 (+)')
box(14,1,40,14,'H3  Mechanism','Acquisitions contribute: larger in P1–2;\nsmaller once matched buybacks removed','#FFFFFF',NAVY)
box(64,1,35,14,'H4  Timing','Starts with the offers;\nfades as the programme closes','#FFFFFF',NAVY)
arr((55,10),(61,31.6),NAVY,ls=(0,(3,2))); arr((66,15.4),(64.5,31.6),NAVY,ls=(0,(3,2)))
ax.text(84.5,48.5,'Primary outcome: turnover\nComplementary: prices',ha='center',va='center',fontsize=8,style='italic',color=DARK)
os.makedirs(B+'rev44/figs',exist_ok=True)
fig.savefig(B+'rev44/figs/Figure1_conceptual_framework.png'); check_figure(fig,B+'rev44/figs/Figure1_conceptual_framework.png',final_width_in=7.2,min_pt=7); plt.close(fig)
a=pickle.load(open(B+'rev43/data/res_v4a.pkl','rb')); b=pickle.load(open(B+'rev43/data/res_v4b.pkl','rb'))
def st(p): return '***' if p<0.01 else '**' if p<0.05 else '*' if p<0.1 else ''
def col(r):
    out={}
    for k in X3:
        i=r['xs'].index(k); out[k]=[f"{r['b'][i]:.3f}{st(r['p'][i])}",f"({r['se'][i]:.3f})"]
    out['pct']=f"{100*(np.exp(r['b'][2])-1):.1f}"; out['n']=f"{r['n']:,}"; out['ncl']=str(r['ncl'])
    return out
K4={k:col(v) for k,v in {**a['R4'],**b['BR']}.items()}
K4['ATT']={k:[f"{v[0]:.3f}{st(v[2])}",f"({v[1]:.3f})",f"{v[2]:.3f}"] for k,v in a['ATT'].items() if k in X3}; K4['ATT_share']=f"{100*a['ATT']['share_era']:.1f}"
K4['FADE']={k:[f"{v[0]:.3f}{st(v[2])}",f"({v[1]:.3f})",f"{v[2]:.4f}"] for k,v in a['FADE'].items()}
K4['PT']={str(h):{m:f"{v[m][1]:.3f}" for m in 'TP'} for h,v in b['PT'].items()}
K4['EQV']={k:dict(b=f"{100*(np.exp(v[0])-1):.1f}",ci=f"[{100*(np.exp(v[1])-1):.1f}, {100*(np.exp(v[2])-1):.1f}]",p=f"{v[3]:.3f}") for k,v in b['EQV'].items()}
K4['n']=a['n']
json.dump(K4,open(B+'rev44/tables_v4.json','w'),indent=1)
# reconciliation v4: fix town labels using LGA code; extended screen flag
REC4=pd.read_csv(B+'rev43/data/buyback_reconciliation_v3.csv')
lga={'Lis':'Lismore','Twe':'Tweed','Kyo':'Kyogle','Bal':'Ballina','Ric':'Richmond Valley'}
REC4['register_lga']=REC4.lga.map(lga)
REC4['town_label_check']=np.where((REC4.town=='Lismore')&REC4.lga.isin(['Twe','Kyo']),'Relabelled: register LGA is '+REC4.register_lga,'')
REC4.loc[(REC4.town=='Lismore')&REC4.lga.isin(['Twe','Kyo']),'town']=REC4.register_lga
REC4['extended_screen']=REC4.strict_match&~REC4.address.str.contains('64 ELLIOTT ST|63-65 ALEXANDRA|23 OSTROM S,')
REC4['address_review_note']=np.select([REC4.address.str.contains('64 ELLIOTT ST'),REC4.address.str.contains('63-65 ALEXANDRA'),REC4.address.str.contains('23 OSTROM S,')],
  ['Register St vs sale Rd: street-type discrepancy','Register range 63-65 vs sale 63','Register street type truncated (S)'],'')
REC4['audit_flag']=np.select([REC4.wrong_town,REC4.locality_variant_only,REC4.extended_screen,REC4.strict_match],['EXCLUDE: different town','KEEP: suburb variant','KEEP: extended screen (strict, address consistent)','KEEP: strict but address needs review'],'KEEP: valid (grade B or other)')
REC4['p4_flag']=np.where(REC4.priority_map==4,'Matched buyback in priority 4 zone','')
REC4.to_excel('Buyback_reconciliation_file_v4.xlsx',index=False)
print(REC4[REC4.valid_match].town.value_counts().to_dict(), REC4.extended_screen.sum(), (REC4.extended_screen&REC4.in_estimation_sample).sum())
print(K4['EQV'],K4['PT'],K4['FADE'],K4['ATT'])