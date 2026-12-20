"""開発用。python validate.py で結果と単独HTMLを再作成。"""
import csv, hashlib, json
import numpy as np
from engine import (ROOT, POINTS, TEMP, LOW, axes, rows, read, names, load_rows,
                    load_axes, rank, shortlist)

assert hashlib.sha256((ROOT/'source.csv').read_bytes()).hexdigest() == 'a971306d7241e8203ef8ead52064e9b8c222cba678acd3f208fbca89aae9f774'
old_pts = ((28,19,13,7,3),(10,6,4),(6,4))
old = load_rows('v1_profiles.txt',old_pts)
changes = json.loads(read('revisions.json'))
keys, ids = list(axes), sorted(names)
size = np.array([sum(r['g']==i for r in rows) for i in ids])
start = np.r_[0,size.cumsum()[:-1]]
expected = np.repeat(np.arange(30),size)
assert [ids[i] for i in expected] == [r['g'] for r in rows]
def save(path, header, lines):
    with (ROOT/path).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(header)
        w.writerows(lines)

def indices(rr):
    return np.array([[keys.index(k) for k,_,_ in r['f']] for r in rr])

def scores(x,rr=rows,weights=POINTS):
    z=np.zeros((len(x),95))
    for j,(_,_,t) in enumerate(rr[0]['f']):
        z+=sum(weights,())[j]*np.minimum(1,x[:,indices(rr)[:,j]]/t)
    return z

def agg(z,t=TEMP):
    def avg(a): return np.add.reduceat(a,start,axis=1)/size
    if t<1: return np.round(t*np.maximum.reduceat(z,start,axis=1)+(1-t)*avg(z),6)
    return np.round(t*np.log(avg(np.exp(z/t))),6)

def winners(s): return s==s.max(1,keepdims=True)
def shares(s):
    w=winners(s)
    return (w/w.sum(1,keepdims=True)).mean(0)*100
def means(s): return [s[size==i].mean() for i in range(1,6)]
def change(a,b):return round(100*(~(winners(a)&winners(b)).any(1)).mean(),3)
def trial(rr):
    x=np.full((95,45),2)
    x[np.arange(95)[:,None],indices(rr)]=[10,9,8,7,6,8,7,6,8,6]
    return x
def matches(s,exp):
    correct=s[np.arange(len(s)),exp]
    return (correct==s.max(1))&(winners(s).sum(1)==1),correct>=np.sort(s,axis=1)[:,-3]
def counts(s,exp):return [int(m.sum()) for m in matches(s,exp)]
def both(x): return agg(scores(x,old,old_pts),.75),agg(scores(x))
def rnd(a):return np.round(a,4).tolist()

for c in range(11):
    x=dict.fromkeys(keys,c)
    assert not shortlist(x) and all(a['rank']==1 for a in rank(x))
for v in (None,float('nan'),True,-1,11,'9'):
    try: rank(dict(dict.fromkeys(keys,4),人=v))
    except ValueError:pass
    else:raise AssertionError(v)
try:rank({})
except ValueError:pass
else:raise AssertionError()
assert any('人' in d['check_environment'] for r in rank(dict.fromkeys(keys,0)) for d in r['details'].values())
assert all(sum(p for k,p,t in r['f'])==100 for r in rows)
assert set(keys)=={k for r in rows for k,p,t in r['f']}
assert set(changes)=={a['k'] for a,b in zip(rows,old) if [f[0] for f in a['f']]!=[f[0] for f in b['f']]}
old_axes=load_axes('v1_rules.txt')
labels=['仕事内容への関心','得意分野','環境の許容度']
save('axes.csv',['記号','領域','要素','高得点の意味','採用中分類数','初版の説明'],[
    [k,labels[a['b']],a['name'],a['desc'],int((indices(rows)==j).sum()),old_axes[k]['desc']]
    for j,(k,a) in enumerate(axes.items())])
save('points.csv',['大分類ID','大分類名','中分類ID','中分類名','記号','要素','配点','満点になる入力値'],
     [[r['g'],names[r['g']],r['k'],r['n'],k,axes[k]['name'],p,t] for r in rows for k,p,t in r['f']])
def desc(r):return ' / '.join(axes[k]['name']+str(p) for k,p,t in r['f'])
save('review95.csv',['中分類ID','中分類名','初版','新案','個別の再検討（共通配点変更は全行）'],[
    [r['k'],r['n'],desc(o),desc(r),changes.get(r['k'],'要素の種類と優先順は維持')] for r,o in zip(rows,old)])
mat=np.zeros((95,45))
mat[np.arange(95)[:,None],indices(rows)]=sum(POINTS,())
mat=np.add.reduceat(mat,start,axis=0)/size[:,None]
save('overview.csv',['大分類ID','大分類名']+[a['name'] for a in axes.values()],
     [[g,names[g],*rnd(m)] for g,m in zip(ids,mat)])
# 同じ入力で両版を検証。調整時に使った乱数と評価用は分ける。
def check_engine(x):
    s=agg(scores(x))
    for v,row in zip(x,s):
        ans=rank(dict(zip(keys,v.tolist())))
        assert all(abs(row[ids.index(r['id'])]-r['score'])<1.1e-6 for r in ans)
        assert all(0<=r['score']<=100 for r in ans)

