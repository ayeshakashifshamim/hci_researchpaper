"""Recalculate supplied exports; no observation generation. Run from any directory.
Numeric summaries describe supplied rows, pending reconciliation of provenance.
Dependencies: pandas, numpy, scipy, statsmodels, openpyxl.
"""
from pathlib import Path
import pandas as pd, numpy as np
from scipy.stats import friedmanchisquare,wilcoxon
from statsmodels.stats.multitest import multipletests
import statsmodels.formula.api as smf
import itertools
root=Path(__file__).resolve().parents[1]; d=root/'Data'; o=root/'Analysis'
t=pd.read_csv(d/'Task_Records.csv'); q=pd.read_excel(d/'App_Questionnaire.xlsx'); p=pd.read_csv(d/'Participants - Participants.csv'); s=pd.read_csv(d/'Sahulat_Task_Records.csv'); w=pd.read_excel(d/'Sahulat_Prototype_Dataset.xlsx',sheet_name='Tasks'); f=pd.read_csv(d/'Collected_App_Responses.csv')
apps=['Carrefour','Naheed','pandamart']; assert len(t)==360 and len(q)==72 and len(p)==24 and len(s)==30
assert not t.duplicated(['ID','App','Task']).any() and not q.duplicated(['ID','App']).any() and not s.duplicated(['ID','Task']).any()
assert (t.groupby(['ID','App']).size()==5).all() and (s.groupby('ID').size()==5).all()
assert set(t.ID)==set(p.ID)==set(q.ID)
s2=s.copy(); s2.ID=s2.ID.str.replace(r'^S','',regex=True); pd.testing.assert_frame_equal(s2,w,check_dtype=False)
for prefix in ['NC','PC','CF']:
 cols=[prefix+str(i) for i in range(1,4)]; q[prefix]=q[cols].mean(axis=1).where(q[cols].count(axis=1)>=2)
def save(df,name): df.to_csv(o/(name+'.csv'),index=False);return df
def summarize(x):
 z=x[x.Outcome=='I'].Elapsed_s
 return pd.Series(dict(Attempts=len(x),Independent=(x.Outcome=='I').sum(),Assisted=(x.Outcome=='A').sum(),Unsuccessful=(x.Outcome=='F').sum(),Independent_pct=100*(x.Outcome=='I').mean(),Total_success_pct=100*x.Outcome.isin(['I','A']).mean(),Median_independent_time_s=z.median(),Time_Q1=z.quantile(.25),Time_Q3=z.quantile(.75),Mean_time_all_attempts_s=x.Elapsed_s.mean(),Mean_errors_per_task=x.Errors.mean(),Tasks_with_error_pct=100*(x.Errors>0).mean(),Mean_hints_per_task=x.Hints.mean(),Mean_backtracks=x.Backtracks.mean(),Mental_effort=x.Mental_effort_1_7.mean()))
def by(x,keys): return x.groupby(keys,sort=False).apply(summarize,include_groups=False).reset_index()
a=save(by(t,['App']).merge(q.groupby('App')[['NC','PC','CF','FR1']].mean().reset_index(),on='App'),'Results'); save(by(t,['Group','App']),'Group_Results'); task=save(by(t,['App','Task']),'Task_Results'); save(by(s,['App']),'Sahulat_Results');save(by(s,['Group']),'Sahulat_Group_Results');save(by(s,['Task']),'Sahulat_Task_Results');save(by(t[t.ID.isin(s2.ID)],['App']),'Returning_Users_Commercial_Results')
scores=t.groupby(['ID','Group','App']).agg(Independent=('Outcome',lambda x:(x=='I').sum()),Assisted=('Outcome',lambda x:(x=='A').sum()),Unsuccessful=('Outcome',lambda x:(x=='F').sum()),Mental_effort=('Mental_effort_1_7','mean'),Errors=('Errors','sum'),Hints=('Hints','sum'),Backtracks=('Backtracks','sum')).reset_index().merge(q[['ID','App','NC','PC','CF','FR1']],on=['ID','App'],validate='one_to_one');save(scores,'Participant_App_Scores'); save(q,'App_Questionnaire')
rows=[]; pairs=[]
for measure in ['Independent','Mental_effort']:
 z=scores.pivot(index='ID',columns='App',values=measure)[apps]; r=friedmanchisquare(*(z[a] for a in apps)); rows.append(dict(Metric=measure,Test='Friedman',Chi_square=r.statistic,df=2,p=r.pvalue,Kendall_W=r.statistic/(len(z)*2),n=len(z)))
 pp=[]
 for aa,bb in itertools.combinations(apps,2):
  r=wilcoxon(z[aa],z[bb]);pp.append(dict(Metric=measure,A=aa,B=bb,W=r.statistic,p_raw=r.pvalue))
 for x,adj in zip(pp,multipletests([x['p_raw'] for x in pp],method='holm')[1]): x['p_Holm']=adj
 pairs.extend(pp)
