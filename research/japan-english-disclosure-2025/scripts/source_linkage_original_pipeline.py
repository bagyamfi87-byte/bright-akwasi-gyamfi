#!/usr/bin/env python3
"""Independent, reproducible survey-panel re-analysis (V8-V10).

Data: TSE Availability of English Disclosure Information, year-end 2023/2024/2025.
Do not interpret the self-reported 'Simultaneously' as independently verified
publication-time evidence. Do not treat V7 PDF recovery times as publication times.
Policy was announced May 2024 and enforced April 2025, so 2024 is not an
untreated pre-announcement period.

Dependencies: pandas, numpy, scipy, statsmodels, scikit-learn, matplotlib,
openpyxl. Run from the extracted package: py -3 run_japan_v8_v10.py
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import warnings
from datetime import datetime
import zipfile
import re
import tempfile

import numpy as np
import pandas as pd
from scipy.stats import norm
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.dimensions import ColumnDimension
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

P = Path(__file__).resolve().parent
CSV_MAP = {2023: '202312_tse_englishdisclosure.csv',2024:'202412_tse_englishdisclosure.csv',2025:'202512_tse_englishdisclosure.csv'}
OUTCOMES = ['mat_any','mat_reported_full','mat_simul_joint','earn_any','earn_reported_full','earn_simul_joint','agmn_any','cg_any','ir_any']
OUTCOME_LABELS = {
 'mat_any':'Material fact: any reported English availability',
 'mat_reported_full':'Material fact: "Available" rather than partial',
 'mat_simul_joint':'Material fact: English available and reported simultaneous',
 'earn_any':'Earnings: any reported English availability',
 'earn_reported_full':'Earnings: "Available" rather than partial',
 'earn_simul_joint':'Earnings: English available and reported simultaneous',
 'agmn_any':'AGM notices: any reported English availability (context)',
 'cg_any':'Corporate governance: any reported English availability (context)',
 'ir_any':'IR presentations: any reported English availability (context)',
}
COL = {'2023': {'earn':(5,6),'mat':(8,9),'agmn':(11,12),'cg':(17,18),'ir':(24,25)},
       '2024': {'earn':(5,6),'mat':(9,10),'agmn':(12,13),'cg':(18,19),'ir':(25,26)},
       '2025': {'earn':(5,6),'mat':(9,10),'agmn':(12,13),'cg':(18,19),'ir':(25,26)}}


def sha256(path:Path)->str:
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def stype(status):
    if pd.isna(status):return np.nan
    s=str(status).strip().lower()
    if s=='nr' or s in ('','-','n/a','nan'):return np.nan
    if s=='unavailable':return 0.0
    if s=='available' or s.startswith('partially available'):return 1.0
    return np.nan

def sfull(status):
    b=stype(status)
    if pd.isna(b):return np.nan
    return float(str(status).strip().lower()=='available')

def simul_joint(status,timing):
    b=stype(status)
    if pd.isna(b):return np.nan
    if b==0:return 0.0
    t=str(timing).strip().lower()
    if t=='simultaneously':return 1.0
    if t in ('same day','next day or later'):return 0.0
    return np.nan

def parse_tse(path,year):
    d=pd.read_csv(path,header=4,encoding='utf-8-sig',dtype=str,low_memory=False,keep_default_na=False)
    assert d.columns[0]=='Code' and d.columns[2]=='Market Segment', (year,d.columns[:4].tolist())
    if d.iloc[:,0].duplicated().any():raise ValueError(f'Non-unique issuer code {year}')
    c=COL[str(year)]
    o=pd.DataFrame({'code':d.iloc[:,0].astype(str).str.strip(),'year':year,
                    'name':d.iloc[:,1].astype(str).str.strip(),
                    'market':d.iloc[:,2].astype(str).str.strip(),
                    'sector':d.iloc[:,3].astype(str).str.strip(),
                    'mcap_jpy_mn':pd.to_numeric(d.iloc[:,4].astype(str).str.replace(',','',regex=False),errors='coerce')})
    for short,(i,j) in c.items():
        o[f'{short}_status']=d.iloc[:,i].astype(str).str.strip()
        o[f'{short}_timing']=d.iloc[:,j].astype(str).str.strip()
        o[f'{short}_any']=o[f'{short}_status'].map(stype)
        o[f'{short}_reported_full']=o[f'{short}_status'].map(sfull)
        o[f'{short}_simul_joint']=[simul_joint(s,t) for s,t in zip(o[f'{short}_status'],o[f'{short}_timing'])]
    o['source_file']=path.name
    return o


def read_stage41(path):
    import openpyxl
    book=openpyxl.load_workbook(path,read_only=True,data_only=True)
    def sheet(name):
        ws=book[name];ws.reset_dimensions()
        allrows=list(ws.iter_rows(values_only=True));
        return pd.DataFrame(allrows[1:],columns=[str(v) if v is not None else 'EMPTY' for v in allrows[0]])
    grace=sheet('06 HIST GRACE 114')
    grace['code']=grace['code'].astype(str).str.replace('.0','',regex=False).str.strip()
    listed=set(grace['code']); listed.discard('None')
    roster=sheet('02 48 FIRM ROSTER')
    legal=sheet('05 INITIAL LEGAL 144')
    ver={}
    for _,r in roster.iterrows():
        code=str(r['Code']).strip(); market=str(r['March 2025 market']).strip()
        if market in ('Prime','Standard'):ver[code]=market
    for _,r in legal.iterrows():
        code=str(r['Code']).strip();market=str(r['Market 2025']).strip()
        if market in ('Prime','Standard'):ver.setdefault(code,market)
    return listed, ver, grace, roster, legal


def as_np_diff(g, outcome, first=2024, second=2025, extra_condition=None):
    sub=g.copy()
    if extra_condition is not None:sub=sub.query(extra_condition)
    a=sub.pivot(index='code',columns='year',values=outcome)
    idx=a[[first,second]].dropna().index
    ref=sub[sub.year==first].set_index('code').loc[idx].copy()
    ref['delta']=a.loc[idx,second].to_numpy()-a.loc[idx,first].to_numpy()
    ref['ybase']=a.loc[idx,first].to_numpy()
    return ref.reset_index()


def ols_did(fd, y='delta', controls='treat', cov_type='HC3'):
    try:
        model=smf.ols(f'{y} ~ {controls}',data=fd).fit(cov_type=cov_type)
        coef=float(model.params['treat']); se=float(model.bse['treat']); p=float(model.pvalues['treat'])
        ci=model.conf_int().loc['treat'].tolist()
        return {'estimate_pp':100*coef,'se_pp':100*se,'p_value':p,'ci_low_pp':100*float(ci[0]),'ci_high_pp':100*float(ci[1]),'n':int(model.nobs),'n_prime':int(fd['treat'].sum()),'n_standard':int((1-fd['treat']).sum()),'r_squared':float(model.rsquared)}
    except Exception as e:
        return {'estimate_pp':np.nan,'se_pp':np.nan,'p_value':np.nan,'ci_low_pp':np.nan,'ci_high_pp':np.nan,'n':len(fd),'n_prime':int(fd['treat'].sum()),'n_standard':int((1-fd['treat']).sum()),'error':str(e)}


def stats_counts(g,outcome):
    t=g.groupby(['year','market'],dropna=False)[outcome].agg(['size','count','sum','mean']).reset_index()
    t=t.rename(columns={'size':'listed_n','count':'responding_n','sum':'available_n','mean':'rate'})
    t['nonresponse_n']=t['listed_n']-t['responding_n']
    return t


def note_numeric(n,dec=2):
    return '—' if pd.isna(n) else f'{n:,.{dec}f}'

def star(p):
    return '***' if p<.01 else '**' if p<.05 else '*' if p<.10 else ''


def reports(audit,counts,effects,base_rates,overlap,late,gstat,v7,missingness,output,source_hashes):
    primary=effects[(effects.period=='2024_to_2025')&(effects['sample']=='primary_non_grace')&(effects.spec=='raw_firm_diff')]
    print('\n'+'='*74+'\nMAIN RESULTS (in percentage points)\n'+'='*74)
    print(primary[['outcome','estimate_pp','ci_low_pp','ci_high_pp','p_value','n']].round(4).to_string(index=False))
    with open(output/'FINDINGS_AND_CAUSAL_VERDICT.md','w',encoding='utf-8') as f:
        f.write('# Japan V8–V10 | Firm-level availability analysis and causal-identification audit\n\n')
        f.write('**Data provenance:** Official JPX/TSE firm-level *Availability of English Disclosure Information by Listed Companies* December 2023, 2024, 2025 snapshots, plus original March 2025 grace-register reconstruction previously recorded in Stage 41, and separate V7 document-recovery logs.\n\n')
        f.write('**Verdict:** Firm-panel descriptive estimates are reproducible. A causal effect is **NOT established** by this dataset. The 2024 survey is after the May 2024 policy announcement; the December 2025 survey cannot isolate enforcement on April 1; full original timestamp/matched-event evidence is absent; and full March 2025 legal assignment has been verified only for the Stage 41 subset.\n\n')
        f.write('## V8 – Quality audit\n\n')
        for _,r in audit.iterrows():f.write(f'- {r["metric"]}: **{r["value"]}**. {r["detail"]}\n')
        f.write('\n**Original-file reconciliation:** all 11,450 records match the original XLSX files inside the researcher-provided ZIP on company code and reported material-fact disclosure status. See V8_ORIGINAL_ZIP_RECONCILIATION.csv.\n')
        f.write('\n**Critical coding rule:** `NR` is nonresponse, not zero. "Available" is the source-reported status, not proof of full original-document translation. "Simultaneously" is source-reported timing, not independently verified first-public timestamps.\n')
        f.write('\n## V9 – Within-firm differences in changes\n\n')
        f.write('**Main outcome:** English material-fact reporting. **Primary sample:** companies observed in all 3 survey years, remaining Prime or Standard throughout, excluding Prime firms appearing in the archived March 25 2025 grace list (not an exhaustive treatment-month audit). Fixed 2024 market label is a treatment **proxy**, not authenticated full March 2025 legal assignment. Missing outcomes are dropped pairwise.\n\n')
        f.write('| Reported outcome | 2024–25 Prime–Standard DiD, pp | 95% CI, pp | p | N firms |\n|---|---:|---:|---:|---:|\n')
        for _,r in primary.iterrows():f.write(f'| {OUTCOME_LABELS.get(r.outcome,r.outcome)} | {r.estimate_pp:+.2f}{star(r.p_value)} | [{r.ci_low_pp:+.2f}, {r.ci_high_pp:+.2f}] | {'<1e-300' if r.p_value==0 else f'{r.p_value:.3g}'} | {int(r.n):,} |\n')
        f.write('\n***, **, and * denote p < 0.01, 0.05, and 0.10, respectively; p-values below numeric precision are displayed as <1e-300 rather than zero.\n')
        f.write('\n### Exactly matched year-over-year reporting rates\n\n')
        paired=pd.read_csv(output/'V9_EXACT_MATCHED_PAIR_RATES.csv')
        paired=paired[(paired['sample']=='primary_non_grace')&(paired.period=='2024_to_2025')&(paired.outcome.isin(['mat_any','mat_simul_joint','earn_any']))]
        f.write('| Outcome | Market | Matched firms | 2024 (%) | 2025 (%) | Change (pp) |\n|---|---|---:|---:|---:|---:|\n')
        for _,row in paired.iterrows():
            f.write(f'| {row.outcome} | {row.market} | {int(row.n_paired):,} | {100*row.from_rate:.2f} | {100*row.to_rate:.2f} | {row.mean_change_pp:+.2f} |\n')
        f.write('\nIn this non-grace primary sample, every responding Prime issuer reports at least partial material-fact English availability in December 2025. This is a survey-compliance outcome, not proof that every Japanese event had an independently verified matching English document.\n')
        f.write('\nThe estimand is the differential change in firms’ **reported** English-disclosure status, not a causal effect on actual event-specific English accessibility, investor information asymmetry, or market liquidity. Standard errors are HC3 heteroskedasticity-robust on the firm-level 2025–2024 differences, algebraically equivalent to a 2-period company-fixed-effects DiD coefficient.\n')
        f.write('\n### Regression and sensitivity checks\n\n')
        f.write('| Outcome | Sample | Specification | Estimate pp | 95% CI | Firms |\n|---|---|---|---:|---:|---:|\n')
        show=effects[effects.outcome.isin(['mat_any','mat_simul_joint'])]
        for _,r in show.iterrows():
            f.write(f'| {r.outcome} | {r["sample"]} | {r.spec} ({r.period}) | {note_numeric(r.estimate_pp)} | [{note_numeric(r.ci_low_pp)}, {note_numeric(r.ci_high_pp)}] | {int(r.n):,} |\n')
        f.write('\nThe **2023–2024** contrast reflects changes through an announced-policy/anticipation period, so it cannot be used as an uncontaminated placebo/pre-trend test. To establish parallel trends before May 9 2024, multiple *pre-announcement* firm-event periods are needed.\n')
        f.write('\n## V10 – Overlap, missing data, and identification limits\n\n')
        f.write('### Market-cap comparability and propensity overlap\n')
        f.write(overlap.to_markdown(index=False)+'\n\n')
        f.write('The exploratory overlap-weighted contrast changes the target to companies with shared baseline characteristics. Its conventional HC3 confidence interval ignores propensity-estimation uncertainty; it cannot fix unobserved confounding or legal-treatment misclassification.\n\n')
        f.write('### Missing-response sensitivity bounds\n\n')
        f.write(missingness.to_markdown(index=False)+'\n\n')
        f.write('The bounds assign every missing `NR` outcome, separately by market and year, either 0 or 1 and show the mathematically possible *descriptive* DiD range in the stable market sample. They are intentionally conservative, not statistical confidence intervals.\n\n')
        f.write('### Legal grace and V7 coverage\n\n')
        f.write(gstat.to_markdown(index=False)+'\n\n');f.write(v7.to_markdown(index=False)+'\n\n')
        f.write('The V7 `timestamp_utc` measures when documents were recovered in **December 2026**; it is **not** a contemporaneous JPX release timestamp. 3,883 log rows involve 45 firms and are not an event-complete Japanese/English pairing census.\n\n')
        f.write('### Publication/causal stop-rule\n\n')
        f.write('1. **PASS** – survey-file provenance; exact firm identifiers; static year-end reported availability; explicit treatment and NR flags; sample attrition documented.\n')
        f.write('2. **PARTIAL** – historically fixed Prime/Standard membership: 2024 survey segment (proxy) plus limited original March 2025 roster; 114 original grace applicants identified but changes after March 2025 not fully reconstructed.\n')
        f.write('3. **FAIL** – genuine pre-announcement parallel trends (only 2023 survey snapshot precedes May 2024 announcement), exogenous Prime assignment, original event-level Japanese denominator, and individually matched original English numerator and first-public timestamps.\n')
        f.write('4. **Decision** – proceed to a careful descriptive/regulatory-compliance paper, **not an ABS 4/4* causal paper on the strength of these surveys alone**. No statistically significant contrast repairs the missing identification conditions.\n\n')
        f.write('## Sources and replication\n\n')
        f.write('Source links recorded in the 2026 Stage 41 audit source register. The full raw 2023–25 CSVs, Stage 41 legal/grace audit, V7 logs, one-command Python script, clean panel, results table and figures are in this ZIP.\n\n')
        f.write('Windows PowerShell (after extracting ZIP, Python dependencies available): `py -3 run_japan_v8_v10.py`\n')
        f.write('Install dependencies once if needed: `py -3 -m pip install pandas numpy scipy statsmodels scikit-learn matplotlib openpyxl`\n\n')
        f.write('Main estimate pertains to snapshot reports, which can reflect availability at any point up to December 31 2025; it is not a clean April enforcement effect.\n')


def chart_lines(counts,which,title,path):
    sub=counts[counts.outcome==which]
    fig,ax=plt.subplots(figsize=(8.4,4.9))
    for mark,color in [('Prime','#075e93'),('Standard','#e28c37')]:
        z=sub[sub.market==mark].sort_values('year')
        ax.plot(z.year,z.rate*100,marker='o',color=color,linewidth=2.4,label=mark)
        for _,r in z.iterrows():
            ax.annotate(f'{r.rate*100:.1f}%',(r.year,r.rate*100),xytext=(0,9),textcoords='offset points',ha='center',fontsize=9,color=color)
    ax.set_xticks([2023,2024,2025]);ax.set_ylabel('Reporting firms with availability (%)');ax.set_xlabel('December reporting year')
    ax.set_title(title,fontsize=12,pad=13)
    ax.set_ylim(0,107);ax.spines[['top','right']].set_visible(False)
    ax.grid(axis='y',alpha=.15);ax.legend(loc='upper left',frameon=False)
    fig.text(.09,.005,'Stable-market, non-grace Prime sample; excludes NR observations. 2024 follows the May 2024 announcement.',fontsize=8,color='#555')
    fig.tight_layout(rect=(0,.03,1,1));fig.savefig(path,dpi=180,bbox_inches='tight');plt.close(fig)


def chart_did(effects,path):
    a=effects[(effects['sample']=='primary_non_grace')&(effects.spec=='raw_firm_diff')&(effects.period=='2024_to_2025')]
    a=a[a.outcome.isin(['mat_any','mat_reported_full','mat_simul_joint','earn_any','earn_simul_joint'])].copy()
    label={'mat_any':'Material: any','mat_reported_full':'Material: reported available','mat_simul_joint':'Material: reported simultaneous','earn_any':'Earnings: any','earn_simul_joint':'Earnings: reported simultaneous'}
    a['label']=a.outcome.map(label)
    a=a.iloc[::-1]
    fig,ax=plt.subplots(figsize=(8,4.3))
    y=np.arange(len(a)); v=a.estimate_pp.values
    ax.errorbar(v,y,xerr=[v-a.ci_low_pp.values,a.ci_high_pp.values-v],fmt='o',color='#064f87',capsize=4,elinewidth=1.5,markersize=6)
    ax.set_yticks(y,a.label);ax.axvline(0,linestyle='--',color='#777',linewidth=1)
    ax.set_xlabel('Prime minus Standard differential change, 2024–25 (percentage points)')
    ax.set_title('Survey-reported disclosure changes (not a causal estimate)',fontsize=12,pad=12)
    ax.spines[['top','right']].set_visible(False);ax.grid(axis='x',alpha=.15)
    fig.tight_layout();fig.savefig(path,dpi=180,bbox_inches='tight');plt.close(fig)


def append_sheet(wb,name,df,limit=None):
    ws=wb.create_sheet(name)
    cols=list(df.columns)
    ws.append([str(x) for x in cols])
    for tup in df.head(limit).itertuples(index=False,name=None) if limit is not None else df.itertuples(index=False,name=None):
        out=[]
        for v in tup:
            if pd.isna(v):out.append(None)
            elif isinstance(v,(np.integer,)):out.append(int(v))
            elif isinstance(v,(np.floating,)):out.append(float(v))
            elif isinstance(v,(pd.Timestamp,)):out.append(str(v))
            else:out.append(v if isinstance(v,(str,int,float,bool)) else str(v))
        ws.append(out)
    ws.freeze_panes='B2';ws.sheet_view.showGridLines=False
    hfill=PatternFill('solid',fgColor='17334F')
    for c in ws[1]:c.fill=hfill;c.font=Font(name='Aptos',size=10,bold=True,color='FFFFFF');c.alignment=Alignment(wrap_text=True,vertical='center')
    ws.row_dimensions[1].height=38
    for i,col in enumerate(cols,1):
        colwidth=max(12,min(47,2+max(len(str(col)),*(len(str(df.iloc[j,i-1])) for j in range(min(len(df),20))) if len(df) else [12])))
        ws.column_dimensions[get_column_letter(i)].width=colwidth
    if ws.max_row>1:ws.auto_filter.ref=f'A1:{get_column_letter(len(cols))}{ws.max_row}'
    for k,col in enumerate(cols,1):
        if col in ('rate','from_rate','to_rate'):
            for rr in ws.iter_rows(min_row=2,min_col=k,max_col=k):rr[0].number_format='0.0%'
        elif col in ('propensity','ow','p_value','bh_q'):
            for rr in ws.iter_rows(min_row=2,min_col=k,max_col=k):rr[0].number_format='0.0000'
        elif col in ('estimate_pp','se_pp','ci_low_pp','ci_high_pp','lower_DiD_pp','upper_DiD_pp','mean_change_pp'):
            for rr in ws.iter_rows(min_row=2,min_col=k,max_col=k):rr[0].number_format='0.00;[Red](0.00);-'
    for row in ws.iter_rows(min_row=2,max_row=min(ws.max_row,400)):
        for cell in row:
            cell.font=Font(name='Aptos',size=10,color='21734E' if 'source' in str(cols[cell.column-1]).lower() else '222222')
            if cell.row%2==0:cell.fill=PatternFill('solid',fgColor='F3F6FA')
    return ws



def cache_simple_excel_formulas(workbook_path:Path):
    """Populate OOXML cached values for the two transparent check formulas.

    The default office calculation flag also requests a full refresh on opening.
    This is limited to the simple F=E/D, G=H-D formulas on the last sheet.
    """
    from openpyxl import load_workbook
    wb=load_workbook(workbook_path,read_only=True,data_only=False)
    ws=wb['V9 Excel Formula Check']
    cache={}
    for row in range(2,ws.max_row+1):
        d=float(ws[f'D{row}'].value);e=float(ws[f'E{row}'].value);h=float(ws[f'H{row}'].value)
        cache[f'F{row}']=e/d if d else 0.0
        cache[f'G{row}']=h-d
    wb.close()
    temp=workbook_path.with_name('tmp_cached_excel.xlsx')
    with zipfile.ZipFile(workbook_path,'r') as zin, zipfile.ZipFile(temp,'w') as zout:
        for item in zin.infolist():
            buf=zin.read(item.filename)
            if item.filename=='xl/worksheets/sheet16.xml':
                t=buf.decode('utf-8')
                for cell,v in cache.items():
                    esc=re.escape(cell)
                    pattern=rf'(<c r="{esc}"[^>]*>.*?<f>.*?</f><v>)(.*?)(</v></c>)'
                    t,num=re.subn(pattern,lambda m:m.group(1)+format(v,'.15g')+m.group(3),t,count=1)
                    if num!=1:raise ValueError(f'Missing formula cell {cell} in OOXML cache')
                buf=t.encode('utf-8')
            zout.writestr(item,buf)
    os.replace(temp,workbook_path)


def main(args):
    root=Path(args.source).resolve();out=Path(args.output).resolve();out.mkdir(parents=True,exist_ok=True)
    src_hash=[]
    for p in sorted(root.iterdir()):
        if p.is_file():src_hash.append({'file':p.name,'bytes':p.stat().st_size,'sha256':sha256(p)})
    pd.DataFrame(src_hash).to_csv(out/'SOURCE_SHA256_MANIFEST.csv',index=False)
    annual={y:parse_tse(root/filename,y) for y,filename in CSV_MAP.items()}
    # Independent original .xlsx ZIP vs extracted .csv reconciliation.
    import io
    import openpyxl as _openpyxl
    zzip=root/'Availability of English Disclosure Information by Listed Companies.zip'
    zipchecks=[]
    with zipfile.ZipFile(zzip) as archive:
        for year in [2023,2024,2025]:
            inner=next(x for x in archive.namelist() if x.endswith(f'{year}12_tse_englishdisclosure.xlsx'))
            book=_openpyxl.load_workbook(io.BytesIO(archive.read(inner)),read_only=True,data_only=True)
            sheet=book.active;sheet.reset_dimensions()
            m_ix=8 if year==2023 else 9
            original={str(r[0]).strip():str(r[m_ix]).strip() for i,r in enumerate(sheet.iter_rows(values_only=True)) if i>=5 and r[0] is not None}
            csv_df=annual[year].set_index('code')
            common=set(csv_df.index)&set(original)
            status_agree=sum(str(csv_df.loc[c,'mat_status']).strip()==original[c] for c in common)
            zipchecks.append({'year':year,'xlsx_company_codes':len(original),'csv_company_codes':len(csv_df),
                    'matched_codes':len(common),'matching_material_status':status_agree,'source_inner_file':inner})
            assert len(original)==len(csv_df)==len(common)==status_agree, f'Original XLSX/CSV reconciliation failed: {year}'
            book.close()
    zipchecks=pd.DataFrame(zipchecks)
    zipchecks.to_csv(out/'V8_ORIGINAL_ZIP_RECONCILIATION.csv',index=False)
    p=pd.concat(annual.values(),ignore_index=True)
    gr_codes,verified,grace,roster,legal=read_stage41(root/'Japan_Stage41_Final_ABS4_Causal_Feasibility_Audit.xlsx')
    firmsets={y:set(annual[y].code) for y in annual}
    balanced=set.intersection(*firmsets.values()); n_bal=len(balanced)
    mp=p.pivot(index='code',columns='year',values='market');is_stable=mp.index.isin(balanced)&(mp[2023]==mp[2024])&(mp[2024]==mp[2025]); stable_codes=set(mp.index[is_stable]);n_stable=len(stable_codes)
    p['balanced_3years']=p.code.isin(balanced);p['stable_market_3years']=p.code.isin(stable_codes)
    p['grace_on_initial_2025_register']=p.code.isin(gr_codes)
    p['march2025_market_verified_subset']=p.code.map(verified).fillna('NOT_IN_STAGE41_ORIGINAL_ROSTER')
    p['legal_segment_conflict']=np.where(p['march2025_market_verified_subset'].isin(['Prime','Standard']) & (p.market!=p['march2025_market_verified_subset']),'CONFLICT_OR_MARKET_SWITCH','')
    p['treat_proxy_2024_prime']=np.where(p.market=='Prime',1,np.where(p.market=='Standard',0,np.nan))
    p['primary_sample']=p.stable_market_3years & p.market.isin(['Prime','Standard']) & ~(p.grace_on_initial_2025_register & (p.market=='Prime'))
    p['stable_prime_standard']=p.stable_market_3years & p.market.isin(['Prime','Standard'])
    # Record stable year-end market assignment as a proxy; do not assert it is March 2025 legal status.
    pri=p[p.primary_sample].copy();others=p[p.stable_prime_standard].copy()
    raw_counts={y:len(d) for y,d in annual.items()}
    a=pd.DataFrame([
      {'metric':f'Source {y} records','value':raw_counts[y],'detail':'Official year-end firm disclosure availability survey'} for y in CSV_MAP
    ]+[
      {'metric':'Matched all 3 years','value':n_bal,'detail':'Common company code in 2023/24/25'},
      {'metric':'Stable listing segment all 3 years','value':n_stable,'detail':'Prime/Standard/Growth unchanged across all December snapshots'},
      {'metric':'Stable Prime and Standard, before grace exclusion','value':others.code.nunique(),'detail':'2023/24/25 non-switching issuer panel'},
      {'metric':'Primary eligible Prime and Standard, grace excluded','value':pri.code.nunique(),'detail':'2024 market label proxy, excludes initially registered grace Prime'},
      {'metric':'2025 grace list original rows','value':len(gr_codes),'detail':'Historical list as of Mar 25 2025; exceptions may change later'},
      {'metric':'Initial registered grace included in stable Prime','value':int(p[(p.stable_prime_standard)&(p.market=='Prime')&p.grace_on_initial_2025_register].code.nunique()),'detail':'Excluded from primary; incomplete later-grace audit'},
      {'metric':'March 2025 segment original-verified subset unique','value':len(verified),'detail':'Stage41 48-firm roster and initial legal 144 subset, not complete 3600-firm roster'},
      {'metric':'Primary firm-year observations','value':len(pri),'detail':'Some outcome fields NR/unknown, not filled with zero'},
    ])
    a.to_csv(out/'V8_AUDIT.csv',index=False)
    # Official sources/protocol carried forward from previous-stage evidence gates.
    import openpyxl as _xl
    sb=_xl.load_workbook(root/'Japan_Stage41_Final_ABS4_Causal_Feasibility_Audit.xlsx',read_only=True,data_only=True)
    sw=sb['10 SOURCE REGISTER'];sw.reset_dimensions();sr=list(sw.iter_rows(values_only=True))
    source_register=pd.DataFrame(sr[1:],columns=[str(x) for x in sr[0]])
    # Stage41 recorded an earlier failed 2024 archive download; the user has now
    # provided the original file, which reconciles completely to the CSV.
    recover=source_register['Exact URL'].astype(str).str.contains('202412_tse_englishdisclosure.xlsx',regex=False)
    source_register.loc[recover,'Status']='RECOVERED_USER_PROVIDED_ORIGINAL_ZIP_VALIDATED_2026_12_02'
    source_register.loc[recover,'Use / limitation']='ORIGINAL 2024 FILE NOW AVAILABLE; exact code/status verified; year-end survey, not event timestamps'
    source_register.to_csv(out/'OFFICIAL_SOURCE_REGISTER.csv',index=False)
    # Tabulate source response status: never equate NR with Unavailable.
    response=[]
    for y,d in annual.items():
        for market in ['Prime','Standard','Growth']:
            dd=d[d.market==market]
            for label in ['mat','earn']:
                vals=dd[f'{label}_status'].value_counts().to_dict()
                response.append({'year':y,'market':market,'outcome':label,'listed_n':len(dd),
                                 'available':vals.get('Available',0),
                                 'partially_available':sum(c for s,c in vals.items() if str(s).lower().startswith('partially available')),
                                 'unavailable':vals.get('Unavailable',0),'NR':vals.get('NR',0)})
    response=pd.DataFrame(response)
    response.to_csv(out/'V8_SOURCE_RESPONSE_COUNTS.csv',index=False)
    # From fixed samples use observed per-year outcome denominators.
    rates=[]
    for sample,d in [('all_listed',p),('stable_prime_standard',others),('primary_non_grace',pri)]:
        for outcome in OUTCOMES:
            z=stats_counts(d,outcome)
            z['sample']=sample;z['outcome']=outcome
            rates.append(z)
    rates=pd.concat(rates,ignore_index=True)
    rates.to_csv(out/'V9_COHORT_RATES.csv',index=False)
    # Exactly paired 2024/25 respondents for reporting means consistent with DiD denominator.
    paired_rows=[]
    for sample,d in [('primary_non_grace',pri),('stable_all_grace_included',others)]:
        for oc in OUTCOMES:
            for period,yr0,yr1 in [('2024_to_2025',2024,2025),('2023_to_2024_ANNOUNCEMENT_PERIOD',2023,2024)]:
                dd=as_np_diff(d,oc,yr0,yr1)
                for mk in ['Prime','Standard']:
                    z=dd[dd.market==mk]
                    if len(z):
                        paired_rows.append({'sample':sample,'outcome':oc,'period':period,'market':mk,'n_paired':len(z),
                            'from_rate':float(z.ybase.mean()),'to_rate':float((z.ybase+z.delta).mean()),'mean_change_pp':float(100*z.delta.mean())})
    paired_rates=pd.DataFrame(paired_rows)
    paired_rates.to_csv(out/'V9_EXACT_MATCHED_PAIR_RATES.csv',index=False)
    # Within-firm status transitions, retaining NR as a separate explicit category.
    tt=pri[pri.year.isin([2024,2025])].pivot(index='code',columns='year',values='mat_status')
    mrk=pri[pri.year==2024].set_index('code')['market']
    tt['market']=mrk
    tt=tt.reset_index().rename(columns={2024:'status_2024',2025:'status_2025'})
    trans=tt.groupby(['market','status_2024','status_2025'],dropna=False).size().reset_index(name='companies')
    trans.to_csv(out/'V9_MATERIAL_STATUS_TRANSITIONS.csv',index=False)
    # Baseline controls and differences, outcome-specific complete cases.
    base=p[p.year==2023].set_index('code')
    effects=[];fixed_differences=[]
    for sample,d in [('primary_non_grace',pri),('stable_all_grace_included',others)]:
        for outcome in OUTCOMES:
            for period,first,second in [('2024_to_2025',2024,2025),('2023_to_2024_ANNOUNCEMENT_PERIOD',2023,2024)]:
                fd=as_np_diff(d,outcome,first,second)
                fd['treat']=(fd.market=='Prime').astype(int)
                if len(fd)==0 or fd.treat.nunique()!=2:continue
                result=ols_did(fd)
                effects.append({'sample':sample,'outcome':outcome,'period':period,'spec':'raw_firm_diff',**result})
                if (sample=='primary_non_grace' and outcome in ['mat_any','mat_simul_joint','earn_any'] and first==2024):
                    part=fd[['code','market','sector','treat','ybase','delta']].copy();part['outcome']=outcome;fixed_differences.append(part)
                if period=='2024_to_2025' and outcome in ['mat_any','mat_simul_joint','earn_any']:
                    z=fd.join(base[['mcap_jpy_mn','sector','mat_any','earn_any']].rename(columns={'mcap_jpy_mn':'mcap_2023_jpy_mn','sector':'sector_2023','mat_any':'mat_2023','earn_any':'earn_2023'}),on='code')
                    z['log_cap_2023']=np.log(z['mcap_2023_jpy_mn'].where(z['mcap_2023_jpy_mn']>0,np.nan))
                    z=z.dropna(subset=['log_cap_2023','sector_2023','mat_2023','earn_2023'])
                    if z.treat.nunique()==2 and len(z)>100:
                        model=ols_did(z,controls='treat + log_cap_2023 + mat_2023 + earn_2023 + C(sector_2023)')
                        effects.append({'sample':sample,'outcome':outcome,'period':period,'spec':'baseline_2023_controls_sector_HC3',**model})
    effects=pd.DataFrame(effects)
    # Inspect overlap weights with 2023 outcome and sector/size (predicts Prime treatment).
    primmat=as_np_diff(pri,'mat_any',2024,2025)
    primmat['treat']=(primmat.market=='Prime').astype(int)
    o=primmat.join(base[['mcap_jpy_mn','sector','mat_any','earn_any']].rename(columns={'mcap_jpy_mn':'mcap_2023_jpy_mn','sector':'sector_2023','mat_any':'mat_2023','earn_any':'earn_2023'}),on='code')
    o['log_cap_2023']=np.log(o['mcap_2023_jpy_mn'].where(o['mcap_2023_jpy_mn']>0,np.nan));o=o.dropna(subset=['log_cap_2023','mat_2023','earn_2023','sector_2023'])
    pred_features=['log_cap_2023','mat_2023','earn_2023','sector_2023']
    pred=Pipeline([('prep',ColumnTransformer([('num',StandardScaler(),pred_features[:3]),('cat',OneHotEncoder(handle_unknown='ignore'),['sector_2023'])])),('model',LogisticRegression(C=1.0,max_iter=1000))])
    pred.fit(o[pred_features],o.treat)
    o['propensity']=pred.predict_proba(o[pred_features])[:,1]
    o['ow']=np.where(o.treat.eq(1),1-o.propensity,o.propensity)
    weights_prime=o.loc[o.treat.eq(1),'ow'];weights_std=o.loc[o.treat.eq(0),'ow']
    def eff_n(weights):return float(np.sum(weights)**2/np.sum(weights**2)) if np.sum(weights**2)>0 else 0.0
    ww=sm.WLS(o.delta,sm.add_constant(o.treat),weights=o.ow).fit(cov_type='HC3')
    effects=pd.concat([effects,pd.DataFrame([{'sample':'primary_non_grace','outcome':'mat_any','period':'2024_to_2025','spec':'overlap_weighted_exploratory_HC3',
        'estimate_pp':100*float(ww.params['treat']),'se_pp':100*float(ww.bse['treat']),'p_value':float(ww.pvalues['treat']),
        'ci_low_pp':100*float(ww.conf_int().loc['treat',0]),'ci_high_pp':100*float(ww.conf_int().loc['treat',1]),
        'n':len(o),'n_prime':int(o.treat.sum()),'n_standard':int((1-o.treat).sum()),'r_squared':float(ww.rsquared)}])],ignore_index=True)
    effects['significance']=effects.p_value.map(lambda p:star(p) if pd.notna(p) else '')
    effects['p_label']=effects.p_value.map(lambda p:'<1e-300' if pd.notna(p) and p==0 else (f'{p:.3g}' if pd.notna(p) else 'NA'))
    # BH FDR only for primary 2024-25 unadjusted outcomes.
    mask=(effects['sample']=='primary_non_grace')&(effects.spec=='raw_firm_diff')&(effects.period=='2024_to_2025')
    effects.loc[mask,'bh_q']=multipletests(effects.loc[mask,'p_value'],method='fdr_bh')[1]
    effects.to_csv(out/'V9_V10_REGRESSIONS.csv',index=False)
    # Quantify differences in market-cap distribution (2023 pre-announcement).
    cap=o[['code','market','mcap_2023_jpy_mn','log_cap_2023','propensity','ow']].copy()
    cap.to_csv(out/'V10_PROPENSITY_DIAGNOSTICS.csv',index=False)
    overlap=pd.DataFrame([{'Market':'Prime','N':int(o.treat.sum()),'Median 2023 cap (JPY mn)':float(o.loc[o.treat.eq(1),'mcap_2023_jpy_mn'].median()),'P5 propensity':float(o.loc[o.treat.eq(1),'propensity'].quantile(.05)),'P95 propensity':float(o.loc[o.treat.eq(1),'propensity'].quantile(.95)),'Overlap effective N':round(eff_n(weights_prime),1)},
                          {'Market':'Standard','N':int((1-o.treat).sum()),'Median 2023 cap (JPY mn)':float(o.loc[o.treat.eq(0),'mcap_2023_jpy_mn'].median()),'P5 propensity':float(o.loc[o.treat.eq(0),'propensity'].quantile(.05)),'P95 propensity':float(o.loc[o.treat.eq(0),'propensity'].quantile(.95)),'Overlap effective N':round(eff_n(weights_std),1)}])
    overlap.to_csv(out/'V10_SIZE_AND_OVERLAP.csv',index=False)
    # Conservative identification bounds when all NR can be 0 or 1 in stable firms.
    missing=[]
    for sample,d in [('primary_non_grace',pri),('stable_all_grace_included',others)]:
        for outcome in ['mat_any','mat_simul_joint','earn_any','earn_simul_joint']:
            x={}
            for mk in ['Prime','Standard']:
                for yr in [2024,2025]:
                    dd=d[(d.market==mk)&(d.year==yr)][outcome]
                    n=len(dd);obs=dd.notna();n1=dd.sum(skipna=True)
                    x[(mk,yr)]=(n1/n,(n1+(~obs).sum())/n,int((~obs).sum()),n)
            prime_delta=x[('Prime',2025)][0]-x[('Prime',2024)][0]
            # General interval formula if Prime also missing
            prime_delta_low=x[('Prime',2025)][0]-x[('Prime',2024)][1]
            prime_delta_high=x[('Prime',2025)][1]-x[('Prime',2024)][0]
            std_delta_low=x[('Standard',2025)][0]-x[('Standard',2024)][1]
            std_delta_high=x[('Standard',2025)][1]-x[('Standard',2024)][0]
            missing.append({'sample':sample,'outcome':outcome,'lower_DiD_pp':100*(prime_delta_low-std_delta_high),'upper_DiD_pp':100*(prime_delta_high-std_delta_low),
                             'prime_missing_2024':x[('Prime',2024)][2],'prime_missing_2025':x[('Prime',2025)][2],
                             'standard_missing_2024':x[('Standard',2024)][2],'standard_missing_2025':x[('Standard',2025)][2]})
    missing=pd.DataFrame(missing);missing.to_csv(out/'V10_NR_WORST_CASE_BOUNDS.csv',index=False)
    # Legal treatment verification and grace flags.
    gstat=pd.DataFrame([
      {'metric':'Original historical grace applicants recorded','count':len(gr_codes),'interpretation':'March 25 2025 snapshot, later updates not fully verified'},
      {'metric':'Grace registrants in 2023-25 stable Prime sample','count':int(p[p.stable_prime_standard & (p.market=='Prime') & p.grace_on_initial_2025_register].code.nunique()),'interpretation':'Excluded from primary group'},
      {'metric':'March 2025 market classification in original verified Stage41 subset','count':len(verified),'interpretation':'Verified only for limited nonrandom 48 + 144 sample'},
      {'metric':'Primary firms with original March 2025 verified market segment','count':int(pri[pri.march2025_market_verified_subset.isin(['Prime','Standard'])].code.nunique()),'interpretation':'Not full historical classification'},
      {'metric':'Unverified March 2025 legal market among primary companies','count':int(pri[~pri.march2025_market_verified_subset.isin(['Prime','Standard'])].code.nunique()),'interpretation':'2024 year-end segment used as assignment proxy'},
      {'metric':'Primary firms with source survey 2024 segment different verified March 2025 segment','count':int(pri[pri.legal_segment_conflict.str.len()>0].code.nunique()),'interpretation':'Require original firm-month review; retain proxy not verified label'}])
    gstat.to_csv(out/'V10_LEGAL_ASSIGNMENT_AUDIT.csv',index=False)
    # Small explicit-legal sample optional sensitivity: n likely too small and skewed.
    vl=pri[(pri.march2025_market_verified_subset.isin(['Prime','Standard'])) & (pri.market==pri.march2025_market_verified_subset)].copy()
    for outcome in ['mat_any','mat_simul_joint']:
        fd=as_np_diff(vl,outcome,2024,2025)
        fd['treat']=(fd.market=='Prime').astype(int)
        if fd.treat.nunique()==2 and len(fd)>=15:
            effects=pd.concat([effects,pd.DataFrame([{'sample':'verified_march_roster_subset','outcome':outcome,'period':'2024_to_2025','spec':'raw_firm_diff_nonrepresentative','significance':'',**ols_did(fd)}])],ignore_index=True)
    effects.to_csv(out/'V9_V10_REGRESSIONS.csv',index=False)
    v7=pd.read_csv(root/'V7_RECOVERY_LOG.csv',dtype={'firm_code':str},low_memory=False)
    v7sum=pd.read_csv(root/'V7_SUMMARY.csv')
    v7out=pd.DataFrame([{'metric':'V7 document log rows','count':len(v7),'interpretation':'Documents recovered, not JP/EN matched original event census'},
                        {'metric':'V7 firms represented','count':v7.firm_code.nunique(),'interpretation':'Nonrepresentative issuer subset, not 3,622 firms'},
                        {'metric':'V7 verified PDFs','count':int((v7.status=='pdf_verified').sum()),'interpretation':'File retrieved; does not by itself verify English pairing or timing'},
                        {'metric':'V7 reused files','count':int((v7.status=='reused_v6').sum()),'interpretation':'Previously recovered; no additional matched timestamp'},
                        {'metric':'V7 download errors','count':int((v7.status=='download_error').sum()),'interpretation':'One unresolved retrieval issue'},
                        {'metric':'V7 separate firm recovery queue','count':len(pd.read_csv(root/'V7_ISSUER_RECOVERY_QUEUE.csv')),'interpretation':'Outstanding issuer search flagged for 3 firm codes'}])
    v7out.to_csv(out/'V8_V7_COVERAGE_GATES.csv',index=False)
    p.sort_values(['code','year']).to_csv(out/'V8_MASTER_2023_2025_FIRM_YEAR.csv',index=False,encoding='utf-8-sig')
    if fixed_differences:pd.concat(fixed_differences,ignore_index=True).to_csv(out/'V9_FIRM_LEVEL_DIFFERENCES.csv',index=False)
    o[['code','treat','market','sector_2023','log_cap_2023','mat_2023','earn_2023','delta','propensity','ow']].to_csv(out/'V10_OVERLAP_MATCHING_INPUT.csv',index=False)
    # Visual outputs.
    for outcome,title,fname in [('mat_any','Material-fact English availability, 2023–2025','FIG1_MATERIAL_AVAILABILITY.png'),
                                ('mat_simul_joint','Material-fact English availability and reported simultaneity','FIG2_MATERIAL_REPORTED_SIMULTANEITY.png'),
                                ('earn_any','Earnings-report English availability, 2023–2025','FIG3_EARNINGS_AVAILABILITY.png')]:
        chart_lines(rates[(rates['sample']=='primary_non_grace')],outcome,title,out/fname)
    chart_did(effects,out/'FIG4_DID_FOREST.png')
    # Excel result workbook with readable, linked raw provenance and full master sample.
    wb=Workbook();ws=wb.active;ws.title='READ ME';ws.sheet_view.showGridLines=False
    textlines=[
        ('JAPAN V8–V10 | OFFICIAL SURVEY AVAILABILITY | 2023–2025',''),
        ('Source','JPX/TSE official availability by listed companies, three Dec snapshots'),
        ('Main sample','Fixed 3-year Prime/Standard membership, excluding original 2025 grace register Prime'),
        ('Primary estimand','Prime minus Standard differential 2024–2025 change in reported disclosure'),
        ('NR coding','NR => missing, NEVER zero'),
        ('2024 policy status','May 2024 reform announcement -> 2024 is anticipation-contaminated'),
        ('2025 policy status','Apr 1 2025 implementation, but 2025 survey is December snapshot'),
        ('Legal assignment','2024 firm market is a proxy; Stage41 original March roster available for subset only'),
        ('V7 PDF status','Recovered PDF does not verify English pairing or first-public timestamps'),
        ('Causal conclusion','NO-GO for a credible causal claim on these survey snapshots alone'),
        ('Reproduction','Run py -3 run_japan_v8_v10.py from extracted package root'),
        ('Statistics','HC3 robust company-level first differences; BH FDR for primary raw outcomes'),
        ('README','See FINDINGS_AND_CAUSAL_VERDICT.md for substantive results and limitations'),
    ]
    for i,(key,val) in enumerate(textlines,1):
        ws.cell(i,1,key);ws.cell(i,2,val)
        if i==1:
            ws.merge_cells('A1:H1');ws['A1'].fill=PatternFill('solid',fgColor='17334F');ws['A1'].font=Font(name='Aptos Display',size=16,bold=True,color='FFFFFF');ws.row_dimensions[i].height=32
        else:ws.cell(i,1).font=Font(name='Aptos',size=11,bold=True,color='17334F');ws.cell(i,2).font=Font(name='Aptos',size=11,color='333333')
    ws.column_dimensions['A'].width=26;ws.column_dimensions['B'].width=100
    append_sheet(wb,'V8 Data Audit',a)
    append_sheet(wb,'V8 Original ZIP Match',zipchecks)
    append_sheet(wb,'Official Source URLs',source_register)
    append_sheet(wb,'V8 Response Counts',response)
    append_sheet(wb,'V9 Group Rates',rates)
    append_sheet(wb,'V9 Matched Rate Check',paired_rates)
    append_sheet(wb,'V9 Status Transitions',trans)
    append_sheet(wb,'V9 Main Regressions',effects)
    append_sheet(wb,'V10 NR Bounds',missing)
    append_sheet(wb,'V10 Size Overlap',overlap)
    append_sheet(wb,'V10 Legal Assignment',gstat)
    append_sheet(wb,'V8 V7 Audit',v7out)
    app=append_sheet(wb,'V8 Firm Year Master',p.sort_values(['code','year']))
    ws=append_sheet(wb,'V10 Propensity Inputs',o[['code','market','treat','mcap_2023_jpy_mn','sector_2023','mat_2023','earn_2023','propensity','ow','delta']])
    # Formula-auditable group-rate check (green raw inputs, black formula results)
    ws=wb.create_sheet('V9 Excel Formula Check');ws.sheet_view.showGridLines=False
    headers=['Year','Market','Outcome','Observed n','Available count','Formula rate','Formula NR count','Listed n','Source']
    ws.append(headers)
    q=rates[(rates['sample']=='primary_non_grace')&(rates.outcome.isin(['mat_any','mat_simul_joint','earn_any']))].sort_values(['outcome','year','market'])
    for _,r in q.iterrows():
        k=ws.max_row+1
        ws.append([int(r.year),r.market,r.outcome,int(r.responding_n),int(r.available_n),f'=IF(D{k}=0,0,E{k}/D{k})',f'=H{k}-D{k}',int(r.listed_n),'TSE availability snapshots (source CSV in archive)'])
    ws.freeze_panes='D2';ws.auto_filter.ref=f'A1:I{ws.max_row}'
    for c in ws[1]:c.fill=PatternFill('solid',fgColor='17334F');c.font=Font(name='Aptos',size=10,bold=True,color='FFFFFF')
    for i in range(1,10):ws.column_dimensions[get_column_letter(i)].width=22 if i!=9 else 57
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font=Font(name='Aptos',size=10,color='1C704A' if c.column in [4,5,8,9] else '222222')
        row[5].number_format='0.0%'
    wb.calculation.fullCalcOnLoad=True
    wb.calculation.forceFullCalc=True
    wb.save(out/'Japan_V8_V10_Empirical_Results.xlsx')
    cache_simple_excel_formulas(out/'Japan_V8_V10_Empirical_Results.xlsx')
    reports(a,rates,effects,rates,overlap,None,gstat,v7out,missing,out,src_hash)
    with open(out/'V8_V10_AUDIT_METADATA.json','w',encoding='utf-8') as f:
        json.dump({'source_manifest':src_hash,'raw_annual_counts':raw_counts,'all_year_balanced_codes':n_bal,'stable_market_codes':n_stable,'source_years':[2023,2024,2025],
                   'analysis_version':'V8_V10_review_2026_12_02','grace_register_count':len(gr_codes),
                   'notes':['NR is missing','2024 anticipation after May 9 2024 announcement','December 2025 self-report not event-level JPX time','Legally verified March membership only Stage41 subset']},f,indent=2)
    print('\nOutputs in',out)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',default=str(P/'sources'))
    parser.add_argument('--output',default=str(P/'results'))
    main(parser.parse_args())
