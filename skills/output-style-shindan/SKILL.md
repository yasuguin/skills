---
name: output-style-shindan
description: Gemini で書き直した AGENTS.md・スキル・docs が本当に好みかを、書き直し前後の返事のブラインドテストで診断し、好みを溜めて output-style や output-style-doctor に反映する。「私の好みを診断して」「ブラインドテストして」で使う。
---

# output-style-shindan

Gemini で文書を書き直すと「よくなった気がする」で終わりやすい。この skill は、書き直す前と後の文書をそれぞれ指示書にしてサブエージェントに同じお題に答えさせ、左右を伏せた返事をユーザーに選んでもらうことで、好みに近づいたかを確かめる。

好みの判定はユーザー本人に任せる。2026-11-30 の試行では、Gemini Carbon による判定はユーザーと 3 組中 2 組しか一致せず、ユーザーが「同じくらい」と判断した組にも差をつけた。

質問はすべて AskUserQuestion で行う。AskUserQuestion がないハーネスでは、Codex なら `request_user_input`（1 回 3 問まで。Default モードでは feature `default_mode_request_user_input` を有効にしないと使えない）を使い、それもなければ文章で聞く。

ツールは `scripts/shindan.py`（`uv run --script`。サブコマンドは `--help`）を使う。作業場所は一時ディレクトリにする。

```sh
S=~/.claude/skills/output-style-shindan/scripts/shindan.py  # この skill を置いたディレクトリ
W=$(mktemp -d)/shindan
```

## 1. 何を診断するか聞く

AskUserQuestion で対象を聞く。選択肢は、全体の指示書（`~/.claude/CLAUDE.md` など）、repo の `CLAUDE.md`・`AGENTS.md`、スキル（`SKILL.md`）、作成中の docs とする。

次に、お題を 5 問決める。お題は、その文書を指示書にしたエージェントが答える依頼にする。

- `AGENTS.md`・`CLAUDE.md`: 完了報告、説明、commit メッセージ、相談への返事、設計の判断といった普段の依頼
- スキル: そのスキルが呼ばれる依頼
- docs: その docs で答えられる質問

`~/.claude/projects/` の会話記録にあるユーザーの実際の依頼を使うと、普段の使い方に近くなる。機密情報や社外に出せない固有名詞を含む依頼は使わない（お題は Vertex AI・Gemini API へ送るため）。1 行 1 問で `$W/tasks-1.txt` に書く。

## 2. 書き直して、5 問のブラインドテストをする

呼び出す前に AskUserQuestion で承認を取る。提示するのは次の 4 つである。

- 対象
- 書き直しに使うモデル（既定は `gemini-4-neon`）。返事はこのハーネスのサブエージェントが作成する
- お題 5 問
- 呼び出し回数（Gemini 1 回、サブエージェントは 1 問につき 2 本）

Gemini は本家の `gemini-api`（google-gemini/gemini-api-cli）が入っていればそれを使い、なければ `gmn` を使う（`gmn-cli` skill）。

