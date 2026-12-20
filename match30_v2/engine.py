"""30分類 ⑩ v2。実行時依存は Python 標準ライブラリのみ。"""
import csv
import math
from pathlib import Path
from numbers import Real

ROOT = Path(__file__).resolve().parent
POINTS = ((24, 18, 13, 9, 6), (9, 7, 4), (6, 4))
TARGETS = ((10,)*5, (8, 7, 6), (8, 6))
TEMP = 5.5
LOW = 2

def read(name):
    return (ROOT / name).read_text(encoding="utf-8-sig")

def load_axes(path):
    result = {}
    for block, section in enumerate(read(path).strip().split("\n-\n")):
        for line in section.splitlines():
            code, name, desc = line.split()
            if code in result or block > 2:
                raise ValueError(line)
            result[code] = dict(b=block, name=name, desc=desc)
    if [sum(a["b"] == i for a in result.values()) for i in range(3)] != [29, 10, 6]:
        raise ValueError("要素数を確認してください")
    return result

axes = load_axes("rules.txt")
mids, names = {}, {}
with (ROOT / "source.csv").open(encoding="utf-8-sig", newline="") as file:
    for item in csv.DictReader(file):
        g, k = item["大分類ID"], item["中分類ID"]
        if k in mids or names.setdefault(g, item["大分類名"]) != item["大分類名"]:
            raise ValueError(k)
        mids[k] = item

def load_rows(path, weights):
    result = []
    for line in read(path).splitlines():
        g, profiles = line.split(" ", 1)
        for j, text in enumerate(profiles.split("|"), 1):
            k = f"{g}-{j:02d}"
            tags = text.split()
            if mids[k]["大分類ID"] != g or len(tags) != 3:
                raise ValueError(k)
            factors = []
            for i, codes in enumerate(tags):
                if len(set(codes)) != len(codes) or len(codes) != len(weights[i]):
                    raise ValueError(k)
                for code, p, t in zip(codes, weights[i], TARGETS[i], strict=True):
                    if axes[code]["b"] != i:
                        raise ValueError((k, code))
                    factors.append((code, p, t))
            result.append(dict(g=g, k=k, n=mids[k]["中分類名"], f=factors))
    if len(names) != 30 or len(result) != 95 or set(mids) != {r["k"] for r in result}:
        raise ValueError("分類の対応を確認してください")
    return result

rows = load_rows("profiles.txt", POINTS)
groups = {g: [r for r in rows if r["g"] == g] for g in sorted(names)}

def aggregate(values):
    """指数変換後に平均して、元の点数尺度に戻す。"""
    best = max(values)
    return best + TEMP * math.log(math.fsum(math.exp((v-best)/TEMP) for v in values)/len(values))

def rank(x):
    """45要素を0～10で指定。返り値は30大分類。同点を順位で区別しない。"""
    if set(x) != set(axes) or any(isinstance(v, bool) or not isinstance(v, Real)
                                  or not 0 <= v <= 10 for v in x.values()):
        raise ValueError("全45要素に0～10の数値を指定してください")
    result = []
    for g, members in groups.items():
        parts = {}
        for r in members:
            terms = {k: p*min(1, float(x[k])/t) for k, p, t in r["f"]}
            cautions = [k for k in terms if axes[k]["b"] == 2 and x[k] <= LOW]
            parts[r["k"]] = dict(score=math.fsum(terms.values()), points=terms,
                                 check_environment=cautions)
        values = [part["score"] for part in parts.values()]
        peak = max(values)
        result.append(dict(id=g, name=names[g], score=round(aggregate(values), 6),
                           best=[k for k, v in parts.items() if abs(v["score"]-peak) < 1e-8],
                           mean=math.fsum(values)/len(values), details=parts))
    result.sort(key=lambda r: -r["score"])
    for i, row in enumerate(result):
        row["rank"] = i+1 if not i or row["score"] != result[i-1]["score"] else result[i-1]["rank"]
    return result

def shortlist(x, limit=3):
    """全同点は推薦保留。境界の同点は全件含める。"""
    ranked = rank(x)
    if ranked[-1]["rank"] == 1:
        return []
    return [r for r in ranked if r["rank"] <= limit]

if __name__ == "__main__":
    x = dict.fromkeys(axes, 4)
    x.update(情=10, 研=9, 設=7, 理=8, 机=9)
    for r in shortlist(x):
        print(r["rank"], r["name"], round(r["score"], 2), r["best"])
