import numpy as np,csv
from engine import *
l=[c for row in mids.values() for c in row["ISCOコード一覧"].split(';')]
print(sum(int(r['元職種数']) for r in mids.values()),len(l),len(set(l)))
z={k:4 for k in axes};z.update(発=10,売=9,創=8,客=7)
print(rank(z)[:3])
u=np.random.default_rng(20261214).integers(0,11,(60000,45))
ix=np.array([[list(axes).index(f[0]) for f in r['f']] for r in rows])
i0=[next(i for i,r in enumerate(rows) if r['g']==g) for g in names]
n=np.diff(np.r_[i0,len(rows)])
def score(a,b,c,d=.75):
 s=np.zeros((len(u),95))
 for j,(p,t) in enumerate(zip(sum(points,[]),sum(targets,[]))):
  s+=p*[a/70,b/20,c/10][0 if j<5 else 1 if j<8 else 2]*np.minimum(1,u[:,ix[:,j]]/t)
 return (d*np.maximum.reduceat(s,i0,axis=1)+(1-d)*np.add.reduceat(s,i0,axis=1)/n).round(6)
def winners(s):return s==s.max(axis=1,keepdims=True)
base=winners(score(70,20,10))
for w in [(70,20,10),(60,30,10),(80,10,10),(60,20,20),(70,20,10,.65),(70,20,10,.85)]:
 win=winners(score(*w))
 print("領域別配点・最高点比率（省略時0.75）",w,"首位の重複がない割合",format(((win & base).sum(1)==0).mean(),".2%"))
