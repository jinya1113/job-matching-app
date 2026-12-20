"""質問表からオフライン版と配点の参照表を生成する。"""
from pathlib import Path
from .scoring import e, GAPS, MAX_EXTRA, LEVELS, questions, basic, links, UNCERTAINTY, shared, TOP, DECAY
import json
import csv

ROOT=Path(__file__).resolve().parent

def content(server=False):
    fields=['評価年','有効求人倍率（参考値）','求人倍率対応方法','求人倍率元職業名','求人倍率注記','ILO生成AI曝露度平均','DAIOE生成AI曝露度平均','DAIOEAI全般曝露度平均','元職種数','ILO有効職種数','DAIOE生成AI曝露度有効職種数','DAIOEAI全般曝露度有効職種数']
    dataset=dict(questions=questions,links=links,levels=LEVELS,axes=e.axes,groups=e.groups,names=e.names,
                 values={k:[r[f] for f in fields] for k,r in e.mids.items()},
                 gaps=GAPS,shared=sorted(shared),unc=UNCERTAINTY,top=TOP,decay=DECAY,limit=MAX_EXTRA,temp=e.TEMP,low=e.LOW,server=server)
    # JSONをスクリプト内に含めるためタグの開始をエスケープ。
    packed=json.dumps(dataset,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    return (ROOT/'view.html').read_text(encoding='utf8').replace('__DATA__',packed)

def build():
    head='<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>しごと日和 | 30職種の適職診断</title></head><body>'
    (ROOT/'index.html').write_text(head+content()+'</body></html>',encoding='utf8')
    with (ROOT/'points.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['大分類ID','大分類名','中分類ID','中分類名','区分','要素ID','要素名','満点','主質問','副質問'])
        for row in e.rows:
            for k,pts,_ in row['f']:
                a,b,_,_=links[k]
                w.writerow([row['g'],e.names[row['g']],row['k'],row['n'],['関心','得意','環境'][e.axes[k]['b']],k,e.axes[k]['name'],pts,basic[a]['id'],basic[b]['id']])
if __name__=='__main__':build()
