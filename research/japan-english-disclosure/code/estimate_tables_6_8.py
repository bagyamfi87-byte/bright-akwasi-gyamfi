"""Re-estimate Tables 6-8 from a LOCAL Prime issuer-wide CSV.
Prospective manuscript-aligned estimator; not verified against absent EDINET panel.
Run: python code/estimate_tables_6_8.py --input LOCAL.csv --draws 5000
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm

def ols(x,y,w=None,robust=False):
    if w is None: w=np.ones(len(y))
    a=x*np.sqrt(w)[:,None];b=y*np.sqrt(w)
    beta=np.linalg.lstsq(a,b,rcond=None)[0]
    if not robust: return beta,np.nan
    bread=np.linalg.pinv(a.T@a)
    h=np.einsum("ij,jk,ik->i",a,bread,a)
    e=(b-a@beta)/np.maximum(1-h,1e-8)
    v=bread@((a*e[:,None]).T@(a*e[:,None]))@bread
    return beta,np.sqrt(np.clip(np.diag(v),0,None))

def clean(path):
    d=pd.read_csv(path,dtype={"code":str})
    names=["code","sector","fo_2023_pp","mcap_2023_jpy_mn","mat_2023","mat_2024","mat_2025","earn_2024","earn_2025"]
    missing=set(names)-set(d.columns)
    if missing:raise ValueError(f"Missing input columns {sorted(missing)}")
    if d.code.isna().any() or d.code.duplicated().any():raise ValueError("IDs must be unique")
    for col in ["mat_2023","mat_2024","mat_2025","earn_2024","earn_2025"]:
        if (~d[col].isin(["U","P","A"])&d[col].notna()).any():raise ValueError(f"Bad status: {col}")
    for col in ["fo_2023_pp","mcap_2023_jpy_mn"]:
        d[col]=pd.to_numeric(d[col],errors="coerce")
    if ((d.fo_2023_pp<0)|(d.fo_2023_pp>100)|(d.mcap_2023_jpy_mn<0)).any():raise ValueError("Bad units")
    d["logcap"]=np.log1p(d.mcap_2023_jpy_mn)
    d["baseline"]=np.where(d.mat_2023.isna(),np.nan,(d.mat_2023!="U").astype(float))
    d["early"]=np.where((d.mat_2023=="U")&d.mat_2024.notna(),(d.mat_2024!="U").astype(float),np.nan)
    d["scope"]=np.where((d.mat_2024=="U")&d.mat_2025.isin(["P","A"]),(d.mat_2025=="A").astype(float),np.nan)
    d["upgrade"]=np.where((d.mat_2024=="P")&d.mat_2025.notna(),(d.mat_2025=="A").astype(float),np.nan)
    return d

def regression_frames(d):
    frames={}
    for k in ["baseline","early","scope","upgrade"]:
        sub=d.dropna(subset=[k,"fo_2023_pp","logcap","sector"]).copy().reset_index(drop=True)
        if len(sub)<10:raise ValueError("Too few observations for "+k)
        count=sub.sector.value_counts()
        sector=sub.sector.where(sub.sector.map(count)>=10,"Other")
        dum=pd.get_dummies(sector,dtype=float,drop_first=True)
        X=np.column_stack([np.ones(len(sub)),sub.fo_2023_pp,sub.logcap,dum.values])
        frames[k]=(sub,X,sub[k].to_numpy(float))
    return frames

def pooled(frames):
    # Common ownership coefficient; distinct intercept, cap and sector coefficients by flow.
    flows=["early","scope","upgrade"]
    widths=[frames[k][1].shape[1]-1 for k in flows]
    cols=1+sum(widths)
    xx=[];yy=[];ids=[];types=[]
    off=1
    for k,width in zip(flows,widths):
        sub,x,y=frames[k];block=np.zeros((len(y),cols))
        block[:,0]=x[:,1]
        block[:,off:off+width]=np.column_stack([x[:,0],x[:,2:]])
        off+=width
        xx.append(block); yy.append(y);ids.extend(sub.code);types.extend([k]*len(y))
    return np.vstack(xx),np.concatenate(yy),np.array(ids),np.array(types)

def holm(p):
    p=np.asarray(p);order=np.argsort(p);ret=np.empty(len(p));last=0
    for rank,i in enumerate(order):
        last=max(last,(len(p)-rank)*p[i]);ret[i]=min(1,last)
    return ret

def romano_wolf(obs,boot):
    se=boot.std(axis=0,ddof=1)
    if np.any(se<=0):raise ValueError("Zero bootstrap standard deviation")
    test=np.abs(obs/se);null=np.abs((boot-obs)/se)
    rank=np.argsort(-test);adj=np.zeros(len(obs));last=0
    for j,i in enumerate(rank):
        p=(1+np.sum(null[:,rank[j:]].max(axis=1)>=test[i]))/(len(boot)+1)
        last=max(last,p);adj[i]=last
    return adj

def document_table(d):
    p=d.dropna(subset=["mat_2024","mat_2025","earn_2024","earn_2025"]).copy()
    for col in ["mat_2024","mat_2025","earn_2024","earn_2025"]:
        p[col]=(p[col]=="A").astype(float)
    p["gap_2025"]=p.mat_2025-p.earn_2025
    p["gap_change"]=p.gap_2025-(p.mat_2024-p.earn_2024)
    rows=[]
    for k in ["gap_2025","gap_change"]:
        a=p[k].to_numpy(float);se=a.std(ddof=1)/np.sqrt(len(a));est=a.mean()
        rows.append([k+"_within_firm",len(a),100*est,100*se,100*(est-1.96*se),100*(est+1.96*se)])
        z=p.dropna(subset=["logcap","sector"]).copy()
        levels=pd.get_dummies(z.sector.where(z.sector.map(z.sector.value_counts())>=10,"Other"),drop_first=True,dtype=float)
        x=np.column_stack([np.ones(len(z)),z.logcap,levels.values])
        b,ss=ols(x,z[k].to_numpy(float),robust=True)
        rows.append([k+"_logcap_sector",len(z),100*b[1],100*ss[1],100*(b[1]-1.96*ss[1]),100*(b[1]+1.96*ss[1])])
    return pd.DataFrame(rows,columns=["model","n","estimate_pp","se_pp","ci_low_pp","ci_high_pp"])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True)
    ap.add_argument("--out",default="output/estimation")
    ap.add_argument("--draws",type=int,default=5000)
    ap.add_argument("--seed",type=int,default=20261203)
    args=ap.parse_args()
    if args.draws<99:raise ValueError("At least 99 draws required")
    out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    d=clean(args.input);frames=regression_frames(d)
    rows=[];slopes=[]
    for k,(sub,x,y) in frames.items():
        b,se=ols(x,y,robust=True);slopes.append(b[1])
        rows.append([k,len(sub),int(y.sum()),b[1],se[1],2*norm.sf(abs(b[1]/se[1]))])
    pd.DataFrame(rows,columns=["model","n","positive","fo_slope","HC3_se","p"]).to_csv(out/"table6_models.csv",index=False)
    xp,yp,ip,flow=pooled(frames)
    eq=np.array([1/np.sum(flow==k) for k in flow])
    eq*=len(eq)/3
    point=np.asarray(slopes)
    pb=ols(xp,yp)[0][0];pe=ols(xp,yp,eq)[0][0]
    target=np.r_[point[0]-point[1:],point[0]-pb,point[0]-pe]
    rng=np.random.default_rng(args.seed);all_ids=d.code.to_numpy()
    draws=[]
    for _ in range(args.draws):
        counts=pd.Series(rng.choice(all_ids,len(all_ids),replace=True)).value_counts()
        b=[]
        for k,(sub,x,y) in frames.items():
            weight=sub.code.map(counts).fillna(0).to_numpy(float)
            b.append(ols(x,y,weight)[0][1])
        weight=pd.Series(ip).map(counts).fillna(0).to_numpy(float)
        pp=ols(xp,yp,weight)[0][0]
        ep=ols(xp,yp,weight*eq)[0][0]
        draws.append(np.r_[b[0]-np.array(b[1:]),b[0]-pp,b[0]-ep])
    draws=np.asarray(draws);se=draws.std(axis=0,ddof=1)
    pvals=2*norm.sf(abs(target/se))
    adjusted=holm(pvals[:3]);rw=romano_wolf(target[:3],draws[:,:3])
    names=["baseline_minus_early","baseline_minus_scope","baseline_minus_upgrade","baseline_minus_pooled","baseline_minus_equal_flow_pooled"]
    result=pd.DataFrame({"contrast":names,"estimate":target,"se_boot":se,"CI025":np.quantile(draws,.025,axis=0),"CI975":np.quantile(draws,.975,axis=0),"p_boot_normal":pvals,"holm_3":[*adjusted,np.nan,np.nan],"romano_wolf_3":[*rw,np.nan,np.nan]})
    result.to_csv(out/"table7_bootstrap.csv",index=False)
    document_table(d).to_csv(out/"table8_document_FE.csv",index=False)
    print("Computed 6-8 model families using",len(d),"input issuer rows, seed",args.seed,"and",args.draws,"bootstrap draws.")
    print("WARNING: Outputs not validated against unavailable original EDINET-linked analysis panel.")

if __name__=="__main__":main()
