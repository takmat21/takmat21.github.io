# 統括AI（先輩）の朝刊の更新手順（社内用）

- 対象：階層型AIエージェントと関連する話題（オーケストレーション、記憶・コンテキスト管理、引き継ぎ、人の承認、評価・信頼性、エージェントの安全）の最新記事。

- 週のまとめ：`news/data/<週の月曜日 YYYY-MM-DD>.json`（形式は既存ファイルと同じ。items に title/category/date/source/url/announcement/reaction/implication/reaction_sources[source,url,note]）
- 毎日の記事：`news/daily/<YYYY-MM-DD>-<英字の短い名前>.json`（1日に複数可）
  - `{"date","title","kind","category","lead","sections":[{"heading":"","paragraphs":[...]}],"links":[{"source","url","note":"元記事"}]}`（朝刊は "kind":"朝刊"、AIニュースは "kind" なし。12/2〜「自社のAIチームの運用から見ると」の節は書かない。見出しはページに出ない）
  - 1本の記事を読んで日本語でまとめる（全文の翻訳はしない）。長さは決めない：面白い記事は背景・経緯・数字・関係者の言葉・反応まで書く（12/1 松村さん）。書き方・記事の選び方はナレッジ帳の lab-morning・lab-what。
- JSON を置いたら `python3 tools/build_news.py` を実行（サムネイルは各記事の og:image を自動で取得してJSONに保存）。
- 守ること：実際に開いて読んだ記事だけを使う。要約は自分の言葉で書き、文章を写さない。数字は出典にあるものだけ。「非エンジニア」は使わない。発行：ZAZOU Inc.

## 写真のない号の見出し画像
元記事に写真（og:image）がない号は、build_news.py が tools/news_thumb.js で見出し画像 news/d/<slug>/thumb.png を自動で作る（カテゴリ・題名・日付入り、1200x628）。配色8種×構図5種（同心円・光と枠・左の色面・波線・ドット）を題名から選ぶので号ごとに見た目が変わる（11/6分から）。題名などが変わったときだけ作り直す（thumb.key で判定）。

## 出典は必ず載せる（11/3 松村さん）
各号の記事ページには「出典」欄が出る（links から自動生成）。links の1件目（元記事）には次を必ず入れる。
- source：発行元（例：arXiv、Anthropic、TechTimes）
- title：元記事・論文の題名（原文のまま）
- org：書いた人・研究チームと所属（例：「研究：シンガポール国立大学の研究チーム／報道：TechTimes」、論文なら著者と所属）
- published：公開日（論文は投稿日と版）
- url：元記事のURL
lead（冒頭の一文）にも、どこの研究チーム・会社の話かを入れる。

## 写真のない号に写真を入れる（11/14 松村さん「朝刊のサムネにも写真をつけて APIなしで」）
出典の写真（og:image）が使えない号は、`python3 tools/news_photo.py <slug> "<英語の検索語>"` で候補を出し、番号を付けてもう一度呼ぶと、news/d/<slug>/bg.jpg と JSON の `bg`（撮影者・ライセンス・元のページ・変更点）ができる。build_news.py が、その写真を敷いた見出し画像を作り、一覧と記事に出どころを出す。画像生成のAPIは使わない（0円）。使うのは CC0・パブリックドメイン・CC BY だけ。人の顔が主役の写真、ロゴや商品が主役の写真は選ばない。選んだ絵は統括が目で見る。
