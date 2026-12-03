import csv, re
from pathlib import Path
from collections import Counter
BASE=Path(__file__).parent
CITIES=['Gostivar','Tetovo','Centar','Ohrid','Kumanovo']
TOPICS={'Tax':['tax','payment','fee'],'Reporting':['report','complaint'],'Planning':['gis','map','urban','permit'],'Administration':['form','certificate','document'],'Participation':['forum','volunteer','consultation']}
LEVELS={'Online':['pay online','submit online','register online','post online'],'Form':['download','pdf'],'Information':['guidance','view','read','instructions']}
def norm(s): return ' '.join(s.strip().lower().split())
def predict(text,rules):
    text=norm(text)
    for label,words in rules.items():
        if any(re.search(r'\b'+re.escape(w)+r'\b',text) for w in words): return label
    return 'Unknown'
def clean(rows):
    accepted=[]; rejected=[]; seen=set()
    for row in rows:
        r={k:v.strip() for k,v in row.items()}
        key=(norm(r['municipality']),norm(r['service_name']))
        if not all(r[k] for k in ['service_id','municipality','service_name','description','source_url']): rejected.append((r['service_id'],'missing field')); continue
        if key in seen: rejected.append((r['service_id'],'duplicate')); continue
        seen.add(key); accepted.append(r)
    return accepted,rejected
def read(name):
    with open(BASE/name,encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
def write(name,rows):
    with open(BASE/name,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def main():
    raw=read('raw_services.csv'); rows,rejected=clean(raw); write('services_clean.csv',rows)
    preds=[dict(r,predicted_topic=predict(r['description'],TOPICS),predicted_level=predict(r['description'],LEVELS)) for r in rows]; write('predictions.csv',preds)
    summary=[]
    for city in CITIES:
        subset=[r for r in preds if r['municipality']==city]; c=Counter(r['predicted_level'] for r in subset)
        summary.append(dict(municipality=city,records=len(subset),information=c['Information'],form=c['Form'],online=c['Online'],unknown=c['Unknown']))
    write('comparison.csv',summary)
    topic=sum(r['topic_ref']==r['predicted_topic'] for r in preds); level=sum(r['level_ref']==r['predicted_level'] for r in preds)
    tests=[]
    def check(case,expected,actual): tests.append(dict(case=case,expected=str(expected),actual=str(actual),status='PASS' if expected==actual else 'FAIL'))
    check('Duplicate excluded',1,sum(reason=='duplicate' for _,reason in rejected)); check('Incomplete row excluded',1,sum(reason=='missing field' for _,reason in rejected)); check('Unique valid rows',15,len(rows)); check('Tax guidance level','Information',predict('Read tax payment guidance',LEVELS)); check('Downloadable form level','Form',predict('Download a PDF application',LEVELS)); check('Online transaction level','Online',predict('Pay online',LEVELS)); check('Unclear wording flagged','Unknown',predict('Access the portal',LEVELS)); check('Tetovo predicted online count',2,next(r['online'] for r in summary if r['municipality']=='Tetovo')); check('Count reconciliation',len(rows),sum(r['information']+r['form']+r['online']+r['unknown'] for r in summary)); check('Paraphrased tax topic','Tax',predict('Settle property levy electronically',TOPICS)); check('Paraphrased transaction level','Online',predict('Settle property levy electronically',LEVELS)); write('test_results.csv',tests)
    output=[f'Raw rows: {len(raw)} | Clean rows: {len(rows)} | Excluded: {len(rejected)}',f'Topic accuracy: {topic}/{len(rows)} ({topic/len(rows):.1%})',f'Level accuracy: {level}/{len(rows)} ({level/len(rows):.1%})',f'Tests: {sum(t["status"]=="PASS" for t in tests)}/{len(tests)} passed','', 'Synthetic comparison (not live municipal rankings):']
    output += [f"{r['municipality']}: information={r['information']}, form={r['form']}, online={r['online']}, unknown={r['unknown']}" for r in summary]
    output += ['', 'Test details:']+[f"{t['status']} | {t['case']} | expected={t['expected']} | actual={t['actual']}" for t in tests]
    (BASE/'run_output.txt').write_text('\n'.join(output)+'\n',encoding='utf-8'); print('\n'.join(output))
if __name__=='__main__': main()
