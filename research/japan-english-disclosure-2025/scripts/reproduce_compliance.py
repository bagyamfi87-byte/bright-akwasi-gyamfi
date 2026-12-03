"""Rebuild descriptive transitions, category contrasts, and within-issuer scope results.

The publicly shared panel is researcher-derived from TSE/JPX issuer responses.
Results describe survey reporting; they are not causal mandate estimates.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reproduced_outputs'
OUT.mkdir(exist_ok=True)
p = pd.read_csv(ROOT / 'data' / 'paired_2024_2025.csv', dtype={'code': str})
f = pd.read_csv(ROOT / 'data' / 'prime_ownership_1476.csv', dtype={'code': str})
assert len(p) == 2786 and p.code.nunique() == 2786
assert p.market.value_counts().to_dict() == {'Prime': 1476, 'Standard': 1310}
assert len(f) == 1476 and f.code.nunique() == 1476

# Rates for the identical 2024-2025 issuer sample, by source outcome.
rates = []
for category in ['mat', 'earn', 'agmn', 'cg', 'ir']:
    for metric in ['any', 'reported_full', 'simul_joint']:
        c0, c1 = f'{category}_{metric}_2024', f'{category}_{metric}_2025'
        for market in ['Prime', 'Standard']:
            x = p[p.market.eq(market)].dropna(subset=[c0, c1])
            rates.append({'category': category, 'outcome': metric, 'market': market,
                          'n': len(x), 'pct_2024': 100*x[c0].mean(),
                          'pct_2025': 100*x[c1].mean(),
                          'change_pp': 100*(x[c1]-x[c0]).mean()})
            
rates = pd.DataFrame(rates)
rates.to_csv(OUT / 'matched_status_rates.csv', index=False)

# Descriptive within-firm Prime - Standard contrasts; HC3 is not causal inference.
comparisons = []
for category in ['mat', 'earn', 'agmn', 'cg', 'ir']:
    for metric in ['any', 'reported_full', 'simul_joint']:
        a, b = f'{category}_{metric}_2024', f'{category}_{metric}_2025'
        x = p.dropna(subset=[a, b]).copy()
        delta = (x[b]-x[a]).astype(float).to_numpy()
        design = np.column_stack([np.ones(len(x)), (x.market=='Prime').astype(float)])
        fit = sm.OLS(delta, design).fit(cov_type='HC3')
        ci = fit.conf_int()[1]
        comparisons.append({'category': category, 'metric': metric,
                            'n': len(x), 'prime_minus_standard_pp': 100*fit.params[1],
                            'HC3_se_pp': 100*fit.bse[1], 'ci_lower_pp':100*ci[0],
                            'ci_upper_pp':100*ci[1], 'p_uncorrected':fit.pvalues[1]})
comparisons = pd.DataFrame(comparisons)
comparisons.to_csv(OUT/'prime_standard_descriptive_contrasts.csv', index=False)

# Material-fact transitions, origin-conditioned by sector of the market.
transitions = []
for market in ['Prime', 'Standard']:
    x = p[p.market.eq(market)]
    for original in ['Unavailable', 'Partially available', 'Available']:
        origins = x[x.mat_status_2024.eq(original)]
        for destination in ['Unavailable', 'Partially available', 'Available']:
            transitions.append({'market':market, 'origin_2024':original,
                                'destination_2025':destination,
                                'n_transition':int(origins.mat_status_2025.eq(destination).sum()),
                                'n_original':len(origins)})
pd.DataFrame(transitions).to_csv(OUT/'material_fact_transition_matrix.csv',index=False)

# Same-issuer material-fact versus earnings differences, source-defined Available.
paired = f.dropna(subset=['mat_full_2025','earn_full_2025','mat_full_2024','earn_full_2024']).copy()
assert len(paired)==1476
paired['gap_2025'] = paired.mat_full_2025 - paired.earn_full_2025
paired['change_gap'] = paired['gap_2025']-(paired.mat_full_2024-paired.earn_full_2024)
scopes = []
for target in ['gap_2025','change_gap']:
    y = paired[target].to_numpy(dtype=float)
    fit = sm.OLS(y, np.ones((len(y),1))).fit(cov_type='HC3')
    ci = fit.conf_int()[0]
    scopes.append({'outcome':target,'n':len(y),'coefficient_pp':100*fit.params[0],
                   'HC3_se_pp':100*fit.bse[0],'ci_low_pp':100*ci[0],
                   'ci_high_pp':100*ci[1], 'p':fit.pvalues[0]})
    xx=pd.get_dummies(paired[['log_cap','sector']],columns=['sector'],drop_first=True,dtype=float)
    z=sm.add_constant(xx)
    fit2=sm.OLS(y,z).fit(cov_type='HC3')
    ci2=fit2.conf_int().loc['log_cap']
    scopes.append({'outcome':target+'_vs_log_cap','n':len(y),
                   'coefficient_pp':100*fit2.params['log_cap'],
                   'HC3_se_pp':100*fit2.bse['log_cap'],
                   'ci_low_pp':100*ci2.iloc[0], 'ci_high_pp':100*ci2.iloc[1],
                   'p':fit2.pvalues['log_cap']})
pd.DataFrame(scopes).to_csv(OUT/'within_firm_scope_and_size.csv',index=False)

# Clear headline checks against numbers rounded in the manuscript.
get = lambda name: comparisons[(comparisons.category=='mat') & (comparisons.metric==name)].iloc[0]
assert abs(get('any').prime_minus_standard_pp-38.54)<0.03
assert abs(get('reported_full').prime_minus_standard_pp-46.82)<0.03
assert abs(get('simul_joint').prime_minus_standard_pp-58.67)<0.03
assert sum((p.market.eq('Prime'))&(p.mat_status_2024.eq('Unavailable'))&(p.mat_status_2025.eq('Available')))==481
assert sum((p.market.eq('Prime'))&(p.mat_status_2024.eq('Partially available'))&(p.mat_status_2025.eq('Available')))==228
assert abs(paired.gap_2025.mean()*100-26.02)<0.02
print('PASS: 2,786 matched issuer contrasts; Prime transitions; 1,476 paired document tests.')
print('Prime-Standard any English difference:',round(get('any').prime_minus_standard_pp,4),'pp')
print('2025 material-fact - earnings Available gap:',round(paired.gap_2025.mean()*100,4),'pp')
print('Outputs:',OUT)
