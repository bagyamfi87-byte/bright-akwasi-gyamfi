"""Run from the extracted folder with python run_all.py"""
from pathlib import Path
import csv,hashlib,html,importlib.util,json,os,shutil,subprocess,sys,tempfile
R=Path(__file__).resolve().parent
os.chdir(R)
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',MPLBACKEND='Agg',PYTHONDONTWRITEBYTECODE='1')
if any(importlib.util.find_spec(x) is None for x in ['numpy','pandas','scipy','statsmodels','matplotlib']):
    if sys.prefix==str(R/'.env'):raise SystemExit('Install requirements.txt inside .env')
    import venv
    print('Installing missing packages in local virtual environment from PyPI',flush=True)
    venv.create('.env',with_pip=True)
    py=R/'.env'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    subprocess.check_call([py,'-m','pip','install','-r','requirements.txt'])
    raise SystemExit(subprocess.call([py,'run_all.py']))
import pandas as pd, numpy as np
import matplotlib.pyplot as plt
for line in Path('SHA256SUMS').read_text().splitlines():
    digest,file=line.split('  ',1)
    if hashlib.sha256(Path(file).read_bytes()).hexdigest()!=digest:raise ValueError('Input changed: '+file)
O=R/'output';F=O/'figures';T=O/'tables';C=O/'estimates'
for folder in [F,T,C]:folder.mkdir(parents=True,exist_ok=True)
print('Estimating the German panel, stress returns, power and quantiles. See output/model.log.',flush=True)
with tempfile.TemporaryDirectory(dir=O) as temp:
    w=Path(temp)/'twins';shutil.copytree('twins',w)
    with open(O/'model.log','w') as log:
        for args in [['run.py'],['leave_one_out.py','Greenium_Twin_Bonds_Replication']]:
            subprocess.run([sys.executable,*args],cwd=w,stdout=log,stderr=subprocess.STDOUT,check=True)
    for f in w.glob('*.csv'):
        if not (R/'twins'/f.name).exists():shutil.copy2(f,C)
    shutil.copyfile(w/'Figure1.png',F/'Figure_1.png')
    shutil.copyfile(w/'tail.log',O/'quantiles.log')
    g=pd.read_pickle(w/'g')
    monthly=g.groupby(['month','pair']).greenium.mean().unstack()
    monthly.to_csv(C/'monthly_greenium.csv')
    if g.shape[0]!=7650 or monthly.shape!=(64,9):raise ValueError('Sample size changed')
def load(n):return pd.read_csv(C/(n+'.csv'))
fits=load('fits').set_index('name')
maps={'4':['Monthly','Omit 25','Concern','Funding','Combined','Combined trends','Combined year','D1'],
'A2':['Daily','Monthly','Omit 25','Floor 1','Floor 2','Floor 3','Duration','Price','Floor 2 combined','Duration combined','Price combined'],
'A3':['Monthly','Concern','Funding','Supply','Combined','Daily combined','Combined ex 25','MCCC slope','MCCC combined','US combined','SDFR','SOIS'],
'A4':['common','pair','year','D1','D3','D6','US D1','Combined trends','Combined year','Combined D1','Combined D3','Combined D6','All D6 B6','Ex 25 D6 B6','All D6 B12','Ex 25 D6 B12','All level B6','All level B12'],
'A8':['xmat','xsh','Ex 25 xmat']}
for k,names in maps.items():fits.loc[names].to_csv(C/('fit_'+k+'.csv'))
sources={'1':'reconciliation','2':'pairs','3':'qt power stress test_results','4':'pricing fit_4 wild_checks test_results','A1':'prec','A2':'fit_A2','A3':'fit_A3','A4':'fit_A4','A5':'qt solver_audit','A6':'stress','A7':'event','A8':'fit_A8','A9':'leave_one_out :9B','A10':'reconciliation','A11':'test_results tail_results decile','A12':'loss_benchmark','A13':'power','A14':'benchmark','B1':':1_desc','B2':':2B :3B_boot','B3':':3C_tail :3D','B4':':7_model :7B','B5':':5C','B6':':10_twin','B7':':9_green','B8':':7_model','B9':':7_rob','B10':':3C_tail','B11':':3B_boot','B12':'','B13':':4C :4D','B14':':7_model :5E :5F'}
def legacy(k):
    f=list(Path('portfolio/tables').glob('Table'+k+'*.csv'))
    if len(f)!=1:raise ValueError(k)
    return f[0]
