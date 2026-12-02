---
name: code-as-spec
description: "仕様書・spec docs を正本にせず、コード・テスト・型を正本にし、理由はコミット本文に置いてコメントを最小にして開発したいときに使う。SDD / spec-first を避け、小さな red-green-refactor と振る舞い重視(Gherkin は使わない)で仕様を保持する。spec docs の追従コストをなくしたい、テストを仕様にしたい、といった方針の相談も対象。既存コメントを減らす整理、issue / PR の内容をコミットへ残す判断にも使う。"
---

# code-as-spec

コード、テスト、型を正本として扱うための document skill。理由はコミット本文に置き、コメントは外部の事情だけに絞る。

## Positioning

- **普通の SDD ではない。** 仕様書を正本にして実装を追従させる運用はとらない。spec は一時的なものとして扱う（下の「Temporary Design and Planning Docs」）。
- **厳密には BDD ではない。** BDD のように振る舞いを重視するが、Gherkin、Given/When/Then、専用の feature file、ステークホルダー承認フローは必須としない。
- **TDD に近い。** 変更リスクのある実装では、期待する振る舞いを小さなテストで先に固定し、red-green-refactor で進める。
- **code-as-spec の運用形。** 生きている仕様は、実行されるテスト、コンパイルされる型、実際に読まれるコードに置く。

## Roles

