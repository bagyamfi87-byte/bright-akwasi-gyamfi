"""EDINET jpcrp_cor shareholder-category parser, V3 (auditable repair).

The EDINET CSV/XBRL percentItemType is commonly stored as a fraction: a
value of 0.25 represents 25 percent. Earlier Route 2 code incorrectly compared
0.25 against the 25.0 percent calculated from shareholder trading units.
This parser chooses the percentage scale ONLY when it reconciles with the
same filing's unit counts, and explicitly rejects unresolved ambiguities.
"""
from __future__ import annotations
import csv, io, math, re, zipfile
from collections import defaultdict

FACT_NAMES = {
    'foreign_nonindividual_pct': 'PercentageOfShareholdingsForeignersOtherThanIndividuals',
    'foreign_individual_pct': 'PercentageOfShareholdingsForeignIndividuals',
    'foreign_nonindividual_units': 'NumberOfSharesHeldNumberOfUnitsForeignInvestorsOtherThanIndividuals',
    'foreign_individual_units': 'NumberOfSharesHeldNumberOfUnitsForeignIndividualInvestors',
    'total_units': 'NumberOfSharesHeldNumberOfUnitsTotal',
    'government_units': 'NumberOfSharesHeldNumberOfUnitsNationalAndLocalGovernments',
    'financial_units': 'NumberOfSharesHeldNumberOfUnitsFinancialInstitutions',
    'brokers_units': 'NumberOfSharesHeldNumberOfUnitsFinancialServiceProviders',
    'other_corporate_units': 'NumberOfSharesHeldNumberOfUnitsOtherCorporations',
    'domestic_individual_units': 'NumberOfSharesHeldNumberOfUnitsIndividualsAndOthers',
}
REVERSE={v:k for k,v in FACT_NAMES.items()}
SEVEN=['government_units','financial_units','brokers_units','other_corporate_units',
       'foreign_nonindividual_units','foreign_individual_units','domestic_individual_units']


def numeric(s):
    s=str(s if s is not None else '').strip()
    if s in ('','-','\u2014','\uff0d','nan','None'):return None
    s=s.replace(',','').replace('\uff05','').replace('%','').replace(' ','').replace('\u2212','-')
    try:
        v=float(s)
        return v if math.isfinite(v) else None
    except (TypeError,ValueError):return None


def context_score(s):
    if s=='CurrentYearInstant':return 1000
    if not s.startswith('CurrentYearInstant'):return 0
    lower=s.lower()
    if 'nonconsolidated' in lower:return 400
    if 'consolidated' in lower:return 200
    return 10


def read_facts(raw):
    z=zipfile.ZipFile(io.BytesIO(raw))
    by_key=defaultdict(list)
    nfiles=0
    for fname in z.namelist():
        if not fname.lower().endswith('.csv') or 'xbrl_to_csv' not in fname.lower() or 'jpcrp' not in fname.lower():continue
        nfiles+=1
        content=z.read(fname)
        decoded=None
        for encoding in ('utf-16','utf-16le','utf-8-sig'):
            try:
                decoded=content.decode(encoding)
                break
            except UnicodeDecodeError:pass
        if decoded is None:continue
        rows=csv.DictReader(io.StringIO(decoded),delimiter='\t')
        for row in rows:
            tag=(row.get('\u8981\u7d20ID') or row.get('element_id') or '').strip()
            if not tag.startswith('jpcrp_cor:'):continue
            k=REVERSE.get(tag.rsplit(':',1)[-1])
            if not k:continue
            context=(row.get('\u30b3\u30f3\u30c6\u30ad\u30b9\u30c8ID') or row.get('context_id') or '').strip()
            priority=context_score(context)
            if priority<1:continue
            v=numeric(row.get('\u5024') if '\u5024' in row else row.get('value'))
            if v is None:continue
            by_key[k].append((priority,context,v,fname))
    facts={}; chosen_contexts={}; conflicts=[]
    for k,entries in by_key.items():
        ranked=max(e[0] for e in entries)
        best=[e for e in entries if e[0]==ranked]
        distinct={round(e[2],12) for e in best}
        if len(distinct)>1:
            conflicts.append({'tag':k,'context_examples':sorted({e[1] for e in best})[:3]})
        else:
            facts[k]=best[0][2]
            chosen_contexts[k]=best[0][1]
    return facts,chosen_contexts,conflicts,nfiles


