"""v3 / v4 で同じ疑似回答と職種配点を使い、質問接続部分を比較する。外部ライブラリ不要。"""
from . import scoring as new,baseline as old
from .scoring import e,points
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from collections import Counter
import random,math,csv
ROOT=Path(__file__).parent
KEYS=[[k for k,(a,*_) in new.links.items() if a==i] for i in range(30)]
def choice(v):return max(1,min(5,math.floor(v+.5)))
def generate(mode,seed,n):
    rng=random.Random(seed)
    for i in range(n):
        if mode=='職業表':
            row=e.rows[i]
            z=dict.fromkeys(e.axes,2)
            for (k,p,t),v in zip(row['f'],[5,5,4,4,3,5,4,4,4,4]):z[k]=v
        else:
            z={k:rng.randint(1,5) for k in e.axes}
        vs=[sum(z[k] for k in keys)/len(keys) for keys in KEYS]
        if mode=='回答揺れ':
            vs=[v+rng.gauss(0,.65) for v in vs]
            follow={k:choice(v+rng.gauss(0,.65)) for k,v in z.items()}
        elif mode=='片寄り':
            vs=[.8*z[keys[0]]+.2*z[keys[-1]] if rng.random()<.5 else .2*z[keys[0]]+.8*z[keys[-1]] for keys in KEYS]
            follow={k:choice(v+rng.gauss(0,.5)) for k,v in z.items()}
        else:follow=z
        yield z,list(map(choice,vs)),follow,(row['g'] if mode=='職業表' else None)

def trace(m,vs,follow,target):
    vals=m.initial(vs)
    used=set()
    ranks=[]
    hold=max(Counter(vs).values())>=29
    while True:
        r=e.rank(vals)
        hold=hold or r[-1]['rank']==1
        ranks.append(31 if hold else next(t['rank'] for t in r if t['id']==target))
        q=None if hold else m.followup(r,used,vs)
        if not q:break
        k=q['axis']
        assert k not in used
        used.add(k)
        w=4 if m is new else 2
        vals[k]=(vals[k]+w*points(follow[k]))/(w+1)
    return ranks,('-' if hold else r[0]['id'])
def chunk(chunk):
    out=[]
    for z,vs,follow,target in chunk:
        if target is None:target=e.rank({k:points(v) for k,v in z.items()})[0]['id']
        a,ga=trace(old,vs,follow,target)
        b,gb=trace(new,vs,follow,target)
        out.append((target,a,b,ga,gb))
    return out
def save(name,data):
    with (ROOT/name).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(data)
def main():
    summary=[['試験','乱数種','例数','版','基本3位内','最終3位内','最終1位','平均追加問','先頭に出た分類数','両版の短い方で打切り時3位内','追加0','追加1','追加2','追加3','追加4','追加5']]
    groups=[['試験','大分類ID','職業','基準先頭例数','v3で3位以内','v4で3位以内','圏内に改善','圏外に変化']]
    with ProcessPoolExecutor(max_workers=6) as pool:
        for mode,seed,n in [('新規',859301,5000),('回答揺れ',837950,5000),('片寄り',998512,5000),('前回再現',781623,5000),('職業表',0,95)]:
            data=list(generate(mode,seed,n))
            rows=[r for batch in pool.map(chunk,[data[i:i+100] for i in range(0,n,100)]) for r in batch]
            for i in (1,2):
                final=[r[i][-1] for r in rows]
                added=[len(r[i])-1 for r in rows]
                stats=[mode,seed,n,'v'+str(i+2),sum(r[i][0]<=3 for r in rows),sum(k<=3 for k in final),final.count(1),round(sum(added)/n,4),len({r[i+2] for r in rows}-{'-'}),sum(r[i][min(len(r[1]),len(r[2]))-1]<=3 for r in rows),*[added.count(k) for k in range(6)]]
                summary.append(stats)
                print(stats,flush=True)
            for gid in sorted(e.names):
                subset=[(a[-1]<=3,b[-1]<=3) for g,a,b,_,_ in rows if g==gid]
                groups.append([mode,gid,e.names[gid],len(subset),sum(a for a,b in subset),sum(b for a,b in subset),sum(b and not a for a,b in subset),sum(a and not b for a,b in subset)])
            save('comparison.csv',summary)
            save('by_group.csv',groups)
if __name__=='__main__':main()