def select():
    rng=np.random.default_rng(1274)
    x=rng.integers(0,11,(18000,45))
    base=trial(rows)
    noise=np.clip(np.rint(rng.normal(np.repeat(base,100,0),2)),0,10)
    data=[]
    for p in [old_pts,((25,18,13,9,5),(9,7,4),(6,4)),POINTS]:
        z=scores(np.vstack([x,base,noise]),rows,p)
        for t in [.75,.55,.45,.35,4,5,5.5,6,8,10,12,15]:
            s=agg(z,t)
            w=shares(s[:len(x)])
            m=means(w)
            data.append([str(p),('最高点比率' if t<1 else '指数平均の係数'),t,
                         *rnd(m),round(max(m)-min(m),4),round(w.std(),4),
                         counts(s[len(x):len(x)+95],expected)[0],
                         counts(s[-len(noise):],expected.repeat(100))[0]])
    save('candidates.csv',['配点','方式','係数',*[str(i)+'分類の平均首位率%' for i in range(1,6)],'最大差pt','30分類標準偏差pt','単独首位数/95','変動後の単独首位数/9500'],data)
select()
x=np.random.default_rng(842681).integers(0,11,(60000,45))
check_engine(np.vstack([x[:150],trial(rows),trial(old)]))
a,b=both(x)
u,v=shares(a),shares(b)
bygroup=[[k,names[k],int(n),round(i,4),round(j,4)] for k,n,i,j in zip(ids,size,u,v)]
save('validation.csv',['大分類ID','大分類名','中分類数','初版1位%','新案1位%'],bygroup)
stats={'sizes':[rnd(means(w)) for w in [u,v]],'std':[round(w.std(),4) for w in [u,v]],'change':change(a,b)}
print(stats)
# 組合せを切り替え、集計方式と要素選びの効果を分離する。
separate=[]
for name,rr,p,t in [('初版',old,old_pts,.75),('要素のみ変更',rows,old_pts,.75),('要素＋配点変更',rows,POINTS,.75),('集計のみ変更',old,old_pts,TEMP),('新案',rows,POINTS,TEMP)]:
    w=shares(agg(scores(x,rr,p),t))
    m=means(w)
    separate.append([name,*rnd(m),round(max(m)-min(m),4),round(w.std(),4)])
save('effects.csv',['変更内容',*[str(i)+'分類の平均首位率%' for i in range(1,6)],'最大差pt','標準偏差pt'],separate)
sens=[]
for mix in [(60,30,10),(80,10,10),(60,20,20)]:
    def alter(rr,p,t):
        weights=tuple(tuple(z*new/sum(q) for z in q) for q,new in zip(p,mix))
        return agg(scores(x,rr,weights),t)
    sens.append([str(mix),change(a,alter(old,old_pts,.75)),change(b,alter(rows,POINTS,TEMP))])
save('sensitivity.csv',['関心・得意・環境','初版首位交代%','新案首位交代%'],sens)
print(sens)
stats['sens']=sens
noise=np.random.default_rng(118214).normal(0,2,(47500,45))
tests=[]
for label,rr in [('初版例',old),('新案例',rows)]:
    base=trial(rr)
    for text,xx,exp in [('標準',base,expected),('変動',np.clip(np.rint(np.repeat(base,500,0)+noise),0,10),expected.repeat(500))]:
        tests.append([label,text,len(xx),*[i for s in both(xx) for i in counts(s,exp)]])
print(tests)
stats['tests']=tests
save('stability.csv',['入力の設計元','条件','件数','初版単独1位','初版上位3同点込','新案単独1位','新案上位3同点込'],tests)
cases=[]
for line in read('examples.txt').splitlines():
    g,title,codes=line.split()
    z=np.full((1,45),4)
    z[0,[keys.index(k) for k in codes]]=[10,9,8,7]
    result=[]
    for s in both(z):
        result.extend([int(1+(s[0]>s[0,ids.index(g)]).sum()),'・'.join(names[ids[i]] for i in np.flatnonzero(winners(s)[0]))])
    cases.append([g,names[g],title,codes,*result])
save('cases.csv',['想定ID','想定大分類','入力例','強い4要素','初版の想定順位','初版1位','新案の想定順位','新案1位'],cases)
stats['cases']=[[sum(r[j]<=n for r in cases) for n in (1,3)] for j in (4,6)]
print(stats['cases'])
for line in cases:
    if line[6]>3: print(line)
# 二値・各領域で自己評価がまとまって動く場合は別に検査
stress=[]
rng=np.random.default_rng(90321)
levels=rng.integers(2,9,(20000,3))
for mode,z in [('二値',rng.integers(0,2,(20000,45))*10),('領域別に連動',np.clip(np.rint(np.repeat(levels,[29,10,6],axis=1)+rng.normal(0,2,(20000,45))),0,10))]:
    for ver,s in zip(['初版','新案'],both(z)):
        w=shares(s)
        m=means(w)
        stress.append([mode,ver,*rnd(m),round(max(m)-min(m),4),round(w.std(),4),int((winners(s).sum(1)>1).sum())])
print(stress)
save('stress.csv',['分布','版',*[str(i)+'分類の平均首位率%' for i in range(1,6)],'最大差pt','標準偏差pt','同率首位あり/20000'],stress)
stats['stress']=stress
report=dict(axes=axes,names=names,rows=rows,mat=mat.tolist(),reason=read('rationale.txt').splitlines(),
            changes=changes,summary=bygroup,stats=stats,temp=TEMP,low=LOW,old=old)
(ROOT/'score30.html').write_text(read('template.html').replace('__JSON__',json.dumps(report,ensure_ascii=False).replace('<','\\u003c')),encoding='utf-8')