save(pd.DataFrame(rows),'Omnibus_Tests');save(pd.DataFrame(pairs),'Paired_Tests')
reg=[]
for y,x in [('Mental_effort','NC'),('PC','Mental_effort'),('CF','PC'),('Independent','NC')]:
 m=smf.ols(f'{y}~{x}+C(App)+C(Group)',scores).fit(cov_type='cluster',cov_kwds={'groups':scores.ID},use_t=True); ci=m.conf_int().loc[x];reg.append(dict(Outcome=y,Predictor=x,B_unstandardized=m.params[x],Cluster_SE=m.bse[x],p=m.pvalues[x],CI_low=ci.iloc[0],CI_high=ci.iloc[1],Sessions=len(scores),Participants=scores.ID.nunique(),Controls='App, Group'))
reg=pd.DataFrame(reg);reg['p_Holm']=multipletests(reg.p,method='holm')[1];save(reg,'Exploratory_Regression')
nav=pd.read_csv(d/'Navigation_Task_Comparison.csv');nav=nav.drop(columns=['Independent completion (%)','Mean effort (1–7)']).merge(task[['App','Task','Independent_pct','Mental_effort']],left_on=['Application','Task'],right_on=['App','Task']).drop(columns='App');save(nav,'Navigation_Task_Comparison')
# Field records retain their own participant coding and scale; no linkage assumed.
cols=['Too many steps (0–5)','Next-step difficulty (0–5)','Correction difficulty (0–5)']; fr=[]
for app in apps:
 z=f[f.App==app]; rr={'App':app,'Sessions':len(z),'Help_yes':(z['Assistance recorded']=='Yes').sum(),'Help_n':z['Assistance recorded'].isin(['Yes','No']).sum(),'Complete_yes':(z['All tasks completed']=='Yes').sum(),'Complete_n':z['All tasks completed'].isin(['Yes','No']).sum()}
 for col in cols: rr[col+'_mean']=pd.to_numeric(z[col],errors='coerce').mean();rr[col+'_n']=pd.to_numeric(z[col],errors='coerce').count()
 fr.append(rr)
save(pd.DataFrame(fr),'Field_Summary')
z=f.pivot(index='Participant',columns='App',values='Assistance recorded')[apps].dropna(); z=z[z.isin(['Yes','No']).all(axis=1)]; arr=(z=='Yes').astype(int).values
from statsmodels.stats.contingency_tables import cochrans_q
obs=cochrans_q(arr).statistic; possibilities=[list(set(itertools.permutations(row))) for row in arr]; vals=[]
for x in itertools.product(*possibilities): vals.append(cochrans_q(np.array(x)).statistic)
save(pd.DataFrame([dict(n=len(arr),Q=obs,exact_p=np.mean(np.array(vals)>=obs-1e-10),allocations=len(vals))]),'Field_Exact_Test')
print(a.to_string(index=False)); print(reg.to_string(index=False));print(pd.read_csv(o/'Returning_Users_Commercial_Results.csv').to_string(index=False))
