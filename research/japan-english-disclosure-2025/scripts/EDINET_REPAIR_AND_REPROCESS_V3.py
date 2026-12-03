#!/usr/bin/env python3
"""Safe cache-first EDINET ownership repair, preserving Japan Route 2 market prices.

Writes a new audited ownership file only from fully consistent EDINET facts.
Pre-existing raw EDINET ZIPs, price caches and prices CSV are never deleted.
"""
from __future__ import annotations
import argparse, collections, csv, datetime as dt, getpass, hashlib, json, os, shutil, subprocess, sys, time, zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'outputs'
IN=ROOT/'inputs'
ZIPCACHE=ROOT/'cache'/'edinet_csv_zip'
INDEX=OUT/'EDINET_ANNUAL_REPORT_INDEX.csv'
MAIN=ROOT/'acquire_route2.py'
PARSER=ROOT/'edinet_parser_v3.py'


def safe_copy_before_overwrite(path):
    if path.exists() and path.stat().st_size:
        target=path.with_name(path.name+'.before_v3_backup')
        if not target.exists():shutil.copy2(path,target)


def patch_future_runs():
    if not MAIN.exists():
        raise RuntimeError('acquire_route2.py missing. Run inside Japan_Route2_Data_Collector.')
    content=MAIN.read_text(encoding='utf-8')
    inject='\nfrom edinet_parser_v3 import extract_ownership_from_csv_zip  # audited percentage-unit fix\n'
    if inject.strip() in content:
        return 'Already patched for future EDINET runs.'
    target='\ndef edinet_history(sess,key,codes,start,end):'
    if target not in content:
        raise RuntimeError('Unexpected collector version; stopped rather than altering code.')
    safe_copy_before_overwrite(MAIN)
    MAIN.write_text(content.replace(target,inject+target,1),encoding='utf-8')
    return 'Fixed original collector for future runs; previous version backed up.'


def make_http_session():
    import requests
    s=requests.Session()
    s.headers.update({'User-Agent':'JapanRoute2AcademicResearch/1.2 (EDINET annual XBRL source audit)'})
    return s


def redacted(s,key):return str(s).replace(key,'[KEY REDACTED]') if key else str(s)


def download_one(session,doc,key):
    import requests
    url='https://api.edinet-fsa.go.jp/api/v2/documents/'+doc
    for attempt in range(4):
        try:
            r=session.get(url,params={'type':5,'Subscription-Key':key},timeout=90)
            if r.status_code in (429,500,502,503,504):raise requests.HTTPError('Transient HTTP '+str(r.status_code))
            r.raise_for_status()
            if not r.content.startswith(b'PK\x03\x04') or not zipfile.is_zipfile(__import__('io').BytesIO(r.content)):
                raise ValueError('EDINET returned a response that is not a ZIP')
            return r.content
        except (requests.RequestException,ValueError) as ex:
            if attempt==3:raise RuntimeError(type(ex).__name__+': '+redacted(ex,key)[:180])
            time.sleep(2**(attempt+1))
    raise RuntimeError('Download exhausted retries')


