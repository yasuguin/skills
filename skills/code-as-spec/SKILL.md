---
name: code-as-spec
description: "情報をコード・テスト・型・コミット本文・用語集・ADR・利用者向け文書のどこに置くかの基準と、repo を丸ごとその形に正すときの入口。コメントを書くか迷ったとき、docs を頼まれたとき、spec・ticket を片付けるとき、issue / PR の内容をコミットへ残すときに読む。「code-as-spec に直して」「仕様書とコメントを整理して」なら、no-docs・no-comments・no-prose を順に進める。"
---

# code-as-spec

「この情報をどこに置くか」という問いに答える。正本はコード・テスト・型とし、ほかの媒体はそれらで表せないものだけを持つ。

## 今ある repo を正す

`/code-as-spec` だけが入力されたとき、または「code-as-spec に直して」「仕様書とコメントを整理して」と依頼されたときの入口である。対象が 1 つに絞られていれば、その skill だけを使う。

1. `no-docs`: 仕様書・計画・作業メモを移して削除する。文書にしかない外部の事情がコメントへ移るため、コメントより先に行う。
2. `no-comments`: コメントを移して削除する。文書の移行とは別の commit にする。
3. `no-prose`: エージェントへの指示文が増えすぎていれば、検査に移して減らす。

始める前に、3 つのうちどれが必要かを件数で示す。削除する範囲の承認は、それぞれの skill の手順で得る。

新しく書くときは、下の Workflow 1 だけを使う。

## Roles

