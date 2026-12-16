import csv, json
from app import classify,rows,batch,ROOT
out=[]
for r in rows('evaluation.csv'):
    p=classify(r['municipality'],r['service_name'],r['description'])
    out.append({'case':r['service_name'],'municipality':r['municipality'],'input':r['description'],'expected_topic':r['topic_ref'],'actual_topic':p['topic'],'expected_level':r['level_ref'],'actual_level':p['level'],'pass':p['topic']==r['topic_ref'] and p['level']==r['level_ref']})
checks=[]
for name,args,expected in [('Unsupported municipality',('Bitola','Test','pay online'),'Select one'),('Missing description',('Gostivar','Test','  '),'required'),('Missing name',('Gostivar','','pay online'),'required'),('Numeric text',('Tetovo','Test','12345'),'letters'),('Overlong description',('Ohrid','Test','a'*501),'max 500'),('Non-text input',('Centar','Test',123),'must be text')]:
    try: classify(*args); actual='Accepted unexpectedly'
    except ValueError as e: actual=str(e)
    checks.append({'case':name,'expected':expected,'actual':actual,'pass':expected in actual})
p=classify('Kumanovo','Unexpected text','xyzzy qqqqq');checks.append({'case':'Unseen vocabulary','expected':'Unknown / Unknown','actual':p['topic']+' / '+p['level'],'pass':p['topic']==p['level']=='Unknown'})
summary={'topic_correct':sum(x['expected_topic']==x['actual_topic'] for x in out),'level_correct':sum(x['expected_level']==x['actual_level'] for x in out),'joint_correct':sum(x['pass'] for x in out),'valid_total':len(out),'validation_pass':sum(x['pass'] for x in checks),'validation_total':len(checks),'comparison':batch(),'valid_cases':out,'validation_cases':checks}
(ROOT/'test_results.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
for file,data in [('classification_results.csv',out),('validation_results.csv',checks)]:
    with (ROOT/file).open('w',newline='',encoding='utf-8') as f: w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
print(json.dumps(summary,indent=2))
