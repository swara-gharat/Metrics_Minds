"""Reproduce descriptive statistics from the Main sheet; never modifies input."""
import argparse, pathlib, itertools
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from openpyxl import load_workbook

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('workbook'); p.add_argument('--out',default='results'); args=p.parse_args()
out=pathlib.Path(args.out); out.mkdir(parents=True,exist_ok=True)
w=load_workbook(args.workbook,data_only=True,read_only=True)
rows=iter(w['Main'].values); headers=next(rows); d=pd.DataFrame(rows,columns=headers).dropna(subset=['Run ID']).copy()
assert not d['Run ID'].duplicated().any(), 'Duplicate run IDs'
assert len(d)==75 and d.groupby(['Agent','Task ID']).size().eq(5).all(), 'Expected 75 runs, five per pair'
assert d.groupby(['Agent','Task ID'])['Run #'].apply(lambda x:set(x)==set(range(1,6))).all()
for i,r in d.iterrows():
    n=int(r['Max criteria']); scores=[r[f'Criterion {j:02d}'] for j in range(1,n+1)]
    assert all(x in (0,1) for x in scores),r['Run ID']
    a=sum(scores)/n; s=int(a==1 and r['Outcome']=='Completed' and r['Required outputs']=='Pass')
    assert abs(r['Accuracy']-a)<1e-8 and r['Score']==sum(scores) and r['Success']==s, r['Run ID']
    d.loc[i,'accuracy_pct']=100*a; d.loc[i,'success_pct']=100*s
assert d['Response seconds'].notna().all() and d['Response seconds'].ge(0).all()
d['latency']=d['Response seconds']; d['thinking']=d['Agent thinking seconds']
agents=['ChatGPT','Gemini','Claude']; tasks=sorted(d['Task ID'].unique())
def stats(keys):
    return d.groupby(keys).agg(runs=('Run ID','size'),successful=('Success','sum'),accuracy_mean=('accuracy_pct','mean'),accuracy_sd=('accuracy_pct','std'),success_rate=('success_pct','mean'),latency_mean=('latency','mean'),latency_median=('latency','median'),latency_sd=('latency','std'),thinking_mean=('thinking','mean'),thinking_n=('thinking','count')).reset_index()
overall=stats('Agent'); task=stats(['Agent','Task ID'])
cum=pd.DataFrame([{'Agent':a,'repetitions':k,'success_rate':g[g['Run #']<=k].success_pct.mean(),'accuracy_mean':g[g['Run #']<=k].accuracy_pct.mean(),'total_latency_seconds':g[g['Run #']<=k].latency.sum()} for a,g in d.groupby('Agent') for k in range(1,6)])
# All subsets of k repetitions per task: exact distribution of pooled success over independent subset choices.
subset=[]
for a,g in d.groupby('Agent'):
    for k in range(1,6):
        counts=[[sum(c) for c in itertools.combinations(t.Success.astype(int),k)] for _,t in g.groupby('Task ID')]
        vals=pd.Series([100*sum(c)/(5*k) for c in itertools.product(*counts)])
        subset.append(dict(Agent=a,repetitions=k,mean=vals.mean(),sd=vals.std(ddof=0),minimum=vals.min(),maximum=vals.max()))
subset=pd.DataFrame(subset)
f=d[d['Task ID']=='T05'].copy(); assert f['T05 correct fields'].between(0,305).all(); f['field_accuracy']=100*f['T05 correct fields']/305
fields=f.groupby('Agent').agg(correct_fields=('T05 correct fields','sum'),field_accuracy=('field_accuracy','mean')).reset_index(); fields['expected_fields']=1525
for name,t in [('overall',overall),('taskwise',task),('cumulative',cum),('subset_sensitivity',subset),('invoice_fields',fields)]: t.to_csv(out/(name+'.csv'),index=False,float_format='%.6f')
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
def save(ax,name,ylabel,limit=None):
    ax.set_ylabel(ylabel); ax.set_xlabel(''); ax.grid(axis='y',alpha=.2); ax.set_axisbelow(True)
    if limit: ax.set_ylim(*limit)
    fig=ax.figure; fig.tight_layout(); fig.savefig(out/(name+'.pdf'),bbox_inches='tight'); fig.savefig(out/(name+'.png'),dpi=300,bbox_inches='tight'); plt.close(fig)
for metric,label,lim in [('accuracy_mean','Mean accuracy (%)',(0,105)),('success_rate','Strict success (%)',(0,105)),('latency_mean','Mean total latency (s)',None),('accuracy_sd','Accuracy SD (percentage points)',None),('latency_sd','Latency SD (s)',None)]:
    ax=task.pivot(index='Task ID',columns='Agent',values=metric).reindex(columns=agents).plot.bar(figsize=(7,3.6),rot=0); save(ax,'task_'+metric,label,lim)
ax=overall.set_index('Agent').reindex(agents)[['accuracy_mean','success_rate']].rename(columns={'accuracy_mean':'Mean accuracy','success_rate':'Strict success'}).plot.bar(figsize=(6,3.6),rot=0); save(ax,'overall_accuracy_success','Percentage',(0,105))
ax=overall.set_index('Agent').reindex(agents).latency_mean.plot.bar(yerr=overall.set_index('Agent').reindex(agents).latency_sd,figsize=(6,3.6),rot=0,capsize=4); save(ax,'overall_latency','Total latency (s), mean ± SD')
for metric,label in [('success_rate','Cumulative success (%)'),('accuracy_mean','Cumulative accuracy (%)'),('total_latency_seconds','Cumulative total latency (s)')]:
    ax=cum.pivot(index='repetitions',columns='Agent',values=metric).reindex(columns=agents).plot(marker='o',figsize=(6,3.6)); ax.set_xticks(range(1,6)); save(ax,'cumulative_'+metric,label,(0,105) if metric!='total_latency_seconds' else None)
ax=fields.set_index('Agent').reindex(agents).field_accuracy.plot.bar(figsize=(6,3.6),rot=0); save(ax,'invoice_fields','Field accuracy (%)',(0,105))
fig,ax=plt.subplots(figsize=(6,3.6));
for a in agents:
    t=subset[subset.Agent==a]; x=t.repetitions.to_numpy(); ax.plot(x,t['mean'].to_numpy(),marker='o',label=a); ax.fill_between(x,t.minimum.to_numpy(),t.maximum.to_numpy(),alpha=.12)
ax.legend(); ax.set_xticks(range(1,6)); save(ax,'subset_sensitivity','Success (%) — subset min–max',(0,105))
print(overall.to_string(index=False)); print(cum.to_string(index=False)); print('Saved to',out)
