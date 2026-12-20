# しごと日和　match30 v4

基本30問、5段階、最大5問の追加質問を使った職業探索の試作。実際の適性を判定できるかは未検証。

## 導入

ZIPを展開し、フォルダ match30_v4 をプロジェクトの直下に置く。旧版 match30_v2、match30_v3 や共同制作者の deta は変更不要。VS Code で match30_v4 の親フォルダを開き、ターミナルで次の2行を順番に実行する。Python 3.12 でモジュールの読み込みを確認した。

```bash
python -m pip install -r match30_v4/quiz/requirements.txt
python -m shiny run --reload --launch-browser match30_v4/quiz/app.py
```

Windows で python が見つからない場合は py に置換。停止は Ctrl+C。ブラウザ版は quiz/index.html をPCのブラウザで開く。スマホでは添付ファイルのプレビューでスクリプトが動かない場合があるため、Web配信したページを利用する。単独版は端末内で採点。Shiny版は回答を実行先のサーバーに送って採点するが、アプリでの永続保存は行わない。

## 編集と照合

- docs/match30-v4-method.pdf に研究背景、設問、係数、試算、制約を収録。docs/v2-background.md は前版の文献一覧。旧版固有の配点や検証結果を現行版に適用しない。
- source.csv は大分類・中分類と統計の元表。rules.txt と profiles.txt が45要素と中分類の対応。3点ともv2と同一。得点には求人倍率やAI指標を使わない。
- quiz/questions.csv に設問。並びは Q01〜Q30、A01〜A45。quiz/mapping.csv に主質問、副質問、追加と係数。現行実装では副係数1、追加係数は主副合計の4倍。比率自体を変えるときは scoring.py、view.html、compare.py も変更する。
- engine.py は95中分類を採点し30大分類に集約。quiz/scoring.py が追加質問の決定を担当。quiz/view.html にブラウザ処理、quiz/build.py がデータを埋め込む。quiz/points.csv は中分類ごとの満点と対応する質問を示す生成表で、変更は元ファイルで行う。
- 質問・係数を変えたら親フォルダから以下を実行。基本質問を変えると旧版と回答番号は互換でなくなる。配点を変更した場合は資料の数値も更新する。

```bash
python -m match30_v4.quiz.build
python -m match30_v4.quiz.check
python -m match30_v4.quiz.compare
```

比較プログラムは疑似データを生成し、comparison.csv と by_group.csv を再作成する。前版の共通基準を評価するときは旧版から profiles.txt、rules.txt と職種IDの対応を変えないこと。標準ライブラリだけで動く。

## 確認用の例

入力順 42244133525345111143553324424212543 では、追加が A26、A10、A15、A16、A01 の順。保安職63.78点、農林漁業職63.07点、美術・デザイン・写真・映像職62.60点。最初の30問すべて3の場合や、1問だけ違う場合は判定保留。回答一覧から変更すると、後続の追加回答だけが破棄される。

この一式には旧版の診断ページを含めていない。GitHubには別フォルダとして追加できる。

## v4の比較用コード

quiz/baseline.py と baseline.csv はv3の計算を再現するためのもの。questions.csv はv3から変更していない。主質問と副質問の比は8対1、追加確認がある場合は8対1対36。配点上位の仕事内容を候補ごとに重み付けし、上位8位までの間で重みが異なる要素を優先する。質問選択の条件は scoring.py に記載。詳細と出典は docs/match30-v4-method.pdf を参照。

quiz/comparison.csv が全体、quiz/by_group.csv が職種別。共通の基準は45要素を個別に採点したときの首位。職業表の95例に限っては、生成に用いた中分類の所属大分類を基準とする。実際の人の正答率ではない。

1問の答えで順位が変わるかを確かめる表示は、単独首位がある場合に表示。中立以外の回答を一つずつ中立にして追加回答を固定。保留は残留回数に加えない。Shiny版でもこの感度分析のみブラウザ側で実施する。