def extract_ownership_from_csv_zip(raw):
    """Return (verified record or None, audit dict). Zero guessed values."""
    try:
        facts,contexts,conflicts,nfiles=read_facts(raw)
    except (ValueError,zipfile.BadZipFile,UnicodeError,KeyError) as exc:
        return None,{'quality':'ZIP_OR_CSV_UNREADABLE','error':type(exc).__name__}
    audit={'quality':'UNKNOWN','csv_files_read':nfiles,'fact_count':len(facts)}
    if conflicts:
        audit.update(quality='CONFLICTING_CURRENT_YEAR_FACTS',conflicts=conflicts)
        return None,audit
    u1=facts.get('foreign_nonindividual_units')
    u2=facts.get('foreign_individual_units')
    total=facts.get('total_units')
    if u1 is None or u2 is None or total is None or total<=0:
        audit.update(quality='MISSING_FOREIGN_UNIT_OR_TOTAL_TAG',missing=[k for k in ('foreign_nonindividual_units','foreign_individual_units','total_units') if k not in facts])
        return None,audit
    if min(u1,u2)<0 or (u1+u2)>total*(1+1e-8):
        audit.update(quality='INVALID_FOREIGN_UNIT_ARITHMETIC',u1=u1,u2=u2,total=total)
        return None,audit
    for x in (u1,u2,total):
        if abs(round(x)-x)>1e-5:
            audit.update(quality='NONINTEGER_UNIT_COUNTS',values=[u1,u2,total]);return None,audit
    calc=100*(u1+u2)/total
    audit['computed_units_percent']=round(calc,9)
    audit['foreign_nonindividual_units']=int(u1)
    audit['foreign_individual_units']=int(u2)
    audit['total_units']=int(total)
    # If all seven independently reported unit categories exist, check entire table.
    gap=None
    if all(k in facts for k in SEVEN):
        seven_sum=sum(facts[k] for k in SEVEN)
        gap=round(seven_sum-total,7)
        audit['seven_unit_total_gap']=gap
        if abs(gap)>max(1,0.0001*total):
            audit.update(quality='SEVEN_CATEGORY_TOTAL_MISMATCH')
            return None,audit
    p1=facts.get('foreign_nonindividual_pct')
    p2=facts.get('foreign_individual_pct')
    if p1 is None or p2 is None:
        # Unit-derived values can be valid data; require all seven categories and
        # explicitly label them as not corroborated by percentage tags.
        if gap is None:
            audit.update(quality='MISSING_PERCENT_TAGS_AND_INCOMPLETE_UNIT_TABLE')
            return None,audit
        quality='VERIFIED_SEVEN_CATEGORY_UNITS_PERCENT_TAGS_MISSING'
        v=calc;raw_reported=None;scale=None;diff=None
    else:
        raw_reported=p1+p2
        audit['raw_pct_tag_sum']=round(raw_reported,10)
        if p1<0 or p2<0:
            audit.update(quality='NEGATIVE_PERCENT_TAGS');return None,audit
        # Percent facts can be XBRL fractions (0.25) or display percentages
        # (25.0). Compare both alternatives against the independent unit ratio.
        # A 0.3pp tolerance allows legitimate reported rounding.
        options=[('fraction_x100',raw_reported*100),('already_percent',raw_reported)]
        feasible=[(abs(v-calc),label,v) for label,v in options if 0<=v<=100.00001]
        feasible.sort(key=lambda x:x[0])
        if not feasible:
            audit.update(quality='PERCENT_TAG_OUT_OF_RANGE');return None,audit
        diff,scale,v=feasible[0]
        audit['pct_scale_selected']=scale
        audit['scaled_pct_tag_sum']=round(v,9)
        audit['percent_vs_units_difference_pp']=round(diff,9)
        if diff>0.3:
            audit.update(quality='PCT_UNIT_RECONCILIATION_FAILED_AFTER_SCALE_CHECK');return None,audit
        # For small shares where both alternatives are within 0.3pp, prefer
        # the one with the SMALLER absolute error; flag near-ties rather than
        # guessing the percentage representation.
        if len(feasible)>1 and feasible[1][0]<=0.3 and abs(feasible[0][0]-feasible[1][0])<0.000001 and feasible[0][2]!=feasible[1][2]:
            audit.update(quality='AMBIGUOUS_PERCENT_SCALING');return None,audit
        quality='VERIFIED_UNIT_AND_PERCENT_CONSISTENCY'
    result={
        'foreign_ownership_pct':round(calc,8),
        'quality':quality,
        'foreign_nonindividual_units':int(u1),
        'foreign_individual_units':int(u2),
        'total_units':int(total),
        'reported_percent_sum':round(v,8) if raw_reported is not None else None,
        'computed_units_percent':round(calc,8),
    }
    audit['quality']=quality
    return result,audit


