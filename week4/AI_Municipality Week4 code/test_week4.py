import json,csv
from app import rows,ROOT,classify
from report import report
from sklearn.metrics import accuracy_score,f1_score
base=rows('evaluation.csv'); result=report(base)
metrics={}
for label in ('topic','level'):
    y=[r[label+'_ref'] for r in base]; p=[r[label] for r in result['details']]
    metrics[label]={'accuracy':accuracy_score(y,p),'macro_f1':f1_score(y,p,average='macro')}
checks=[]
def check(name,expected,actual): checks.append(dict(case=name,expected=expected,actual=actual,passed=expected==actual))
check('Normal count',15,sum(x['total'] for x in result['summary']))
check('Expected online totals',[1,2,1,2,1],[x['Online'] for x in result['summary']])
check('Duplicate excluded',1,report(base+[base[0]])['duplicates'])
check('Duplicate does not change totals',result['summary'],report(base+[base[0]])['summary'])
check('Empty batch share',None,report([])['summary'][0]['online_share'])
check('Blank description rejected',1,len(report([dict(base[0],description=' ')])['rejected']))
check('Unknown vocabulary review','Unknown label: review',report([dict(base[0],description='xyzzy qqqqq')])['details'][0]['alert'])
check('All synthetic flagged',15,sum(x['review_required'] for x in result['details']))
check('Max 500 characters accepted',1,len(report([dict(base[0],description='a'*500)])['details']))
check('501 characters rejected',1,len(report([dict(base[0],description='a'*501)])['rejected']))
probe=[]
for r in rows('language_probe.csv'):
    p=classify(r['municipality'],r['service_name'],r['description']); probe.append(dict(language=r['language'],description=r['description'],expected=r['topic_ref']+'/'+r['level_ref'],actual=p['topic']+'/'+p['level'],passed=(p['topic'],p['level'])==(r['topic_ref'],r['level_ref'])))
output={'metrics':metrics,'report':result,'checks':checks,'language_probe':probe}
(ROOT/'week4_results.json').write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding='utf-8')
for name,data in [('week4_summary.csv',result['summary']),('week4_tests.csv',checks),('week4_language_results.csv',probe)]:
    with (ROOT/name).open('w',newline='',encoding='utf-8') as f: w=csv.DictWriter(f,fieldnames=data[0].keys());w.writeheader();w.writerows(data)
print(json.dumps({'metrics':metrics,'passed':sum(x['passed'] for x in checks),'total':len(checks),'probe':probe,'summary':result['summary']},indent=2,ensure_ascii=False))
