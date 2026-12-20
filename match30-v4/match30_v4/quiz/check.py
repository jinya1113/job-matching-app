"""基本回答・追加質問の経路と配点を確認する。"""
from .scoring import *
from . import baseline
from collections import Counter
import random

def run():
    assert len(e.rows)==95 and len(e.names)==30
    assert Counter(q['category'] for q in basic)=={'興味':10,'得意なこと':8,'普段の行動':7,'過ごしやすさ':5}
    assert all(sum(p for k,p,t in r['f'])==100 for r in e.rows)
    assert all(not any(name in q['prompt'] for name in e.names.values()) for q in questions)
    for v in range(1,6):
        z=evaluate([v]*30)
        assert z['hold'] and not z['ranked']
        for i in range(30):
            a=[v]*30
            a[i]=v%5+1
            assert evaluate(a)['hold']
    for a in ([0],[True],[3.0],[6],[3]*31,[1]*36):
        try:evaluate(a)
        except ValueError:continue
        raise AssertionError(a)
    for rev in (3,4):
        high=0
        for i in range(30):
            a=[1]*30
            a[i]=5
            x=initial(a) if rev==4 else baseline.initial(a)
            rows=e.rows
            high=max(high,max(sum(p*min(1,x[k]/t) for k,p,t in r['f']) for r in rows))
        print('v',rev,'単一基本回答による最大点差（他は1、追加前の中分類）',round(high,2))
    cases={}
    rng=random.Random(771)
    for _ in range(150):
        a=[rng.randint(1,5) for i in range(30)]
        state=evaluate(a)
        while state['next']:
            a.append(rng.randint(1,5))
            state=evaluate(a)
        assert 30<=len(a)<=35 and len(set(state['path']))==len(a)
        assert len(state['ranked'])==30
        assert all(0<=z['score']<=100 for z in state['ranked'])
        cases.setdefault(len(a),''.join(map(str,a)))
    assert len(cases)==6
    print('通過。回答列の例',cases)
if __name__=='__main__':run()