def synthetic_zip(p1,p2,nonind=162,individual=13,total=1000,other=825,
                  second_pct=None,include_seven=True):
    """For testing only: synthetic values never saved to any empirical input."""
    header='\t'.join(['\u8981\u7d20ID','\u9805\u76ee\u540d','\u30b3\u30f3\u30c6\u30ad\u30b9\u30c8ID','\u76f8\u5bfe\u5e74\u5ea6','\u9023\u7d50\u30fb\u500b\u5225','\u671f\u9593\u30fb\u6642\u70b9','\u30e6\u30cb\u30c3\u30c8ID','\u5358\u4f4d','\u5024'])
    values={'foreign_nonindividual_pct':p1,'foreign_individual_pct':p2,
            'foreign_nonindividual_units':nonind,'foreign_individual_units':individual,'total_units':total}
    if include_seven:
        values.update({'government_units':0,'financial_units':0,'brokers_units':0,'other_corporate_units':0,'domestic_individual_units':other})
    lines=[header]
    for k,v in values.items():
        if v is None:continue
        lines.append('\t'.join(['jpcrp_cor:'+FACT_NAMES[k],'','CurrentYearInstant','','','','','',''+str(v)]))
        if k=='foreign_nonindividual_pct' and second_pct is not None:
            lines.append('\t'.join(['jpcrp_cor:'+FACT_NAMES[k],'','CurrentYearInstant','','','','','',''+str(second_pct)]))
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z:
        z.writestr('XBRL_TO_CSV/jpcrp030000-asr.csv','\n'.join(lines).encode('utf-16'))
    return b.getvalue()


def selftest():
    for d,expsc,expquality in [
        (synthetic_zip(.162,.013),'fraction_x100','VERIFIED_UNIT_AND_PERCENT_CONSISTENCY'),
        (synthetic_zip(16.2,1.3),'already_percent','VERIFIED_UNIT_AND_PERCENT_CONSISTENCY'),
        (synthetic_zip(.006,.001,nonind=6,individual=1,other=993),'fraction_x100','VERIFIED_UNIT_AND_PERCENT_CONSISTENCY'),
        (synthetic_zip(None,None),None,'VERIFIED_SEVEN_CATEGORY_UNITS_PERCENT_TAGS_MISSING')
    ]:
        r,a=extract_ownership_from_csv_zip(d)
        assert r and a['quality']==expquality,(r,a)
        assert abs(r['computed_units_percent']-(0.7 if expsc=='fraction_x100' and r['foreign_nonindividual_units']==6 else 17.5))<1e-8,(r,a)
        if expsc:assert a['pct_scale_selected']==expsc,(r,a)
    d=synthetic_zip(.30,.01)
    r,a=extract_ownership_from_csv_zip(d)
    assert r is None and a['quality']=='PCT_UNIT_RECONCILIATION_FAILED_AFTER_SCALE_CHECK',(r,a)
    d=synthetic_zip(.162,.013,second_pct=.99)
    r,a=extract_ownership_from_csv_zip(d)
    assert r is None and a['quality']=='CONFLICTING_CURRENT_YEAR_FACTS',(r,a)
    d=synthetic_zip(.162,.013,other=800)
    r,a=extract_ownership_from_csv_zip(d)
    assert r is None and a['quality']=='SEVEN_CATEGORY_TOTAL_MISMATCH',(r,a)
    print('PASS: 7 synthetic parser tests; no synthetic data included in research outputs.')


if __name__=='__main__':selftest()
