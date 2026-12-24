"""Compare key replicated numbers with the values reported in the manuscript.

Run after replicate_buyback_floodplain.py:   python check_results.py
"""
import os, pickle, math
import pandas as pd
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'output'))
ld = lambda f: pickle.load(open(f, 'rb'))
rows = []
def chk(label, got, paper, tol):
    rows.append((label, got, paper, 'OK' if abs(got - paper) <= tol else 'CHECK'))

Y = ld('rev47/data/yellow_part1.pkl')
pooled = float(Y['REC'].iloc[4, 1]) if Y['REC'].shape[1] > 1 else float('nan')
chk('Pooled buyback-era turnover coefficient (Table 2)', pooled, 0.976, 0.0015)
chk('Implied turnover increase, % (Table 2)', 100 * (math.exp(pooled) - 1), 165.3, 0.15)
chk('All-sales DiD, sales per 1,000 parcels per quarter (Table 4)', Y['th0'], 11.70, 0.01)
chk('Break-even purchases at G_C = 18 (Table 4)', Y['BN']['A1']['frontier']['min']['GT'], 433.06, 0.05)
chk('Largest break-even, set A0 (Table 4)', Y['BN']['A0']['frontier']['max']['GT'], 469.29, 0.05)
chk('Set E lower bound (Table 4)', Y['BN']['E']['min']['theta'], -3.41, 0.005)
FB = ld('rev47/data/final_bounds.pkl')
U = FB['RES'][('M3. 96 locality-validated matches', 'U')]
chk('Set U upper bound (Table 4)', U['hi'], 18.56, 0.005)
chk('Bootstrap s.e. of all-sales DiD (Appendix C)', FB['BOOT']['se'], 1.36, 0.01)
BK = pd.read_csv('rev47/data/honestdid_RM_breakdown.csv')
b = lambda n, t: float(BK[(BK.nm == n) & (BK.tg == t)].brk_lo.iloc[0])
chk('HonestDiD breakdown, average effect (Figure 4)', b('full', 'avg'), 0.12, 0.005)
chk('HonestDiD breakdown, 2023H2 peak (Figure 4)', b('full', 'peak'), 0.37, 0.005)
ES = pd.read_csv('rev41/data/event_study_turnover_price.csv')
chk('Event-study 2023H2 turnover coefficient (Figure 3)', float(ES.loc[ES.hb == 3, 'turn_b'].iloc[0]), 1.401, 0.0015)
SM = ld('rev47/data/ppml_sim.pkl')
chk('PPML simulation pseudo-R2 (Table 4 note)', SM['pr2'], 0.039, 0.0006)
R = ld('rev47/data/yellow_resale.pkl')
chk('Resale DiD at 24 months, pp (Table S10)', float(R['CC'][24]['b'][2]), -16.43, 0.01)
SP = ld('rev47/data/spillover.pkl')
chk('Spillover: near-band price effect, buyback era (Table S11)', float(SP['base']['P']['b'][2]), -0.129, 0.0015)
chk('Spillover: near-band turnover effect, buyback era (Table S11)', float(SP['base']['T']['b'][2]), 0.158, 0.0015)
G = ld('rev47/data/appG.pkl')['out']
chk('Appendix G: turnover, parcels within 40 m dropped (Table G2)', float(G['Drop parcels within 40 m of opposite status']['T']['b'][2]), 1.028, 0.0015)
chk('Appendix G: turnover, parcels within 80 m dropped (Table G2)', float(G['Drop parcels within 80 m of opposite status']['T']['b'][2]), 1.084, 0.0015)
w = max(len(r[0]) for r in rows)
print(f"{'Quantity':<{w}}  {'Replicated':>11}  {'Paper':>8}  Status")
for lab, got, pap, s in rows:
    print(f'{lab:<{w}}  {got:>11.3f}  {pap:>8.3f}  {s}')
print('\nAll checks passed.' if all(r[3] == 'OK' for r in rows) else '\nSome values differ: see CHECK rows.')
