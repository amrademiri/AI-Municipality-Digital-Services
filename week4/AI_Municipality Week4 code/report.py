"""Week 4 reporting: predicted sample counts, confidence and review flags."""
from app import CITIES, LEVELS, rows, classify, TOPIC, LEVEL

def key(r):
    return tuple(' '.join(r[k].split()).casefold() for k in ('municipality','service_name','description'))

def report(records):
    counts={c:{l:0 for l in LEVELS} for c in CITIES}; seen=set(); rejected=[]; duplicates=0; details=[]
    for r in records:
        try:
            p=classify(r['municipality'],r['service_name'],r['description']); k=key(r)
        except (ValueError,KeyError,TypeError) as e:
            rejected.append(str(e)); continue
        if k in seen: duplicates+=1; continue
        seen.add(k); counts[p['municipality']][p['level']]+=1
        scores=[float(m.predict_proba([r['description']]).max()) for m in (TOPIC,LEVEL)]
        p['confidence']=round(min(scores),3) if 'Unknown' not in (p['topic'],p['level']) else 0
        p['review_required']=True # synthetic records never verify real availability
        p['alert']='Unknown label: review' if 'Unknown' in (p['topic'],p['level']) else ('Low model confidence: review' if p['confidence']<0.60 else 'Verify against official source')
        details.append(p)
    summary=[]
    for city,c in counts.items():
        total=sum(c.values()); summary.append({'municipality':city,**c,'total':total,'online_share':round(100*c['Online']/total,1) if total else None})
    return {'summary':summary,'duplicates':duplicates,'rejected':rejected,'details':details,'scope':'Synthetic sample only; not a municipal ranking.'}