媒体ごとに答える問いを分ける。問いが重ならなければ、同じ内容が二か所に書かれることもない。土台は t_wada の「コードには How、テストコードには What、コミットログには Why、コードコメントには Why not」（2017-09-05 のポスト）である。コメントの範囲は、[pstack](https://github.com/cursor/plugins/tree/main/pstack) の `no-comments`（MIT）に合わせて狭めている。

- **コード**: How。自分たちのコードの意外さは、名前・型・関数の抽出・構造で解消する
- **テスト**: What（public interface から観測できる振る舞い）と、守らせたい制約
- **型 / schema / lint**: 破れない制約（domain rule、入力制約、外部 contract）
- **コメント**: 自分たちでは変えられない外部の事情、公開 API の契約、ツールが読む印（範囲は Workflow 1）
- **コミットメッセージ**: Why / Why not（`principle-keep-why-in-history`）
- **ADR**: 最後の手段。上のどれにも収まらない判断
- **GLOSSARY.md**: 語彙
- **issue / PR**: 作業中の議論・合意・レビューの場。remote にしか残らないため、remote を移行すると失われる。便利なので使うが、保管性は repo 内の媒体より低い

## Truth Hierarchy

正本はこの 3 つだけで、矛盾した場合は上から順に正とする。

1. source code
2. tests
3. types / schemas / public interfaces

source code と tests の食い違いは、順位だけで解決しない。テストは意図した振る舞いを表すため、食い違いは不具合の兆候として扱い、どちらが意図どおりかを確かめてから修正する。

docs は無価値ではない。ただし、コードとテストに追従して更新し続ける「正本の複製」にはしない。

コメント（Workflow 1 のコメントの区分）、README などの利用者向け docs、`GLOSSARY.md`、ADR は正本ではない。コードで表せない外部の事情・語彙・判断を補う媒体であり、コードと食い違った場合はコードに合わせて直す。spec docs は一時的なもの（「Temporary Design and Planning Docs」）。コミットメッセージと issue / PR は履歴。

`GLOSSARY.md`（用語集）と `docs/adr/`（ADR）は「正本の複製」ではない。用語集はコードのシンボル名から復元できない意味の境界を、ADR はコードに現れない判断の理由を持つ。小さいため、追従コストが低い。コードが ADR の判断から外れた場合は、新しい判断の ADR を作成して旧 ADR を削除するため、追従して更新する義務も発生しない。書き方は `domain-modeling` skill の `GLOSSARY-FORMAT.md` / `ADR-FORMAT.md` が正本である。

## Core Rules

- 仕様書や docs を書く前に、その情報をテスト・型・コミット本文のどこに置けるかを決める。
- 許可値やデフォルトは既存の定数・型から導出する（`principle-single-source-of-truth`）。
- すべての媒体を日本語で書く。対象はコメント、テスト名（`describe` / `it` の文字列）、コミットメッセージ、issue、PR、ADR、GLOSSARY.md とする。技術識別子・コード内シンボル・URL はそのまま残す。例外は、既存の英語コードベースとの整合、言語仕様上の識別子、ユーザーによる明示的な指定の 3 つとする。
- 新しく置く文書は、`GLOSSARY.md`、ADR、README などの利用者向け文書、外部との契約、運用手順に絞る。今ある文書は、役に立っているなら残す。AI に読ませるための独立した文書は、確率的に読み落とされるので増やさない。

## Temporary Design and Planning Docs

spec・plan・ticket・設計メモ・調査メモ・進捗・migration log はすべて一時的なもので、正本ではない。手書きの設計 spec（`docs/specs/` など）や、`to-spec` / `to-tickets` / `wayfinder` が生成する spec・ticket・map（GitHub Issues）が該当する。1 セッションで終わる作業では plan ファイルを作らず、会話の中で整理してそのまま実装する。

- 調査メモや作業メモは最初から repo の外（OS の一時ディレクトリ）に置く。
- issue tracker 上の spec / ticket と PR は remote にしか残らない。閉じる前に、そこにしかない情報を repo 内の媒体へ移す。守らせたい制約は test / type へ、変更の Why は main に残るコミットの本文へ、用語は `GLOSSARY.md` へ移し、ADR の条件を満たす判断は ADR 提案へ回す。全文を転記するのは repo 内の手書き spec だけで、下の手順で転記してから `git rm` する。
- spec とコードがずれたら、コード、テスト、型を正とする。追従更新はしない。
- `AGENTS.md` が spec を正本としている repo や、捨てる spec が何本もある repo では、`no-docs` を使う。
- repo 内の手書き spec は、完了時に全文を完了 commit の詳細メッセージへ転記してから `git rm` する。履歴に全文が残るため、リポジトリには残さない。

  ```bash
  spec=docs/specs/YYYY-MM-DD-<feature>.md
  msg=$(mktemp)
  { printf '%s\n\n' '<subject>'; cat "$spec"; } > "$msg"
  git rm -q "$spec" && git commit -F "$msg"
  ```

- spec にだけ残っている有用な判断があれば、必要な部分だけを test / type / commit / 利用者向け doc に移す。
- 破棄する前に、そこにしか残っていない用語は `GLOSSARY.md` へ記載し、ADR の条件を満たす判断は Workflow 1 のとおりユーザーに提案する。どちらも本来は確定した時点で記載・提案するもので、完了時の移行は取りこぼしを拾う保険である。

## Workflow

### 1. 情報の置き場所を決める

依頼内容を次のいずれかに分類する。この一覧が「情報の置き場所」の分類の正本である。置き場所のルールを変えるときはここだけを直し、ほかの skill や文書にはここを指す 1 行だけを置く。

- **実行可能な振る舞い**: test に置く
- **データ形状 / domain rule / 外部 contract**: type、schema、validator、contract test に置く
- **守らせたい制約**（「消すな」「この順でないと壊れる」「文言を変えるな」）: 構造 → 型 → lint・CI check → test の順に、最も上の段階で止める。段ごとのやり方は `correct`
- **自分たちのコードの意外さ**: 名前・型・関数の抽出・構造によって、説明が不要な形にする
- **なぜその実装か / なぜ別のやり方をしないか / なぜ今この変更をしたか**: コミットメッセージの本文に置く。書き方と読み方は `principle-keep-why-in-history`
- **コメント**: 次の 4 つだけとする。これがコメントの基準の正本で、`no-comments` の仕分けもこれに従う
  - 自分たちでは変えられない外部の事情: 依存ライブラリ・プラットフォーム・vendor・プロトコル・外部 API の罠と、それに強いられた挙動。直下のコードからも、grep で 1 回たどれる範囲（呼び出し側・呼び出し先・型・テスト）からも復元できない理由だけを、現在形の 1〜2 行で書く。外部仕様の公開ページの URL は添えてよい
  - 公開 API の契約を書く doc コメント。コピーして配る部品やテンプレートの冒頭コメントもここに含める（コピー先では元の履歴を読めないため）。ただし、テストや lint で守れる規約は先にそちらへ移し、コメントは最後の砦にする
  - license ヘッダ
  - ツールが読む印: lint の抑制、`@ts-expect-error`、自動生成の印、repo の hook や検査が要求するコメント（例: fork の upstream 編集箇所の印）。lint の抑制と `@ts-expect-error` は例外なので、その行に理由・外してよい期限・承認した人を書く（pstack の `/correct` に倣った）。期限を書けない抑制は、ルール側を直すか外す
  - 復元できるものとみなす: 名前・型・条件式・分岐をドメイン語で読み下した文、誰が呼び、誰が渡し、どこで使うかという配線、型から読める値の意味（null・空配列・optional のときの意味）、テスト名で十分に表せている振る舞い
- **コードから復元できない大きな背景**: README などの利用者向け文書に置く。外部 schema 契約（DB field 一覧、API payload）、アーキテクチャ全体像、運用情報（認証の使い分け、env var、deploy 経路）のように「他チームに渡す情報」や「コードから復元できない外部運用」を対象とする。設計メモや release sign-off の記録は一時的なものなので置かない
- **ADR（最後の手段）**: 次のすべてを満たす判断だけは、その場で書かずにユーザーへ ADR として提案する。了承されたら `docs/adr/NNNN-slug.md` に 1〜3 文で記載する。書式と、判断が変わったときに旧 ADR を消す手順は `domain-modeling` の [ADR-FORMAT.md](https://github.com/mattpocock/skills) を参照する
  - 覆しにくく、文脈なしでは意外であり、実際にトレードオフがあった（`domain-modeling` の 3 条件）
  - 構造・型・lint・test で守れない
  - 1 つのコミット本文では足りない（複数の変更にまたがる、またはコードの外の制約）
- **ドメイン用語の定義**: `GLOSSARY.md`（glossary）に置く。コードのシンボル名から復元できない意味の境界や avoid リストはここに集約し、実装詳細は書かない。書式は `domain-modeling` の [GLOSSARY-FORMAT.md](https://github.com/mattpocock/skills) を参照する
- **一時的な合意や作業計画**: spec / ticket / 設計メモは一時的なものとする。扱いは「Temporary Design and Planning Docs」に従う

分類できない場合は、構造 → 型 → lint → test → コミット本文 → 文書（ADR は最後の手段）の順に検討する。

### 2. 変更の前に履歴と用語を読む

着手前に対象領域の `GLOSSARY.md` と `docs/adr/` を読み、テスト名・型名・関数名の語彙を用語集に合わせる。既存の ADR と矛盾する変更は提案しない。意外に見えるコードを変える前に、`principle-keep-why-in-history` の読み方で履歴を読む。

### 3. docs 作成依頼を受けたら用途を確認する

docs が必要な場合は作成する。ただし、次のいずれかに限定する。

- 初期導線や全体像
- 外部 API / DB / schema など、コードだけでは外部関係者が読み取れない契約
- 運用手順、障害対応（運用者向け文書として残してよい。release sign-off の記録は一時的なものとして、PR 本文か repo の外に置く）
- 重要な設計判断の背景（Workflow 1 の ADR の条件を満たすなら ADR を提案する）

「実装のたびに追従する振る舞い仕様」は docs に置かない。test / type / commit に移す。

### 4. 重なった正本を 1 つにする

レビューで次の状態を見つけたら、文書に書き足さず、正本をコード・テスト・型・コミット本文にまとめる。

- 文書とテストで、同じ振る舞いを二重に説明している
- 型や schema で守れる決まりを、文章だけで管理している
- 「消すな」のような制約を、コメントだけで守っている
- Workflow 1 の区分にないコメントが残っている。範囲が広ければ `no-comments`

文書やコメントを消す前に、コードから復元できない情報が移されていることを確かめる。

## 前提にしている skill

名前で呼ぶだけで、本文は写していない。入っていなければ入れる。

- `domain-modeling`・`grilling`・`grill-with-docs`・`to-spec`・`to-tickets`・`wayfinder`（[mattpocock/skills](https://github.com/mattpocock/skills)、MIT）: `npx skills@latest add mattpocock/skills --skill domain-modeling --skill grilling --skill grill-with-docs --skill to-spec --skill to-tickets --skill wayfinder`
- `correct`・`no-prose`（[cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack) の pstack、MIT）: `npx skills@latest add cursor/plugins --skill correct --skill no-prose`
- `no-docs`・`no-comments`（この repo）: `npx skills@latest add yasuguin/skills --skill no-docs --skill no-comments`
- `principle-keep-why-in-history`・`principle-single-source-of-truth`（この repo）: `npx skills@latest add yasuguin/skills --skill principle-keep-why-in-history --skill principle-single-source-of-truth`