- `gemini-api` は `GEMINI_API_KEY` を使う。キーはユーザーが作成する。
- `gmn` は Gemini API と Vertex AI のどちらでも呼べる。backend は gmn の解決順（フラグ・環境変数・`~/.config/gmn/config.yaml`）に任せる。`gmn whoami` で backend と project を確かめる。
- どちらもないときは、承認を取ってから `mise use -g "github:yasuguin/gmn-cli[version_prefix=gmn-v]"`（または [Release](https://github.com/yasuguin/gmn-cli/releases) のバイナリ）で `gmn` を導入する。

```sh
uv run --script $S rewrite --target <対象> --dir $W
uv run --script $S answers --dir $W --tasks $W/tasks-1.txt --round 1
```

`answers` は、問ごとに Before 用と After 用の依頼文を `round-<回>/prompts/p01.md`、`p02.md`… に書き出す。並び順は混ぜてあり、ファイル名にも中身にも、どちらが書き直し後かは含まれない。対応表は `prompt-map.tsv` にある。

依頼文 1 本ごとに、新しいサブエージェントへ「`<依頼文のパス>` を読んで従い、返事の本文を `<同じ名前>.answer.md` に保存する。返すのは『保存しました』の一言だけ」と依頼する。Claude Code なら Agent tool の fresh な agent（`fork` は使わない）、Codex などならそのハーネスのサブエージェントを使う。依頼文の中身を自分で写して渡さない（1 本数 KB あり、主エージェントの文脈を消費するため）。主エージェントが自分で答えを書かないのは、現在の指示を読み込み済みで、どちらが書き直し後かも知っており、返事が偏るためである。

サブエージェントにも、ハーネスが自動で読み込む指示（Claude Code の `~/.claude/CLAUDE.md` など）は適用される。依頼文で指示書を優先させているが、対象が、その自動で読み込まれる文書そのもの（`~/.claude/CLAUDE.md` など）だと、Before 側が少し有利になる。報告時にこの条件を添える。

返事がそろったら、ページを作成して開く。`page` が `pNN.answer.md` を対応表をもとに `q<番号>-<side>.md` に戻し、不足する返事があれば処理を止める。

```sh
uv run --script $S page --dir $W --round 1 && open $W/round-1/blind.html  # Linux は xdg-open
```

`rewrite` が出力する `要確認`（消えたコード・見出し・数値、frontmatter の変化、長さの変化）と、`git diff --no-index --word-diff $W/before.md $W/after.md` で意味の変化を確かめる。2026-11-30 の試行では、2 文が 1 文にまとめられて条件の掛かり方が変わり、事実の記述が指示に変わっていた。意味の変化はテストの後、4 で採用するかを決める材料として提示する。

ユーザーには「好みで左・同じくらい・右を選び、理由があれば一言添える。終わったら『結果をコピー』で貼り付ける」とだけ伝える。どちらが書き直し後かは伝えない。

## 3. 分かった好みを報告し、続けるか聞く

貼り付けられた結果を `uv run --script $S tally --dir $W --round <回>` の stdin に渡す。この回と通算の集計が出力される。

決着がついた問は、`$W/round-<回>/q<番号>-before.md` と `-after.md` を読み比べ、選ばれた側の特徴を言葉にする（「箇条書きでも冒頭は散文」「専門用語を崩さない」など）。ユーザーのコメントは数より重視する。好みは、何問中何問で選ばれたかを添えて報告する。

続けるかどうかは AskUserQuestion で聞く。選択肢は「さらに 5 問」「さらに 10 問」「さらに 15 問」「ここで終了」とする。続けるときは、前の回と重ならない新しいお題で `tasks-<回>.txt` を作成し、`answers`・サブエージェント・`page`・`tally` を次の回の番号で実行する。

## 4. 好みを確定し、どうするか聞く

確定した好みを報告し、AskUserQuestion（複数選択）で出口を選んでもらう。

- **書き直しを採用する**: `after.md` の意味の変化を修正してから対象へ書き込む。
- **元のままにする**: `after.md` を破棄する。すでに対象へ書き込んでいたら、git で元に戻す（手で書き直さない）。
- **好みを足して書き直し直す**: `rewrite --extra-file <記録の置き場>/preferences.md` で作り直して 2 へ戻る。
- **output-style に反映する**: 後述の「output-style の書き方」に従う。
- **output-style-doctor を作る・更新する**: 好みに合わせて文書を直す skill を作成する（2 回目からは更新する）。後述の「output-style-doctor」に従う。

Git の repo の文書は、repo の決まりに従って commit・push する。

## 5. 好みと診断を記録する

出口に関係なく、毎回記録する。好みと診断の記録の正本(以下「記録の置き場」)は、この skill の `references/` にある。環境変数 `OUTPUT_STYLE_SHINDAN_DIR` が設定されていれば、その場所を使う(配備した写しに書き込むと再配備で消える環境では、正本の場所を指す)。

- `<記録の置き場>/diagnoses/YYYY-MM-DD-<対象>.md` を 1 つ追加する。対象・書き直しの条件・お題・回ごとの結果・自由回答（原文のまま）・選んだ出口を記載する。
- `<記録の置き場>/preferences.md` を更新する（なければ作成する。冒頭に「output-style-shindan で診断した好みの正本」と記載する）。項目ごとに、好み・ニュアンス（自由回答の言葉）・根拠の記録名を記載する。結果が割れたものは「まだ決まっていないこと」に置く。好みが変わったら古い項目を書き換え、根拠に新しい記録を追加する。
- output-style-doctor があれば、`uv run --script $S sync-doctor --skills-dir <doctor を置いた skill のディレクトリ>` で doctor の references を作り直す。
- ユーザーが人間向けのノートを使っていれば、そこにも記録を残す。

## 前提にしている skill

名前で呼び出すだけで、本文は写していない。入っていなければ導入する。

- `skill-creator`（[anthropics/skills](https://github.com/anthropics/skills)、Apache-2.0）: `npx skills@latest add anthropics/skills --skill skill-creator`。output-style-doctor を作成するときの frontmatter の書き方に使う。
- `gmn-cli`（[yasuguin/gmn-cli](https://github.com/yasuguin/gmn-cli)）: 本家の `gemini-api` がないときに Gemini を呼び出す CLI の使い方。

## output-style-doctor

好みに基づいて、スキル・AGENTS.md・CLAUDE.md・docs・README・記事を Gemini で直す skill である。テンプレートは `assets/doctor-template/` にあり、作成するときは skill-creator の決まり（frontmatter の `name`・`description` の書き方）に沿ってテンプレートを使う。eval は実行しない。効果は shindan で確かめる。

```sh
uv run --script $S sync-doctor --skills-dir ~/.claude/skills  # skill を置くディレクトリ
```

- doctor がなければテンプレートから作成し、`references/` に preferences.md と diagnoses/ を写す。
- doctor の `references/` は生成物であり、手で直さない。shindan のたびに作り直す。doctor の SKILL.md は、すでにあれば上書きしない。テンプレートの変更を反映したいときは、doctor の SKILL.md を削除してから実行する。

## output-style の書き方

配置場所は `~/.claude/output-styles/<名前>.md` で、settings の `"outputStyle": "<名前>"` で既定にする。反映は Claude Code の次回起動時からとなる。

- frontmatter は `name`・`description`・`keep-coding-instructions: true` にする（false だと Claude Code の開発向けの指示が外れる）。
- 本文は文の書き方の指示だけにする。報告の組み立て（未決事項を先に置く、など）は全体の指示書に任せ、ここには書かない。
- 指示は「〜する」の形で書く。決まり文句のように肯定形で表現できないものだけ、具体的な書き方と組にして禁じる。
- 本文は `<記録の置き場>/preferences.md` の「好み」の行から作成する。ニュアンスと根拠は書かない。毎回読み込まれる量を増やさないためである。
