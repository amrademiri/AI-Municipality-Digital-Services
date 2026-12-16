"""Week 6 local-only text classification prototype. Run: python app.py."""
import csv, json, sys
from urllib.parse import urlsplit
from http.server import ThreadingHTTPServer
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
ROOT=Path(__file__).resolve().parent
if __name__ == '__main__': sys.modules['app'] = sys.modules[__name__]
CITIES=['Gostivar','Tetovo','Centar','Ohrid','Kumanovo']
LEVELS=['Information','Form','Online','Unknown']

def rows(name):
    with (ROOT/name).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))

def train(name):
    data=rows(name)
    model=make_pipeline(TfidfVectorizer(ngram_range=(1,2)),MultinomialNB(alpha=0.3))
    model.fit([r['text'] for r in data],[r['label'] for r in data]); return model
def expanded(name, field):
    original=rows(name); extra=rows('multilingual_training.csv')
    model=make_pipeline(TfidfVectorizer(ngram_range=(1,2)),MultinomialNB(alpha=0.3))
    model.fit([r['text'] for r in original+extra], [r['label'] for r in original]+[r[field] for r in extra])
    return model
TOPIC=expanded('topic_training.csv','topic'); LEVEL=expanded('level_training.csv','level')

def predict(model,text):
    if model[0].transform([text]).nnz==0: return 'Unknown'
    return str(model.predict([text])[0])

def classify(city,name,description):
    if not all(isinstance(x,str) for x in (city,name,description)): raise ValueError('Input must be text.')
    city,name,description=[x.strip() for x in (city,name,description)]
    if city not in CITIES: raise ValueError('Select one of the five municipalities.')
    if not name or not description: raise ValueError('Service name and description are required.')
    if len(name)>120 or len(description)>500: raise ValueError('Name max 120; description max 500 characters.')
    if not any(c.isalpha() for c in description): raise ValueError('Description must contain letters.')
    topic,level=predict(TOPIC,description),predict(LEVEL,description)
    score=0 if 'Unknown' in (topic,level) else round(min(float(m.predict_proba([description]).max()) for m in (TOPIC,LEVEL)),3)
    return {'municipality':city,'service_name':name,'topic':topic,'level':level,'verification_status':'synthetic_unverified','confidence':score,'review_required':True,'alert':'Unknown label: review' if 'Unknown' in (topic,level) else ('Low model confidence: review' if score<0.60 else 'Verify against official source')}

def batch():
    counts={c:{l:0 for l in LEVELS} for c in CITIES}
    for r in rows('Week5_Test_Dataset.csv'):
        p=classify(r['municipality'],r['service_name'],r['description']); counts[p['municipality']][p['level']]+=1
    return counts

def catalog():
    result=[]
    for r in rows('public_service_catalog.csv'):
        pred=classify(r['municipality'],r['service_name'],r['description'])
        result.append({**r,'predicted_topic':pred['topic'],'predicted_level':pred['level'],'review_required':True})
    return result

class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup(); self.connection.settimeout(10)

    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/':
            body=(ROOT/'index.html').read_text(encoding='utf-8').encode(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(body)
        elif path=='/api/batch': self.reply(200,batch())
        elif path=='/api/kpis':
            try: self.reply(200,json.loads((ROOT/'Week6_KPIs.json').read_text(encoding='utf-8')))
            except (OSError,ValueError): self.reply(503,{'error':'KPI results unavailable. Run python3 test_final.py.'})
        elif path=='/api/catalog': self.reply(200,catalog())
        elif path=='/api/report':
            from report import report
            self.reply(200,report(rows('Week5_Test_Dataset.csv')))
        else: self.reply(404,{'error':'Not found'})
    def reply(self,status,data):
        body=json.dumps(data).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        if urlsplit(self.path).path!='/api/classify': return self.reply(404,{'error':'Not found'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=8192: raise ValueError('Invalid request size.')
            if self.headers.get_content_type() != 'application/json': raise ValueError('Use application/json.')
            body=self.rfile.read(n)
            if len(body)!=n: raise ValueError('Incomplete request body.')
            data=json.loads(body)
            if not isinstance(data,dict): raise ValueError('Expected an object.')
            self.reply(200,classify(data.get('municipality'),data.get('service_name'),data.get('description')))
        except (ValueError,TypeError,UnicodeError,TimeoutError) as exc: self.reply(400,{'error':str(exc)})
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8000); args=parser.parse_args()
    print(f'Open http://127.0.0.1:{args.port} in your browser. Press Ctrl+C to stop.',flush=True)
    try:
        with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server: server.serve_forever()
    except KeyboardInterrupt: print('Server stopped.')
    except OSError as exc: raise SystemExit(f'Cannot start server: {exc}. Try --port 8001.')
