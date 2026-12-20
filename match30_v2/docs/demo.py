"""このフォルダのまま python demo.py で報告書の計算を確認する。"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import axes, rank, mids

x = dict.fromkeys(axes, 4)
x.update(研=9, 設=7, 理=8, 机=9)
for value in (10, 7, 6):
    x["情"] = value
    results = rank(x)
    print("情報技術への関心", value)
    for row in results[:3]:
        print(row["rank"], row["name"], round(row["score"], 4))
    if value == 10:
        for code, part in results[0]["details"].items():
            print(code, mids[code]["中分類名"], round(part["score"], 4))
            if code == "04-02":
                for k, score in part["points"].items():
                    print("  ", axes[k]["name"], x[k], round(score, 4))
