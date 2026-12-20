"""30分類の配点。Python 3.10以降、実行時は標準ライブラリのみ。"""
from pathlib import Path
import csv,math
ROOT=Path(__file__).resolve().parent
def read(f):return (ROOT/f).read_text(encoding='utf-8-sig')
axes={}
for b,lines in enumerate(read('rules.txt').strip().split('\n-\n')):
 for line in lines.splitlines():
  key,name,description=line.split()
  assert key not in axes
  axes[key]=dict(name=name,desc=description,b=b)
names={}; mids={}; rows=[]
for row in csv.DictReader(read('source.csv').splitlines()):
 names[row['大分類ID']]=row['大分類名']
 mids[row['中分類ID']]=row
points=[[28,19,13,7,3],[10,6,4],[6,4]]
targets=[[10]*5,[8,7,6],[8,6]]
alpha=.75
for l in read('profiles.txt').splitlines():
 g=l[:2]
 for j,p in enumerate(l[3:].split('|'),1):
  k=g+'-%02d'%j
  row=mids[k]
  assert row['大分類ID']==g
  tags=p.split()
  assert len(tags)==3
  factors=[]
  for b,keys in enumerate(tags):
   assert len(set(keys))==len(keys)==len(points[b])
   for key,pt,t in zip(keys,points[b],targets[b]):
    assert axes[key]['b']==b
    factors.append([key,pt,t])
  rows.append(dict(g=g,k=k,n=row['中分類名'],f=factors))
assert len(names)==30 and len(rows)==len(mids)==95 and set(mids)=={r['k'] for r in rows}
def rank(x):
 """x は全軸の {記号: 0～10}。未入力と0を区別する。"""
 if set(x)!=set(axes) or not all(math.isfinite(v) and 0<=v<=10 for v in x.values()):raise ValueError('全軸に0～10を指定してください')
 result=[]
 for g,name in names.items():
  parts=[]
  for row in rows:
   if row['g']!=g:continue
   v=sum(pt*min(1,x[key]/t) for key,pt,t in row['f'])
   parts.append((v,row['k']))
  best=max(z[0] for z in parts)
  avg=sum(z[0] for z in parts)/len(parts)
  result.append(dict(id=g,name=name,score=round(alpha*best+(1-alpha)*avg,6),best=[k for v,k in parts if abs(v-best)<1e-8],mean=avg))
 result.sort(key=lambda r:-r['score'])
 for i,r in enumerate(result):
  r['rank']=i+1 if i==0 or r['score']!=result[i-1]['score'] else result[i-1]['rank']
 return result
if __name__=='__main__':
 x={k:3 for k in axes}
 x.update(情=10,設=9,研=8,検=7,計=6,理=9,精=8,想=7,机=9,急=7)
 print(rank(x)[:3])
