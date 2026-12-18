"""Regenerate tables and figures from recorded paired predictions; no API calls."""
import json,sys,math
from pathlib import Path
import pandas as pd
from scipy.stats import binomtest
import matplotlib.pyplot as plt

def analyze(out):
    records=[json.loads(l) for l in (out/'predictions.jsonl').read_text().splitlines()]; n=len(records)
    if not n: raise ValueError('No completed pairs')
    rows=[]
    for arm in ['baseline','execution','checks','random']:
        k=sum(r[arm]['correct'] for r in records); p=k/n; z=1.959964; d=1+z*z/n; center=(p+z*z/(2*n))/d; half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
        gains=sum(not r['baseline']['correct'] and r[arm]['correct'] for r in records); losses=sum(r['baseline']['correct'] and not r[arm]['correct'] for r in records)
        invalid=[r for r in records if not r['baseline']['valid']]
        rows.append(dict(arm=arm,n=n,accuracy=p,ci_low=center-half,ci_high=center+half,validity=sum(r[arm]['valid'] for r in records)/n,gains=gains,losses=losses,mcnemar_p=binomtest(gains,gains+losses,.5).pvalue if gains+losses else 1.,calls=sum(r[arm]['calls'] for r in records),mean_extra_latency=sum(r[arm]['extra_latency'] for r in records)/n,initial_invalid=len(invalid),repaired_valid=sum(r[arm]['valid'] for r in invalid)))
    df=pd.DataFrame(rows); df.to_csv(out/'summary.csv',index=False)
    pd.json_normalize(records).to_csv(out/'predictions.csv',index=False)
    ax=df.plot.bar(x='arm',y='accuracy',legend=False,ylim=(0,1.1),rot=0,yerr=[df.accuracy-df.ci_low,df.ci_high-df.accuracy]); ax.set_ylabel('Local execution-result accuracy'); ax.figure.tight_layout(); ax.figure.savefig(out/'accuracy.png',dpi=200); plt.close(ax.figure)
    print(df.to_string(index=False)); print('Completed pairs:',n,'of',len(json.loads((out/'config.json').read_text())['indices']))
if __name__=='__main__': analyze(Path(sys.argv[1]))