ref=json.loads(Path('exhibits/reference_tables.json').read_text(encoding='utf8'))
if ref.keys()!=sources.keys():raise ValueError('Missing exhibit')
checks=[]
for k,labels in maps.items():
    for label,row in zip(labels,ref[k][-1][1:],strict=True):
        for j,col in enumerate(['n','m','b','se','p','wild','r2'],1):
            checks.append([k,label,col,fits.loc[label,col],row[j]])
for j,row in load('power').iterrows():
    for col,ix in [('mean',2),('p',4),('Holm',5),('MDE',6),('MDE6',7),('simultaneous_upper',8)]:
        checks.append(['A13',row.test,col,row[col],ref['A13'][0][j+1][ix]])
for i,row in load('pairs').iterrows():
    checks.append(['2',row.pair,'N',row.N,ref['2'][0][i+1][5]])
for j,(_,r) in enumerate(load('qt').query("model=='Base' and type=='Iter'").iterrows(),1):
    checks.append(['3',r.tau,'increment',r.increment,ref['3'][0][j][3]])
for j,v in enumerate(pd.read_csv(legacy('5F')).query("Model=='GM-RV-CREDIT-CPU' and Benchmark=='GM-RV-CREDIT'")['DM t'].iloc[:3]):
    checks.append(['B14','Archived','DM',v,ref['B14'][1][-1][j+1]])
for x in checks:
    z=x[-1].replace('−','-').replace(',','').strip('*')
    x.append(x[-2]<float(z[1:]) if z.startswith('<') else abs(x[-2]-float(z))<(.0051 if x[0]=='B14' else .00051))
pd.DataFrame(checks,columns=['table','row','field','estimate','reported','match']).to_csv(O/'checks.csv',index=False)
print('Checks passed:',sum(bool(x[-1]) for x in checks),'of',len(checks))
def specification_plot(F):
    import matplotlib.pyplot as plt
    keys=['Monthly','Concern','Supply','Funding','Combined','Combined trends','Combined year','Combined ex 25','Floor 2 combined','Combined D1','Combined D3','Combined D6']
    fig,ax=plt.subplots(figsize=(7.2,5.3),layout='constrained')
    for j,k in enumerate(keys):
     r=F.loc[k];ax.errorbar(r.b,11-j,xerr=r.se*1.96,fmt='o',color='#ba145d',capsize=3)
    ax.set_yticks(range(12),['Six-month changes','Three-month changes','Monthly changes','Two-year floor','Exclude 2025','Year effects','Pair trends','Expanded model','Funding only added','Supply only added','Concern only added','Baseline'])
    ax.axvline(0,color='gray',ls='--');ax.set_xlabel('German CPU coefficient (yield basis points)');ax.spines[['top','right']].set_visible(False);fig.savefig(O/'figures'/'Figure_A1.png',dpi=200)
specification_plot(fits)
for i in range(1,6):shutil.copy2(f'exhibits/Figure_B{i}.png',F)
page=['<meta charset="utf-8"><title>German twin bonds</title><style>body{font:15px system-ui;margin:4%;color:#163143}td{padding:5px;border-bottom:1px solid #ccd}tr:first-child{background:#edf3f4}img{max-width:95%;max-height:800px}section{overflow:auto}h2{margin-top:3em}</style>','<h1>Does the Greenium Buy Downside Protection?</h1><p>Reference panels preserve the original rounding and stars. CSV links below lead to estimates. Part B uses archived results. See README and checks.csv.</p>']
for k,panels in ref.items():
    page.append(f'<h2>Table {k}</h2>')
    for code in sources[k].split():
        file=legacy(code[1:]) if code.startswith(':') else C/(code+'.csv')
        fn='Table_'+k+'_'+file.name
        shutil.copy2(file,T/fn)
        page.append(f'<a href="tables/{fn}">{fn}</a> · ')
    for i,panel in enumerate(panels):
        fn=f'Table_{k}_panel_{chr(65+i)}.csv'
        with open(T/fn,'w',encoding='utf-8-sig',newline='') as h:csv.writer(h).writerows(panel)
        page.append('<section><table>'+''.join('<tr>'+''.join('<td>'+html.escape(v).replace(chr(10),'<br>')+'</td>' for v in row)+'</tr>' for row in panel)+'</table></section>')
for name in ['1','A1','B1','B2','B3','B4','B5']:
    f=F/f'Figure_{name}.png'
    if f.stat().st_size<5000:raise ValueError(name)
    page.append(f'<h2>Figure {name}</h2><img src="figures/{f.name}">')
(O/'index.html').write_text('\n'.join(page),encoding='utf-8')
print('32 tables and 7 figures. Open',O/'index.html')
if not all(x[-1] for x in checks):raise SystemExit('Review mismatches in output/checks.csv')
