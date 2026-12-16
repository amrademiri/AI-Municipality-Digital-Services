"""Week 5: fixed, paired classification experiment. Run python3 experiment.py."""
import csv, json, hashlib, platform
from pathlib import Path
import sklearn
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import baseline, app
ROOT=Path(__file__).resolve().parent
METHODS=['keyword_baseline','original_ai','multilingual_ai']
TOPICS=list(baseline.TOPICS)+['Unknown']; LEVELS=app.LEVELS

def write(name,rows):
    with (ROOT/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def expanded(name,field):
    original=app.rows(name); extra=app.rows('multilingual_training.csv')
    model=make_pipeline(TfidfVectorizer(ngram_range=(1,2)),MultinomialNB(alpha=0.3))
    model.fit([r['text'] for r in original+extra],[r['label'] for r in original]+[r[field] for r in extra]);return model

def main():
    cases=app.rows('Week5_Test_Dataset.csv')
    training=app.rows('topic_training.csv')+app.rows('level_training.csv')+app.rows('multilingual_training.csv')
    norm=lambda s:' '.join(s.casefold().split())
    assert len({norm(r['description']) for r in cases})==len(cases)
    assert not ({norm(r['text']) for r in training}&{norm(r['description']) for r in cases}), 'Exact train/test overlap'
    mt=expanded('topic_training.csv','topic'); ml=expanded('level_training.csv','level')
    raw=[]
    for r in cases:
        d=r['description']; original=app.classify(r['municipality'],r['service_name'],d)
        outputs=[(baseline.predict(d,baseline.TOPICS),baseline.predict(d,baseline.LEVELS)),(original['topic'],original['level']),(app.predict(mt,d),app.predict(ml,d))]
        for method,(t,l) in zip(METHODS,outputs):
            raw.append(dict(**r,method=method,predicted_topic=t,predicted_level=l,topic_correct=int(t==r['topic_ref']),level_correct=int(l==r['level_ref']),joint_correct=int(t==r['topic_ref'] and l==r['level_ref'])))
    summaries=[]
    for scope in ['All','English','Albanian','Macedonian']:
        for method in METHODS:
            rs=[r for r in raw if r['method']==method and (scope=='All' or r['language']==scope)]
            n=len(rs); ta=sum(r['topic_correct'] for r in rs); la=sum(r['level_correct'] for r in rs); ja=sum(r['joint_correct'] for r in rs)
            summaries.append(dict(scope=scope,method=method,n=n,topic_correct=ta,level_correct=la,joint_correct=ja,topic_accuracy=round(ta/n,6),level_accuracy=round(la/n,6),joint_accuracy=round(ja/n,6),topic_macro_f1=round(f1_score([r['topic_ref'] for r in rs],[r['predicted_topic'] for r in rs],labels=TOPICS,average='macro',zero_division=0),6),level_macro_f1=round(f1_score([r['level_ref'] for r in rs],[r['predicted_level'] for r in rs],labels=LEVELS,average='macro',zero_division=0),6)))
    write('Week5_Raw_Results.csv',raw);write('Week5_Comparison.csv',summaries);write('Week5_Error_Cases.csv',[r for r in raw if not r['joint_correct']])
    files=['baseline.py','app.py','experiment.py','topic_training.csv','level_training.csv','multilingual_training.csv','Week5_Test_Dataset.csv']
    log=dict(python=platform.python_version(),scikit_learn=sklearn.__version__,test_cases=len(cases),exact_training_test_overlap=0,methods=METHODS,configuration={'vectorizer':mt[0].get_params(),'classifier':mt[1].get_params(),'unknown_rule':'zero vocabulary matches -> Unknown','original_training_topic':25,'original_training_level':18,'extra_training_per_model':30,'generative_prompt':None},sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in files},summary=summaries)
    (ROOT/'Week5_Model_Log.json').write_text(json.dumps(log,indent=2,ensure_ascii=False,default=str),encoding='utf-8')
    lines=['Week 5: paired synthetic experiment',f'{len(cases)} distinct test cases; {len(raw)} predictions; exact train/test overlap: 0','Scope | Method | Topic | Level | Both']
    for r in summaries: lines.append(f"{r['scope']} | {r['method']} | {r['topic_correct']}/{r['n']} | {r['level_correct']}/{r['n']} | {r['joint_correct']}/{r['n']}")
    (ROOT/'Week5_Run_Output.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8');print('\n'.join(lines))
if __name__=='__main__':main()
