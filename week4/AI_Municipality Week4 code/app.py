"""Week 3 local-only text classification prototype. Run: python app.py."""
import csv, json, html
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
ROOT=Path(__file__).parent
CITIES=['Gostivar','Tetovo','Centar','Ohrid','Kumanovo']
LEVELS=['Information','Form','Online','Unknown']

def rows(name):
    with (ROOT/name).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))

def train(name):
    data=rows(name)
    model=make_pipeline(TfidfVectorizer(ngram_range=(1,2)),MultinomialNB(alpha=0.3))
    model.fit([r['text'] for r in data],[r['label'] for r in data]); return model
TOPIC=train('topic_training.csv'); LEVEL=train('level_training.csv')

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
    return {'municipality':city,'service_name':name,'topic':predict(TOPIC,description),'level':predict(LEVEL,description),'verification_status':'synthetic_unverified'}

def batch():
    counts={c:{l:0 for l in LEVELS} for c in CITIES}
    for r in rows('evaluation.csv'):
        p=classify(r['municipality'],r['service_name'],r['description']); counts[p['municipality']][p['level']]+=1
    return counts

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=='/':
            body=(ROOT/'index.html').read_text(encoding='utf-8').encode(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(body)
        elif self.path=='/api/batch': self.reply(200,batch())
        elif self.path=='/api/report':
            from report import report
            self.reply(200,report(rows('evaluation.csv')))
        else: self.reply(404,{'error':'Not found'})
    def reply(self,status,data):
        body=json.dumps(data).encode(); self.send_response(status); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        if self.path!='/api/classify': return self.reply(404,{'error':'Not found'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=8192: raise ValueError('Invalid request size.')
            data=json.loads(self.rfile.read(n))
            if not isinstance(data,dict): raise ValueError('Expected an object.')
            self.reply(200,classify(data.get('municipality'),data.get('service_name'),data.get('description')))
        except (ValueError,TypeError,UnicodeError) as exc: self.reply(400,{'error':str(exc)})
if __name__=='__main__':
    print('Open http://127.0.0.1:8000 in your browser. Press Ctrl+C to stop.',flush=True)
    HTTPServer(('127.0.0.1',8000),Handler).serve_forever()
