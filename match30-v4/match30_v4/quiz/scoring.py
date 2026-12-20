"""しごと日和 v4。回答の順番と値から追加質問を再現する。"""
import csv
import math
from pathlib import Path
from .. import engine as e

GAPS=(10,8.5,7,5.5,4)
MAX_EXTRA=5
LEVELS=['全くあてはまらない','あまりあてはまらない','どちらともいえない','ややあてはまる','とてもあてはまる']

def read(name):
    with Path(__file__).with_name(name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

questions=read('questions.csv')
basic,extra=questions[:30],questions[30:]
focus={q['axis']:q for q in extra}
links={}
for row in read('mapping.csv'):
    k=row['要素ID']
    a,b=(int(row[t][1:])-1 for t in ('主質問','副質問'))
    w,r,u=(int(row[t]) for t in ('主係数','副係数','追加係数'))
    if not (0<=a<30 and 0<=b<30 and a!=b and w>r>0 and u==4*(w+r) and
            row['追加質問']==focus[k]['id'] and row['要素名']==e.axes[k]['name']):
        raise ValueError(row)
    links[k]=[a,b,w,r]
if not (len(questions)==75 and len({q['prompt'] for q in questions})==75 and
        [q['id'] for q in questions]==[f'{s}{i+1:02}' for s,n in [('Q',30),('A',45)] for i in range(n)] and
        set(links)==set(focus)==set(e.axes) and len({tuple(v[:2]) for v in links.values()})==45 and
        {a for a,b,w,r in links.values()}==set(range(30))):
    raise ValueError('設問と要素の対応が不正です')

def points(v):
    if type(v) is not int or not 1<=v<=5: raise ValueError('1〜5の整数を指定してください')
    return (v-1)*2.5

def initial(answers):
    vals=list(map(points,answers[:30]))
    return {k:(vals[a]*w+vals[b]*r)/(w+r) for k,(a,b,w,r) in links.items()}

def contribution(group):
    members=e.groups[group['id']]
    weights=[math.exp(group['details'][r['k']]['score']/e.TEMP) for r in members]
    result={}
    for weight,row in zip(weights,members):
        for k,p,t in row['f']:
            result[k]=result.get(k,0)+p*weight
    total=sum(weights)
    return {k:v/total for k,v in result.items()}

shared={k for k,(a,*_) in links.items() if sum(l[0]==a for l in links.values())>1}
UNCERTAINTY=(.35,.90,1.,.90,.35)
TOP=8
DECAY=4.

def followup(ranked,used,answers,gaps=GAPS):
    """上位の配点がばらつく要素を尋ねる。"""
    if len(used)>=MAX_EXTRA or ranked[-1]['rank']==1:return None
    best=ranked[0]['score']
    if round(best-ranked[3]['score'],6)>gaps[len(used)]:return None
    # 8位に同点があれば、ID順で質問が変わらないよう全員含める。
    rows=[(math.exp((r['score']-best)/DECAY),contribution(r)) for r in ranked if r['rank']<=TOP]
    total=sum(w for w,_ in rows)
    def priority(k):
        m=sum(w*f.get(k,0) for w,f in rows)/total
        variance=sum(w*(f.get(k,0)-m)**2 for w,f in rows)/total
        u=UNCERTAINTY[answers[links[k][0]]-1] if k in shared else .35
        return int(variance*u*u*1000000+.5)
    key=max((k for k in links if k not in used),key=priority)
    return focus[key] if priority(key)>0 else None

def evaluate(answers):
    answers=list(answers)
    if len(answers)>35: raise ValueError('最大35問です')
    for v in answers: points(v)
    path=[q['id'] for q in basic[:len(answers)]]
    if len(answers)<30:return dict(path=path,next=basic[len(answers)])
    x=initial(answers)
    sparse=max(answers[:30].count(v) for v in range(1,6))>=29
    used=set()
    for i in range(30,len(answers)+1):
        ranked=e.rank(x)
        hold=sparse or ranked[-1]['rank']==1
        q=None if hold else followup(ranked,used,answers)
        if i==len(answers):
            return dict(path=path,axes=x,hold=hold,next=q,ranked=[] if q or hold else ranked)
        if not q:raise ValueError('終了後の追加回答です')
        k=q['axis']
        used.add(k)
        path.append(q['id'])
        x[k]=(x[k]+4*points(answers[i]))/5
