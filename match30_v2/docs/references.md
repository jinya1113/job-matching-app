# match30 v2　参考文献とデータ出所

2026年12月21日版。報告書と共通の参照番号を使用。外部論文は原典へのリンクを掲載し、本文は複製していない。公開範囲は調査時点のもの。

## 資料と実装の対応

| 項目 | 資料 | 位置づけ |
|---|---|---|
| 分類、配点、検証 | ［01］ | 本試作の直接資料 |
| 個人と職務の適合、職業興味 | ［02］［03］ | 研究上の背景 |
| 興味・能力・仕事環境の区分 | ［04］〜［07］ | 概念の比較。45要素は独自に設計 |
| 中分類の加重合計と感度分析 | ［08］ | 分析方法の参考 |
| 職業分類、AI曝露、求人倍率 | ［09］〜［13］ | 職業情報の出所。順位の計算には不使用 |
| 大分類の集計式 | ［14］ | 実装後の数式の照合。係数は本試作の比較で選定 |

## 提供資料との照合

- 職業分類はグループ提供CSVをそのまま収録。採点に使うのは大分類と中分類の区分。［09］の公式体系とグループの集約先を区別する。
- 以前の照合ではILOの2025年指標は427コードの平均・標準偏差を付表A1で確認。DAIOEは配布CSVの424行のコード、年、両指標とパーセンタイルを照合し、対象427コードのうち416コードで値が得られた。欠損をゼロとして扱わない。
- 求人倍率は［13］の第21表−7、2025年の69行を照合。複数区分の単純平均と、元の求人数・求職者数を合算して算出した倍率は一般に異なる。提供表の「求人倍率対応方法」「求人倍率注記」を確認する。
- 以上は数値と資料の対応の確認。グループが最初に入手した版、日付、当時の分類手順を特定したものではない。

## 01　この版の設計と実装

**同梱**

グループ提供「分類ごとの数値割り当て.csv」および match30_v2（2026年12月21日版）。

大・中分類は source.csv に由来する。要素・配点の設定は profiles.txt、rules.txt、engine.py に、比較結果は candidates.csv と effects.csv に記録した。


## 02　人と仕事の適合

**要旨公開・全文は契約による**

Kristof-Brown, A. L., Zimmerman, R. D., & Johnson, E. C. (2005). Consequences of Individuals’ Fit at Work: A Meta-Analysis of Person–Job, Person–Organization, Person–Group, and Person–Supervisor Fit. Personnel Psychology, 58(2), 281–342.

職務・組織などとの適合に関する172研究をまとめたメタ分析。個人と職務の適合という観点の背景資料。