媒体ごとに答える問いを分ける。問いが重ならなければ、同じ内容が二か所に書かれることもない。土台は t_wada の「コードには How、テストコードには What、コミットログには Why、コードコメントには Why not」（2017-09-05 のポスト）である。コメントの範囲は、[pstack](https://github.com/cursor/plugins/tree/main/pstack) の `no-comments`（MIT）に合わせて狭めている。

- **コード**: How。自分たちのコードの意外さは、名前・型・関数の抽出・構造で解消する
- **テスト**: What（public interface から観測できる振る舞い）と、守らせたい制約
- **型 / schema / lint**: 破れない制約（domain rule、入力制約、外部 contract）
- **コメント**: 自分たちでは変えられない外部の事情、公開 API の契約、ツールが読む印（範囲は Workflow 1）
- **コミットメッセージ**: Why / Why not。diff と一緒に固定されるため、古くならない
- **ADR**: 最後の手段。上のどれにも収まらない判断
- **GLOSSARY.md**: 語彙
- **issue / PR**: 作業中の議論・合意・レビューの場。remote にしか残らないため、remote を移行すると失われる。便利なので使うが、保管性は repo 内の媒体より低い

自分たちのコードの理由は、コメントではなくコミット本文に書く。コメントはコードとは別に古くなるが、読み手は正しいものとして読む。理由を知らずに変更して壊す危険は、2 段階で防ぐ。

1. 守らせたい意図は、構造・型・lint・test の順に、最も上の段階で止める。知らずに変更しても、書けないか red になる
2. 意外に見えるコードを変える前に、その関数の履歴の本文を読む（Workflow 2）

issue / PR にしかない Why は、remote が変わると消える。main に残るコミットの本文は、issue / PR を開かなくても読めるように書く（squash merge なら squash コミット、merge commit ならブランチ上の各コミット）。`Closes #12` や `Merge pull request #12` だけの本文は、Why が remote にしかない状態である。issue / PR 番号は補助の参照として添える。PR レビューで出た Why not は最も失われやすいため、テストに落とせるものはテストへ、残りはコミット本文へ移す。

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

- 振る舞いは、public interface 経由の test に落とし込む。
- domain rule、入力制約、永続化 schema、API contract は、型・schema・validator・contract test に落とし込む。許可値やデフォルトは既存の定数・型から導出し、二重定義しない。
- 守らせたい意図は構造・型・lint・test の順に落とし込み、落とし込めない理由と変更の経緯はコミット本文に書く。構造・型・lint・test で止められるようになったルールは、AGENTS.md・ADR・docs の文章から削除する。コメントは Workflow 1 のコメントの区分にだけ使う。
- すべての媒体を日本語で書く。対象はコメント、テスト名（`describe` / `it` の文字列）、コミットメッセージ、issue、PR、ADR、GLOSSARY.md とする。技術識別子・コード内シンボル・URL はそのまま残す。例外は、既存の英語コードベースとの整合、言語仕様上の識別子、ユーザーによる明示的な指定の 3 つとする。
- 仕様書を書く前に、その情報を test / type / commit のどこに置けるかを先に判断する。
- docs を作る場合も、正本ではなく、入口・索引・外部契約・利用者向け説明として書く。repo に残してよいのは、コード・テスト・型・Workflow 1 のコメント、`GLOSSARY.md`、ADR、README などの利用者向け文書だけとする。
- AI に読ませることを前提とした独立したドキュメントは増やさない（確率的に読み落とされるため）。AI に確実に伝えたい情報ほど、構造・型・lint・test に置く。

## Temporary Design and Planning Docs

spec・plan・ticket・設計メモ・調査メモ・進捗・migration log はすべて一時的なもので、正本ではない。手書きの設計 spec（`docs/specs/` など）や、`to-spec` / `to-tickets` / `wayfinder` が生成する spec・ticket・map（GitHub Issues）が該当する。1 セッションで終わる作業では plan ファイルを作らず、会話の中で整理してそのまま実装する。

- 調査メモや作業メモは最初から repo の外（OS の一時ディレクトリ）に置く。
- issue tracker 上の spec / ticket と PR は remote にしか残らない。閉じる前に、そこにしかない情報を repo 内の媒体へ移す。守らせたい制約は test / type へ、変更の Why は main に残るコミットの本文へ、用語は `GLOSSARY.md` へ移し、ADR の条件を満たす判断は ADR 提案へ回す。全文を転記するのは repo 内の手書き spec だけで、下の手順で転記してから `git rm` する。
- spec とコードがずれたら、コード、テスト、型を正とする。追従更新はしない。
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
- **守らせたい制約**（「消すな」「この順でないと壊れる」「文言を変えるな」）: 次の順に、最も上の段階で止める（[pstack](https://github.com/cursor/plugins/tree/main/pstack) の `/correct` の順）
  1. 構造: 状態の持ち主を 1 つにし、方法を 1 通りにする。誤った import や呼び出しが通らない形にする。手動で同期している一覧は 1 つの正本にする
  2. 型: 誤った状態を書けなくする
  3. lint・CI check: 型で止められないものを止める。エラーメッセージで、代わりに使うファイル・型・関数を示す
  4. test: 振る舞いが壊れた場合に red になる。テスト名で理由を示す
- **自分たちのコードの意外さ**: 名前・型・関数の抽出・構造によって、説明が不要な形にする
- **なぜその実装か / なぜ別のやり方をしないか / なぜ今この変更をしたか**: コミットメッセージの本文に置く。変更のきっかけ、以前の実装から変えた理由、見送った選択肢、障害由来の制約、自分たちで決めた数値（timeout・retry・batch サイズ）の根拠を書く。将来この関数を変更するエージェントが `git log -L` と `git log --grep=<関数名>` で読むため、関数名を入れ、diff を開かなくても分かる文章にする
- **コメント**: 次の 4 つだけとする。これがコメントの基準の正本であり、Workflow 4 と [references/comment-sweep.md](references/comment-sweep.md) の振り分けもこれに従う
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

### 2. 実装は小さな behavior slice で進める

着手前に対象領域の `GLOSSARY.md` と `docs/adr/` を読み、テスト名・型名・関数名の語彙を用語集に合わせる。既存 ADR と矛盾する変更は提案しない。

意外に見えるコード（一見足りない処理、根拠の書かれていない数値、不自然な順序）を変更する前に、その関数の変更履歴の本文を `git log -L :<関数名>:<file>` で読む。関数の外であれば、前後を含めた行範囲を `-L <開始>,<終了>:<file>` で読む。あわせて `git log --grep=<関数名>` で、その関数に触れずに理由を書いた commit（消した spec の全文、コメントを消した commit）も読む。`-L` が拾うのは範囲内を変更した commit だけで、宣言の直上のコメントを消した commit は `--grep` でしか拾えない。`git blame` ではどちらも拾わない。

新しい振る舞いは、ユーザー価値または外部から観測できる単位で区切る。

1. 期待する振る舞いを 1 つ選ぶ
2. 失敗する test を書く
3. 最小限の実装で通す
4. 重複や読みにくさを refactor する。意外さは名前と構造で解消する
5. 守らせたい理由は 2 のテストに含め、残りの理由と変更の経緯はコミットメッセージの本文に書く

実装詳細に依存した test ではなく、振る舞い、contract、回帰リスクを守る test を優先する。

### 3. docs 作成依頼を受けたら用途を確認する

docs が必要な場合は作成する。ただし、次のいずれかに限定する。

- 初期導線や全体像
- 外部 API / DB / schema など、コードだけでは外部関係者が読み取れない契約
- 運用手順、障害対応（運用者向け文書として残してよい。release sign-off の記録は一時的なものとして、PR 本文か repo の外に置く）
- 重要な設計判断の背景（Workflow 1 の ADR の条件を満たすなら ADR を提案する）

「実装のたびに追従する振る舞い仕様」は docs に置かない。test / type / commit に移す。

### 4. レビューと既存コメントの最適化で正本の重複を潰す

レビュー時と既存コメントの最適化時は、次の点を確認する。

- docs と test が同じ振る舞いを二重に正本化していないか
- Workflow 1 のコメントの区分の外にあるコメント（what の読み下し・配線・自分たちのコードの理由・変更の経緯）が残っていないか
- 「消すな」といった制約がコメントだけで守られていないか。test・型・lint に落とせるか
- 外部の事情のコメントやツールが読む印が削られていないか
- test が private implementation に寄りすぎていないか
- 型や schema で守れる rule を自然言語だけで管理していないか

重複がある場合は、docs に書き足すのではなく、正本を code / test / type / commit へ寄せる。

既存コメントを最適化するときは、編集する前に [references/comment-sweep.md](references/comment-sweep.md) を読む（コメントを 1 つずつ振り分ける区分、迷ったら消して理由をコミット本文へ移すこと、見落としやすい「修正する」の 4 つの型、既定の対象範囲と広い範囲の進め方、コメントだけのコミットにすること）。

## Non-Negotiables

上の節で示した規則のうち、破られやすいものだけを繰り返さずに挙げる。

- 外部の事情に関するコメントと、ツールが読む印は残す。自分たちのコードの理由は、コメントではなくテストまたはコミット本文に書く。
- spec・plan・ticket・設計メモ・調査メモ・進捗・migration log を repo に残さない。「古い作業メモとして無視してよい」「残してよい」は認めない。
- docs やコメントを削除する場合は、コードから復元できない情報が test / type / commit / 残すべき doc に移っていることを確認する。
- 方針の名称（BDD・TDD・code-as-spec のどれと呼ぶか）を尋ねられた場合は、[references/naming.md](references/naming.md) を読む。BDD と呼ぶ場合でも、Gherkin や feature file を必要条件にしない。

## Output Style

ユーザーには、次を短く返す。

- 今回の情報は `test` / `type` / `commit` / `comment`（外部の事情） / `adr`（提案） / `glossary` / `doc`（利用者向け） のどこへ置くべきか
- spec docs を避ける理由
- spec / ticket / 作業メモを使う場合は、それが一時物であり正本ではないこと
- 必要なら TDD で最初に固定する behavior
- docs を残す場合は、その docs が正本ではなく何のための入口か

## 前提にしている skill

名前で呼ぶだけで、本文は写していない。入っていなければ入れる。

- `domain-modeling`・`grilling`・`grill-with-docs`・`to-spec`・`to-tickets`・`wayfinder`（[mattpocock/skills](https://github.com/mattpocock/skills)、MIT）: `npx skills@latest add mattpocock/skills --skill domain-modeling --skill grilling --skill grill-with-docs --skill to-spec --skill to-tickets --skill wayfinder`

## 関係する skill

- [[domain-modeling]]: `GLOSSARY.md` と ADR の書式と、設計中に用語・判断を inline で書く規律の正本。
- [[grilling]]: 要件の詰めをラウンド形式の質問で進める。視覚の質問は [[grill-visual]]。人間の入口 `/grill-with-docs` は grilling + domain-modeling + grill-visual。
- [[to-spec]] / [[to-tickets]] / [[wayfinder]]: 複数セッションにまたがる作業の spec・ticket・map を出す。どれも一時物。1 セッションで終わる作業は plan ファイルを作らず、会話の中で整理してそのまま実装する。
