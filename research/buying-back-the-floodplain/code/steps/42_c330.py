E=S[era&(S.high==1)]
print(E.cd.isna().sum(), E.cd.min(), E.cd.max()); print(E.contract_date.head(3).tolist(), E.settlement_date.head(3).tolist())
print((E.cd<pd.Timestamp('2023-02-16')).sum(), E.later.sum(), (~E.pricerange).sum(), (~E.nonstrata).sum())
print(E.strata_lot.value_counts(dropna=False).head())