- [論文 DOI](https://doi.org/10.1111/j.1744-6570.2005.00672.x)
- [出版社の要旨](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1744-6570.2005.00672.x)

## 03　興味と成果

**要旨公開・全文は契約による**

Nye, C. D., Su, R., Rounds, J., & Drasgow, F. (2012). Vocational Interests and Performance: A Quantitative Summary of Over 60 Years of Research. Perspectives on Psychological Science, 7(4), 384–403.

60研究を統合し、職業興味および環境との一致と、業績・学業成績や継続との関連を分析。配点比率を直接支持する研究ではない。

- [論文 DOI](https://doi.org/10.1177/1745691612449021)
- [要旨](https://pubmed.ncbi.nlm.nih.gov/26168474/)

## 04　ホランドと職業興味

**無料PDF**

Rounds, J., Hoff, K., & Lewis, P. (Eds.). (2021). O*NET Interest Profiler Manual, version 1.0. National Center for O*NET Development.

第1章、特に図1にホランドの6領域（RIASEC）。興味を整理する考え方の背景。v2の関心29要素は独自で、6尺度の検査は実施していない。

- [公式解説](https://www.onetcenter.org/reports/IP_Manual.html)
- [第1章へ](https://www.onetcenter.org/dl_files/IP_Manual.pdf#page=6)

## 05　職業特性の分類

**公開解説**

National Center for O*NET Development. The O*NET Content Model.

興味・能力・仕事環境などを整理した公開例。v2の45要素との公式な対応関係は設定していない。

- [分類体系](https://www.onetcenter.org/content.html)

## 06　職業情報の国内例

**公開解説**

厚生労働省「職業情報提供サイト（job tag）」しごと能力プロフィールの数値説明ページ、職業情報ダウンロード。

数値の説明で興味・スキルなどの区別を確認できる。初期に比較した資料。v2の配点には値や質問文を転用していない。

- [数値の意味](https://shigoto.mhlw.go.jp/User/about_ability)
- [配布ページ](https://shigoto.mhlw.go.jp/User/download)
- [利用規約](https://shigoto.mhlw.go.jp/User/tos)

## 07　職業調査の方法

**無料PDF・日本語**

労働政策研究・研修機構（2026）『「job tag」（職業情報提供サイト）のインプットデータ開発に関する研究（2025年度）』資料シリーズ No.310。

職業別の調査と職業情報の更新に関する国内の方法論的資料。v2の配点にはこの調査の測定値を使用していない。

- [JILPT 報告書](https://www.jil.go.jp/institute/siryo/2026/310.html)
- [全文PDF](https://www.jil.go.jp/institute/siryo/2026/documents/0310.pdf)

## 08　加重和と感度分析

**無料PDF**

Department for Communities and Local Government (2009). Multi-criteria analysis: a manual. London. Chapter 6, p.65.

第6章の加重合計と感度分析の手順が、中分類の採点および配分変更の比較に対応する。

- [政府サイト](https://www.gov.uk/government/publications/multi-criteria-analysis-manual-for-making-government-policy)
- [本文 p.65](https://assets.publishing.service.gov.uk/media/5a790545e5274a2acd18b975/1132618.pdf#page=67)

## 09　職業分類

**公開解説**

International Labour Organization. International Standard Classification of Occupations (ISCO-08). ILOSTAT.

ISCO-08の構造の説明では細分類は436。提供資料で採用した427コードと集約先の30大分類はプロジェクト固有の範囲。

- [ILO 分類体系](https://ilostat.ilo.org/methods/concepts-and-definitions/classification-occupation/)

## 10　生成AIへの曝露

**無料PDF**

Gmyrek, P., Berg, J., Kamiński, K., Konopczyński, F., Ładna, A., Nafradi, B., Rosłaniec, K., & Troszyński, M. (2025). Generative AI and Jobs: A Refined Global Index of Occupational Exposure. ILO Working Paper 140. Geneva: ILO. Annex, Table A1.

付表A1が職業単位の照合元。生成AIが影響しうる仕事の範囲に関する指標であり、雇用の喪失確率は示さない。

- [DOI](https://doi.org/10.54394/HETP0387)
- [資料ページ](https://www.ilo.org/publications/generative-ai-and-jobs-refined-global-index-occupational-exposure)
- [付表A1へ](https://www.ilo.org/sites/default/files/2025-05/WP140_web.pdf#page=51)

## 11　DAIOE の配布データ

**公開データ**

Engberg, E., Görg, H., Hellsten, M., Javed, F., Lodefalk, M., Längkvist, M., Monteiro, N., Kyvik Nordås, H., Pulito, G., Schroeder, S., & Tang, A. (2026). DAIOE: Dynamic AI Occupational Exposure, v1.1.1. Zenodo. doi:10.5281/zenodo.24494713.

2025年対象のISCO-08版。生成AIとAI全般の指標を区別した。書誌は配布元の引用例に準拠。提供表の取得時の版は未確定。

- [AI-Econ Lab](https://ai-econlab.com/daioe/)
- [配布CSV](https://ai-econlab.com/assets/daioe-scores/daioe_isco08_2025.csv)

## 12　DAIOE の関連論文

**無料PDF**

Engberg, E., Görg, H., Lodefalk, M., Javed, F., Längkvist, M., Monteiro, N., Kyvik Nordås, H., Pulito, G., Schroeder, S., & Tang, A. (2023). AI Unboxed and Jobs: A Novel Measure and Firm-Level Evidence from Three Countries. Örebro University School of Business, Working Paper 13/2023.

DAIOEの関連研究。研究一覧には2026年の表記もあるが、ここではリンク先PDFの表紙に従った。配布データの書誌は［11］。

- [2023年版PDF](https://www.oru.se/globalassets/oru-sv/institutioner/hh/workingpapers/workingpapers2023/wp-13-2023.pdf)
- [研究一覧](https://ai-econlab.com/research/)

## 13　求人倍率

**公開統計**

厚生労働省「一般職業紹介状況（職業安定業務統計）」長期時系列表21、第21表－7「職業別有効求人倍率（パートタイムを含む常用）」2025年欄。

2025年欄を照合。求職者1人あたりの求人の目安であり、職業別の不足人数は表していない。

- [検索ページ](https://www.e-stat.go.jp/stat-search/files?data=1&layout=dataset&metadata=1&page=1&query=%E6%9C%89%E5%8A%B9%E6%B1%82%E4%BA%BA%E5%80%8D%E7%8E%87&toukei=00450222&tstat=000001020327)
- [照合用Excel](https://www.e-stat.go.jp/stat-search/file-download?statInfId=000040533678&fileKind=0)
- [計算の定義](https://www.mhlw.go.jp/roudou-navi/data/01/)

## 14　高得点を重視する集計式

**無料PDF**

Asadi, K., & Littman, M. L. (2017). An Alternative Softmax Operator for Reinforcement Learning. Proceedings of Machine Learning Research, 70, 243–252.

第5節冒頭の mellowmax で ω＝1/5.5 と置くとv2と同じ式。実装後の数式照合に使用。原論文の対象は強化学習で、職業選択への有効性は検証していない。

- [学会掲載ページ](https://proceedings.mlr.press/v70/asadi17a.html)
- [第5節へ](https://proceedings.mlr.press/v70/asadi17a/asadi17a.pdf#page=3)

