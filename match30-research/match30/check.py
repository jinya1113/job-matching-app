from engine import *
import numpy as np,json
def save(n,head,rows):
 with (ROOT/(n+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(head);w.writerows(rows)
K=list(axes);G=list(names);N=len(K)
idx=np.array([[K.index(key) for key,_,_ in r['f']] for r in rows])
P=np.array(sum(points,[]));T=np.array(sum(targets,[]))
starts=np.array([next(i for i,r in enumerate(rows) if r['g']==g) for g in G])
sizes=np.diff(np.r_[starts,len(rows)])
def scores(u):
 z=np.zeros((len(u),95))
 for j in range(10):z+=P[j]*np.minimum(1,u[:,idx[:,j]]/T[j])
 return alpha*np.maximum.reduceat(z,starts,axis=1)+(1-alpha)*np.add.reduceat(z,starts,axis=1)/sizes
def tests(u):
 s=scores(u).round(6)
 high=s.max(axis=1,keepdims=True)
 win=s==high
 return (win/win.sum(1,keepdims=True)).sum(0), (s>=np.sort(s,axis=1)[:,[-3]]).sum(0)
rng=np.random.default_rng(20261214)
tot=np.zeros((2,30))
for i in range(60):
 u=rng.integers(0,11,(1000,N))
 tot+=np.array(tests(u))
for x in u[:10]:
 assert all(abs(scores(x[None,:])[0,G.index(z['id'])]-z['score'])<1e-5 for z in rank(dict(zip(K,x.tolist()))))
def trial(i):
 v=np.repeat(2,N);v[idx[i]]=[10,9,8,7,6,8,7,6,8,6]
 return v
def stats(s,j):
 return [int((s[:,j]>np.delete(s,j,axis=1).max(axis=1)+1e-7).sum()),int((s[:,j]>=np.sort(s,axis=1)[:,-3]-1e-7).sum())]
summary=[];cases=[];group=[];long=[];example=[];noise=[];mat=[];diff=[]
for i,r in enumerate(rows):
 j=G.index(r['g']);x=trial(i)
 s=scores(x[None,:])[0]
 a=np.argsort(-s);b=next(k for k in a if k!=j)
 h=stats(scores(np.clip(np.round(rng.normal(x,2,(500,N))),0,10)),j)
 noise.append(h)
 cases.append([r['g'],r['k'],r['n'],round(s[j],3),G[b],round(s[j]-s[b],3),*h,*x])
 for key,p,t in r['f']:long.append([r['g'],names[r['g']],r['k'],r['n'],key,axes[key]['name'],p,t])
for j,g in enumerate(G):
 ids=range(starts[j],starts[j]+sizes[j]);groupmat=np.zeros((sizes[j],N))
 for a,i in enumerate(ids):groupmat[a,idx[i]]=P
 avg=groupmat.mean(0)
 mat.append([g,names[g],*avg.round(4)])
 i=next((i for i in ids if cases[i][5]>0),starts[j])
 example.append([g,names[g],cases[i][1],*cases[i][3:6],*trial(i)])
 test=sum(cases[i][5]>0 for i in ids)
 p=np.mean([noise[i] for i in ids],axis=0)/5
 summary.append([g,names[g],int(sizes[j]),test,*p.round(2),round(tot[0,j],2),int(tot[1,j]),round(tot[0,j]/600,3)])
 print(g,names[g],test,sizes[j],p.round(1),round(tot[0,j]/600,2))
 for a,i in enumerate(ids):
  eff=alpha*groupmat[a]+(1-alpha)*avg
  diff.append([g,rows[i]['k'],rows[i]['n'],*eff.round(5)])
assert min(e[5] for e in example)>0
print('n',N,'mid',sum(c[5]>0 for c in cases),'noise',np.sum(noise,axis=0),'total',tot[0].sum())
def label(key):return axes[key]['name']
labels=list(map(label,K))
save('axes',['記号','領域','要素','高得点の意味'],[[k,['仕事内容への関心','得意分野','環境の許容度'][v['b']],v['name'],v['desc']] for k,v in axes.items()])
save('points',['大分類ID','大分類名','中分類ID','中分類名','記号','要素','配点','満点になる入力値'],long)
save('overview',['大分類ID','大分類名',*labels],mat)
save('effective',['大分類ID','最高点の中分類ID','中分類名',*labels],diff)
save('examples',['大分類ID','大分類名','想定中分類ID','総合点','次点大分類ID','差',*labels],example)
save('validation',['大分類ID','大分類名','中分類数','単独1位の例数','変動1位%','変動上位3%','無作為1位按分','無作為上位3同点込','無作為1位%'],summary)
save('cases',['大分類ID','中分類ID','中分類名','大分類得点','競合ID','点差','変動単独1位件数','変動上位3件数',*labels],cases)
data=dict(reason=read('rationale.txt').splitlines(),axes=axes,names=names,rows=rows,alpha=alpha,summary=summary,cases=[c[:8] for c in cases],mat=[c[2:] for c in mat])
if (ROOT/'template.html').exists():
 (ROOT/'score30.html').write_text(read('template.html').replace('__JSON__',json.dumps(data,ensure_ascii=False,default=int)),encoding='utf8')
demo=[]
for x in ['売客物事','発売創客','交相算発','ケ医検相','ケ暮相整','安医運ケ','情設研検','設建計検','機設製検','事算文検','事物計運','創発技設','暮教相ケ','研生検算','医検相研']:
 a={k:4 for k in axes};a.update(dict(zip(x,[10,9,8,7])))
 demo.append([*[label(k) for k in x],*[v for z in rank(a)[:3] for v in [z['id'],z['name'],round(z['score'],2)]]])
save('compare',['10点','9点','8点','7点']+[str(i)+s for i in (1,2,3) for s in ['位ID','位職種','位得点']],demo)
for n in range(11):
 assert all(v['rank']==1 for v in rank(dict.fromkeys(K,n)))