def main():
    import pandas as pd
    from edinet_parser_v3 import extract_ownership_from_csv_zip, selftest
    p=argparse.ArgumentParser(description='Fix percent-unit scaling and reprocess cached EDINET annual ZIPs')
    p.add_argument('--retry-missing',action='store_true',help='Download only ZIPs absent from the existing ZIP cache using EDINET key')
    p.add_argument('--skip-build',action='store_true',help='Skip recomputing monthly output tables')
    p.add_argument('--skip-package',action='store_true',help='Skip final upload ZIP')
    p.add_argument('--selftest-only',action='store_true',help='Run safe synthetic parser tests and exit')
    opts=p.parse_args()
    selftest()
    if opts.selftest_only:return
    if not INDEX.exists():
        raise RuntimeError('EDINET_ANNUAL_REPORT_INDEX.csv not found. First finish the EDINET index scan; keep existing prices.')
    OUT.mkdir(exist_ok=True)
    ZIPCACHE.mkdir(parents=True,exist_ok=True)
    print(patch_future_runs(),flush=True)
    df=pd.read_csv(INDEX,dtype=str,keep_default_na=False)
    cols=['code','edinet_doc_id','filing_date','fiscal_period_end']
    if any(k not in df.columns for k in cols):raise RuntimeError('EDINET index missing columns: '+str(cols))
    df=df[df['edinet_doc_id'].str.match(r'^S[0-9A-Z]{7,}$',na=False)].copy()
    df=df[df['filing_date'].str.match(r'^20\d{2}-\d{2}-\d{2}',na=False)&df['fiscal_period_end'].str.match(r'^20\d{2}-\d{2}-\d{2}',na=False)].copy()
    df=df.sort_values(['filing_date','edinet_doc_id']).drop_duplicates(['code','fiscal_period_end'],keep='first')
    idx=df.to_dict('records')
    missing=[r for r in idx if not (ZIPCACHE/(r['edinet_doc_id']+'.zip')).exists()]
    print(f'Indexed {len(idx)} first annual filings: {len(idx)-len(missing)} ZIPs cached; {len(missing)} not cached.',flush=True)
    session=None;key=''
    network_failed={}
    if missing and opts.retry_missing:
        print('EDINET API key required only for missing ZIPs; key is hidden and never saved.')
        key=os.environ.get('EDINET_API_KEY','').strip()
        if not key:
            try:key=getpass.getpass('Enter EDINET key (ENTER = cached-only mode): ').strip()
            except (EOFError,KeyboardInterrupt):key=''
        if key:session=make_http_session()
        else:print('No key supplied; recovering cached files only.',flush=True)
    if session:
        for j,r in enumerate(missing,1):
            doc=r['edinet_doc_id'];f=ZIPCACHE/(doc+'.zip')
            if f.exists():continue
            try:
                b=download_one(session,doc,key)
                part=f.with_suffix('.partial')
                part.write_bytes(b)
                part.replace(f)
                time.sleep(1.3)
            except Exception as ex:
                network_failed[doc]=redacted(ex,key)[:180]
                if len(network_failed)<=10:print('EDINET retry error',doc,network_failed[doc],flush=True)
            if j%100==0:print(f'Retry progress: {j}/{len(missing)}; missing-download failures {len(network_failed)}.',flush=True)
    validated=[];audit_rows=[];flagged=[]
    for n,r in enumerate(idx,1):
        doc=r['edinet_doc_id'];file=ZIPCACHE/(doc+'.zip')
        info={'code':str(r['code']),'edinet_doc_id':doc,'fiscal_period_end':r['fiscal_period_end'],'filing_date':r['filing_date']}
        if not file.exists():
            a={'quality':'MISSING_CACHED_ZIP','download_error':network_failed.get(doc,'Not downloaded')}
            result=None
        else:
            try:
                raw=file.read_bytes()
                result,a=extract_ownership_from_csv_zip(raw)
            except Exception as ex:
                result=None;a={'quality':'PARSER_EXCEPTION','reason':type(ex).__name__+': '+str(ex)[:180]}
        row={**info,**a}
        audit_rows.append(row)
        if result is None:
            flagged.append({**info,'quality':a.get('quality','UNCLASSIFIED'),'details':json.dumps(a,ensure_ascii=False)[:1400]})
        else:
            validated.append({**info,
               'foreign_ownership_pct':result['foreign_ownership_pct'],
               'source_url':'https://api.edinet-fsa.go.jp/api/v2/documents/'+doc+'?type=5',
               'quality':result['quality'],
               'foreign_nonindividual_units':result['foreign_nonindividual_units'],
               'foreign_individual_units':result['foreign_individual_units'],
               'total_units':result['total_units'],
               'reported_percent_sum':result['reported_percent_sum'],
               'computed_units_percent':result['computed_units_percent'],
               'sha256_csv_zip':hashlib.sha256(raw).hexdigest(),
               'pct_scale_selected':a.get('pct_scale_selected','none'),
               'seven_unit_total_gap':a.get('seven_unit_total_gap',''),
               'percent_vs_units_difference_pp':a.get('percent_vs_units_difference_pp','')})
        if n%250==0:print(f'Parsed {n}/{len(idx)} cached/source EDINET filings; {len(validated)} verified, {len(flagged)} flagged.',flush=True)
    basecols=['code','fiscal_period_end','filing_date','foreign_ownership_pct','source_url','edinet_doc_id']
    full=pd.DataFrame(validated,columns=basecols+['quality','foreign_nonindividual_units','foreign_individual_units','total_units','reported_percent_sum','computed_units_percent','sha256_csv_zip','pct_scale_selected','seven_unit_total_gap','percent_vs_units_difference_pp'])
    flags=pd.DataFrame(flagged,columns=['code','edinet_doc_id','fiscal_period_end','filing_date','quality','details'])
    audit=pd.DataFrame(audit_rows)
    full.to_csv(OUT/'EDINET_OWNERSHIP_RECOVERED_V3.csv',index=False)
    flags.to_csv(OUT/'EDINET_OWNERSHIP_NEEDS_REVIEW_V3.csv',index=False)
    audit.to_csv(OUT/'EDINET_XBRL_PCT_UNIT_AUDIT_V3.csv',index=False)
    # Only strictly cross-validated percent+unit records enter the PRIMARY file;
    # seven-category unit-only observations are preserved in the recovered sheet.
    strong=full[full.quality.eq('VERIFIED_UNIT_AND_PERCENT_CONSISTENCY')].copy()
    maincsv=IN/'FOREIGN_OWNERSHIP_FROM_EDINET.csv'
    safe_copy_before_overwrite(maincsv)
    strong[basecols].to_csv(maincsv,index=False)
    stats={
        'selected_annual_filings':len(idx),
        'cached_zip_files_available':sum((ZIPCACHE/(r['edinet_doc_id']+'.zip')).exists() for r in idx),
        'strong_percent_and_units_verified':len(strong),
        'seven_category_unit_only_verified_not_in_primary':int(full.quality.eq('VERIFIED_SEVEN_CATEGORY_UNITS_PERCENT_TAGS_MISSING').sum()) if len(full) else 0,
        'all_recovered_any_quality':len(full),'still_flagged':len(flags),
        'scale_counts':full.pct_scale_selected.value_counts().to_dict() if len(full) else {},
        'flag_counts':flags.quality.value_counts().to_dict() if len(flags) else {},
        'observation_counts_by_fiscal_year':strong.fiscal_period_end.astype(str).str[:4].value_counts().sort_index().to_dict() if len(strong) else {},
        'method':'XBRL % facts compared with trading-unit ratios using scale 1 or 100, matched current-year context and optional seven-category unit check',
        'note':'Only verified percent and unit reconciliations enter primary ownership. Missing cannot be treated as zero. No causal effect is estimated.'
    }
    (OUT/'EDINET_OWNERSHIP_RECOVERY_V3_SUMMARY.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
    report=['EDINET OWNERSHIP REPAIR V3 - VALIDATION REPORT','',
        'Selected first annual filings: '+str(len(idx)),
        'ZIPs present in cache: '+str(stats['cached_zip_files_available']),
        'Ownership observations independently reconciled (percent tags AND units): '+str(len(strong)),
        'Unit-only seven-category checks, kept separately: '+str(stats['seven_category_unit_only_verified_not_in_primary']),
        'Unresolved/uncached: '+str(len(flags)),
        'Percent scale chosen: '+repr(stats['scale_counts']),
        'Unresolved reasons: '+repr(stats['flag_counts']),
        'Fiscal-year observations: '+repr(stats['observation_counts_by_fiscal_year']),
        '', 'Raw EDINET CSV ZIP cache unchanged. Market price CSV unchanged.',
        'Unresolved cases are NOT silently accepted. Missing downloads can be retried with the V3 CMD command and EDINET key.',
        'No EDINET key saved.',
    ]
    (OUT/'EDINET_OWNERSHIP_RECOVERY_V3_REPORT.txt').write_text('\n'.join(report)+'\n',encoding='utf-8')
    print('\n'.join(report),flush=True)
    if not opts.skip_build:
        try:
            import build_route2
            z=build_route2.prepare_cohort()
            build_route2.integrate_ownership(z)
            build_route2.integrate_prices(z)
        except Exception as ex:
            print('COVERAGE BUILD FAILED (ownership recovered files remain saved):',type(ex).__name__,str(ex)[:400],flush=True)
    if not opts.skip_package:
        pack=ROOT/'pack_upload.py'
        if pack.exists():
            result=subprocess.run([sys.executable,str(pack)],cwd=str(ROOT))
            print('ZIP package exit code:',result.returncode,flush=True)
        else:print('pack_upload.py not found. Ownership files remain in outputs/',flush=True)
    print('DONE: source EDINET ZIPs and previously downloaded prices were never removed or re-downloaded.',flush=True)

if __name__=='__main__':main()
