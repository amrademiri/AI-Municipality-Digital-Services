"""Week 6: frozen models, regression and fresh synthetic checks, HTTP workflow."""
import csv,json,threading,urllib.request,urllib.error,platform,hashlib
from pathlib import Path
from http.server import HTTPServer
from sklearn.metrics import f1_score
import sklearn,app,legacy_app,baseline
from report import report
ROOT=Path(__file__).parent
checks=[]; raw=[]; metrics=[]; defects=[]
def write(name,rows):
    with (ROOT/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def check(name,expected,actual):
    checks.append(dict(test=name,expected=str(expected),actual=str(actual),status='PASS' if expected==actual else 'FAIL'))
def evaluate():
    train=app.rows('topic_training.csv')+app.rows('level_training.csv')+app.rows('multilingual_training.csv')
    norm=lambda s:' '.join(s.casefold().split())
    old=app.rows('Week5_Test_Dataset.csv'); new=app.rows('Week6_New_Test_Dataset.csv')
    check('No exact training/test overlap',0,len({norm(r['text']) for r in train}&{norm(r['description']) for r in old+new}))
    check('No exact regression/new overlap',0,len({norm(r['description']) for r in old}&{norm(r['description']) for r in new}))
    check('Distinct new cases',len(new),len({norm(r['description']) for r in new}))
    for label,cases in [('Week 5 regression',old),('Week 6 new',new)]:
        for method in ['keyword_baseline','original_ai','final_ai']:
            rr=[]
            for r in cases:
                if method=='keyword_baseline': t,l=baseline.predict(r['description'],baseline.TOPICS),baseline.predict(r['description'],baseline.LEVELS)
                else:
                    p=(app if method=='final_ai' else legacy_app).classify(r['municipality'],r['service_name'],r['description']);t,l=p['topic'],p['level']
                rr.append(dict(dataset=label,**r,method=method,predicted_topic=t,predicted_level=l,topic_correct=int(t==r['topic_ref']),level_correct=int(l==r['level_ref']),joint_correct=int(t==r['topic_ref'] and l==r['level_ref'])))
            raw.extend(rr);n=len(rr);metrics.append(dict(dataset=label,method=method,n=n,topic_correct=sum(r['topic_correct'] for r in rr),level_correct=sum(r['level_correct'] for r in rr),joint_correct=sum(r['joint_correct'] for r in rr),topic_macro_f1=round(f1_score([r['topic_ref'] for r in rr],[r['predicted_topic'] for r in rr],labels=list(baseline.TOPICS)+['Unknown'],average='macro',zero_division=0),4),level_macro_f1=round(f1_score([r['level_ref'] for r in rr],[r['predicted_level'] for r in rr],labels=app.LEVELS,average='macro',zero_division=0),4)))
    write('Week6_Raw_Predictions.csv',raw);write('Week6_Comparison.csv',metrics);write('Week6_Failure_Cases.csv',[r for r in raw if r['method']=='final_ai' and not r['joint_correct']]);
    (ROOT/'Week6_KPIs.json').write_text(json.dumps({'metrics':metrics,'synthetic_only':True,'python':platform.python_version(),'sklearn':sklearn.__version__},indent=2))
    for r in old:
        if r['language']=='English':continue
        before=legacy_app.classify(r['municipality'],r['service_name'],r['description']);after=app.classify(r['municipality'],r['service_name'],r['description']); expected=(r['topic_ref'],r['level_ref']);b=(before['topic'],before['level']);a=(after['topic'],after['level'])
        if b!=expected: defects.append(dict(case_id=r['case_id'],language=r['language'],expected='/'.join(expected),before='/'.join(b),after='/'.join(a),retest='PASS' if a==expected else 'FAIL',correction='Integrate Week 5 multilingual training in live app'))
    write('Week6_Defect_Retest.csv',defects)
def http_checks():
    server=HTTPServer(('127.0.0.1',0),app.Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start();base='http://127.0.0.1:'+str(server.server_port)
    def req(path,data=None,raw=None,content_type="application/json"):
        body=raw if raw is not None else (json.dumps(data).encode() if data is not None else None)
        try:
            with urllib.request.urlopen(urllib.request.Request(base+path,data=body,headers={'Content-Type':content_type}),timeout=5) as r: return r.status,r.read()
        except urllib.error.HTTPError as e:return e.code,e.read()
    try:
        status,body=req('/');check('Browser HTML served',True,status==200 and b'Final evaluation' in body)
        for r in app.rows('Week6_New_Test_Dataset.csv'):
            d={k:r[k] for k in ('municipality','service_name','description')};st,b=req('/api/classify',d);p=json.loads(b);direct=app.classify(**{'city':d['municipality'],'name':d['service_name'],'description':d['description']});check('HTTP/direct parity '+r['case_id'],True,st==200 and p==direct)
        valid={'municipality':'Gostivar','service_name':'Tax','description':'Pay municipal property tax online using a debit card'}
        st,b=req('/api/classify',valid);check('Valid HTTP classification',200,st);p=json.loads(b);check('Review flag',True,p['review_required']);check('Unverified status','synthetic_unverified',p['verification_status'])
        for name,changes in [('Blank description',{'description':''}),('Blank name',{'service_name':''}),('Unknown municipality',{'municipality':'Other'}),('Numeric only',{'description':'123'}),('Overlength',{'description':'a'*501}),('Non-text',{'description':5})]:check(name,400,req('/api/classify',{**valid,**changes})[0])
        check('Malformed JSON',400,req('/api/classify',raw=b'{bad')[0]);check('Oversized body',400,req('/api/classify',raw=b'x'*8193)[0]);check('Unknown route',404,req('/wrong')[0]);
        st,b=req('/api/batch');counts=json.loads(b);check('Batch total',36,sum(sum(x.values()) for x in counts.values()));st,b=req('/api/report');rep=json.loads(b);check('Report total',36,sum(x['total'] for x in rep['summary']));check('All rows flagged for review',36,sum(x['review_required'] for x in rep['details']));check('Batch/report counts equal',True,all(counts[x['municipality']]=={k:x[k] for k in app.LEVELS} for x in rep['summary']));check('KPI endpoint',200,req('/api/kpis')[0]);
        demo=app.rows('Week5_Test_Dataset.csv');check('Duplicate excluded',1,report(demo+[demo[0]])['duplicates']);check('Empty share N/A',True,all(s['online_share'] is None for s in report([])['summary']));check('Invalid record rejected',1,len(report([{}])['rejected']));check('Unknown words flagged','Unknown',app.classify('Gostivar','Test','quasar nebula xylophone')['topic']);
        # Final review additions: negative HTTP checks and public catalogue evidence.
        st,b=req('/api/catalog'); cat=json.loads(b)
        check('Catalogue HTTP status',200,st);check('Catalogue record count',10,len(cat));check('Catalogue covers five cities',set(app.CITIES),{r['municipality'] for r in cat});check('Catalogue transaction status not tested',True,all(r['transaction_status']=='not_tested' for r in cat));check('Catalogue source links HTTPS',True,all(r['source_url'].startswith('https://') for r in cat));check('Catalogue review flag',True,all(r['review_required'] for r in cat));check('Catalogue separate from demo',36,sum(x['total'] for x in rep['summary']));check('Query string route',200,req('/api/catalog?view=public')[0]);check('Wrong content type',400,req('/api/classify',valid,content_type='text/plain')[0]);check('JSON array rejected',400,req('/api/classify',[])[0]);check('JSON null rejected',400,req('/api/classify',raw=b'null')[0]);check('Wrong POST route',404,req('/api/report',valid)[0]);check('Non-record rejected',1,len(report([None])['rejected']));check('Normalized duplicate excluded',1,report([demo[0],{**demo[0],'service_name':'  '+demo[0]['service_name'].upper()+'  '}])['duplicates']);
        kpi=ROOT/'Week6_KPIs.json'; saved=kpi.read_bytes()
        try:
            kpi.unlink();check('Missing KPI graceful response',503,req('/api/kpis')[0]);kpi.write_text('{invalid');check('Malformed KPI graceful response',503,req('/api/kpis')[0]);
        finally: kpi.write_bytes(saved)
        check('Restored KPI endpoint',200,req('/api/kpis')[0]);check('Exact name limit accepted',200,req('/api/classify',{**valid,'service_name':'x'*120})[0]);check('Name over limit rejected',400,req('/api/classify',{**valid,'service_name':'x'*121})[0]);
        (ROOT/'Public_Catalogue_Output.json').write_text(json.dumps(cat,indent=2,ensure_ascii=False),encoding='utf-8')
        (ROOT/'Week6_HTTP_Evidence.json').write_text(json.dumps({'valid_response':p,'report':rep,'batch':counts},indent=2,ensure_ascii=False),encoding='utf-8')
    finally: server.shutdown();server.server_close();thread.join()
if __name__=='__main__':
    evaluate();http_checks();write('Week6_Final_Test_Log.csv',checks)
    lines=[f"Functional checks: {sum(c['status']=='PASS' for c in checks)}/{len(checks)} passed",f"Prior multilingual defects corrected: {sum(d['retest']=='PASS' for d in defects)}/{len(defects)}",*[' | '.join(map(str,[m['dataset'],m['method'],m['n'],m['topic_correct'],m['level_correct'],m['joint_correct']])) for m in metrics]]
    (ROOT/'Week6_Run_Output.txt').write_text('\n'.join(lines)+'\n');print('\n'.join(lines));assert all(c['status']=='PASS' for c in checks)
