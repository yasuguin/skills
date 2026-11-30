---
name: output-style-shindan
description: Gemini で書き直した AGENTS.md・スキル・docs が本当に好みかを、書き直し前後の返事のブラインドテストで診断し、好みを溜めて output-style や output-style-doctor に反映する。「私の好みを診断して」「ブラインドテストして」で使う。
---

# output-style-shindan

Gemini で文書を書き直すと「よくなった気がする」で終わりやすい。この skill は、書き直す前と後の文書をそれぞれ指示書にしてサブエージェントに同じお題へ答えさせ、左右を伏せた返事をユーザーに選んでもらい、好みに近づいたかを確かめる。

好みの判定はユーザー本人に任せる。2026-11-30 の試行では、Gemini Carbon による判定はユーザーと 3 組中 2 組しか一致せず、ユーザーが「同じくらい」と見た組にも差をつけた。

質問はすべて AskUserQuestion で出す。AskUserQuestion が無いハーネスでは、Codex なら `request_user_input`（1 回 3 問まで。Default モードでは feature `default_mode_request_user_input` を有効にしないと使えない）で、それも無ければ文章で聞く。

道具は `scripts/shindan.py`（`uv run --script`。サブコマンドは `--help`）。作業場所は一時ディレクトリにする。

```sh
S=~/.claude/skills/output-style-shindan/scripts/shindan.py  # この skill を置いたディレクトリ
W=$(mktemp -d)/shindan
```

## 1. 何を診断するか聞く

AskUserQuestion で対象を聞く。選択肢は、全体の指示書（`~/.claude/CLAUDE.md` など）、repo の `CLAUDE.md`・`AGENTS.md`、スキル（`SKILL.md`）、書いている docs。

次に、お題を 5 問決める。お題は、その文書を指示書にしたエージェントが答える依頼にする。

- `AGENTS.md`・`CLAUDE.md`: 完了報告、説明、commit メッセージ、相談への返事、設計の判断のような普段の依頼
- スキル: そのスキルが呼ばれる依頼
- docs: その docs で答えられる質問

`~/.claude/projects/` の会話記録にあるユーザーの実際の依頼を使うと、普段の使い方に近くなる。秘密や社外に出せない固有名を含む依頼は使わない（お題は Vertex AI・Gemini API へ送る）。1 行 1 問で `$W/tasks-1.txt` に書く。

## 2. 書き直して、5 問のブラインドテストをする

呼び出す前に AskUserQuestion で承認を取る。示すのは次の 4 つ。

- 対象
- 書き直すモデル（既定 `gemini-4-neon`）。返事はこのハーネスのサブエージェントが作る
- お題 5 問
- 呼び出し回数（Gemini 1 回、サブエージェントは 1 問につき 2 本）

Gemini は本家の `gemini-api`（google-gemini/gemini-api-cli）が入っていればそれを使い、無ければ `gmn` を使う（`gmn-cli` skill）。

- `gemini-api` は `GEMINI_API_KEY` を使う。キーはユーザーが作る。
- `gmn` は Gemini API と Vertex AI のどちらでも呼べる。backend は gmn の解決順（フラグ・環境変数・`~/.config/gmn/config.yaml`）に任せる。`gmn whoami` で backend と project を確かめる。
- どちらも無いときは、承認を取ってから `mise use -g "github:yasuguin/gmn-cli[version_prefix=gmn-v]"`（または [Release](https://github.com/yasuguin/gmn-cli/releases) のバイナリ）で `gmn` を入れる。

```sh
uv run --script $S rewrite --target <対象> --dir $W
uv run --script $S answers --dir $W --tasks $W/tasks-1.txt --round 1
```

`answers` は、問ごとに Before 用と After 用の依頼文を `round-<回>/prompts/p01.md`、`p02.md`… に書き出す。並びは混ぜてあり、ファイル名にも中身にも、どちらが書き直し後かは出ない。対応表は `prompt-map.tsv` にある。

依頼文 1 本ごとに、新しいサブエージェントへ「`<依頼文のパス>` を読んで従い、返事の本文を `<同じ名前>.answer.md` に保存する。返すのは『保存しました』の一言だけ」と頼む。Claude Code なら Agent tool の fresh な agent（`fork` は使わない）、Codex などならそのハーネスのサブエージェントを使う。依頼文の中身を自分で写して渡さない（1 本数 KB あり、主の文脈を使う）。主エージェントが自分で答えを書かないのは、今の指示を読み込み済みで、どちらが書き直し後かも知っていて、返事が偏るため。

サブエージェントにも、ハーネスが自動で読み込む指示（Claude Code の `~/.claude/CLAUDE.md` など）は入る。依頼文で指示書を優先させているが、対象がその自動で読まれる文書そのもの（`~/.claude/CLAUDE.md` など）だと、Before 側が少し有利になる。報告でこの条件を添える。

返事がそろったら、ページを作って開く。`page` が `pNN.answer.md` を対応表で `q<番号>-<side>.md` に戻し、足りない返事があれば止まる。

```sh
uv run --script $S page --dir $W --round 1 && open $W/round-1/blind.html  # Linux は xdg-open
```

`rewrite` が出す `要確認`（消えたコード・見出し・数値、frontmatter の変化、長さの変化）と、`git diff --no-index --word-diff $W/before.md $W/after.md` で意味の変化を確かめる。2026-11-30 の試行では、2 文が 1 文にまとめられて条件の掛かり方が変わり、事実の記述が指示に変わっていた。意味の変化はテストの後、4 で採用するかを決める材料として示す。

ユーザーには「好みで左・同じくらい・右を選び、理由があれば一言。終わったら『結果をコピー』で貼る」とだけ伝える。どちらが書き直し後かは言わない。

## 3. 分かった好みを報告し、続けるか聞く

貼られた結果を `uv run --script $S tally --dir $W --round <回>` の stdin に渡す。この回と通算の集計が出る。

決着がついた問は、`$W/round-<回>/q<番号>-before.md` と `-after.md` を読み比べ、選ばれた側の特徴を言葉にする（「箇条書きでも冒頭は散文」「専門用語を崩さない」など）。ユーザーのコメントは数より重く扱う。好みは、何問中何問で選ばれたかを添えて報告する。

続けるかは AskUserQuestion で聞く。選択肢は「さらに 5 問」「さらに 10 問」「さらに 15 問」「ここで終了」。続けるときは、前の回と重ならない新しいお題で `tasks-<回>.txt` を書き、`answers`・サブエージェント・`page`・`tally` を次の回の番号で回す。

## 4. 好みを確定し、どうするか聞く

確定した好みを報告し、AskUserQuestion（複数選択）で出口を選んでもらう。

- **書き直しを採用する**: `after.md` の意味の変化を直してから対象へ書く。
- **元のままにする**: `after.md` を捨てる。すでに対象へ書いていたら、git で戻す（手で書き直さない）。
- **好みを足して書き直し直す**: `rewrite --extra-file references/preferences.md` で作り直して 2 へ戻る。
- **output-style に反映する**: 下の「output-style の書き方」に従う。
- **output-style-doctor を作る・更新する**: 好みで文書を直す skill を作る（2 回目からは更新する）。下の「output-style-doctor」に従う。

Git の repo の文書は、repo の決まりに従って commit・push する。

## 5. 好みと診断を記録する

出口に関係なく、毎回記録する。好みと診断の記録の正本は、この skill の `references/` にある。

- `references/diagnoses/YYYY-MM-DD-<対象>.md` を 1 つ足す。対象・書き直しの条件・お題・回ごとの結果・自由回答（原文のまま）・選んだ出口を書く。
- `references/preferences.md` を更新する（無ければ作る。冒頭に「output-style-shindan で診断した好みの正本」と書く）。項目ごとに、好み・ニュアンス（自由回答の言葉）・根拠の記録名を書く。割れたものは「まだ決まっていないこと」に置く。好みが変わったら古い項目を書き換え、根拠に新しい記録を足す。
- output-style-doctor があれば、`uv run --script $S sync-doctor --skills-dir <doctor を置いた skill のディレクトリ>` で doctor の references を作り直す。
- ユーザーが人間向けのノートを使っていれば、そこにも残す。

## 前提にしている skill

名前で呼ぶだけで、本文は写していない。入っていなければ入れる。

- `skill-creator`（[anthropics/skills](https://github.com/anthropics/skills)、Apache-2.0）: `npx skills@latest add anthropics/skills --skill skill-creator`。output-style-doctor を作るときの frontmatter の書き方に使う。
- `gmn-cli`（[yasuguin/gmn-cli](https://github.com/yasuguin/gmn-cli)）: 本家の `gemini-api` が無いときに Gemini を呼ぶ CLI の使い方。

## output-style-doctor

好みを使って、スキル・AGENTS.md・CLAUDE.md・docs・README・記事を Gemini で直す skill。テンプレは `assets/doctor-template/` にあり、作るときは skill-creator の決まり（frontmatter の `name`・`description` の書き方）に沿ってテンプレを使う。eval は回さない。効き目は shindan で確かめる。

```sh
uv run --script $S sync-doctor --skills-dir ~/.claude/skills  # skill を置くディレクトリ
```

- doctor が無ければテンプレから作り、`references/` に preferences.md と diagnoses/ を写す。
- doctor の `references/` は生成物で、手で直さない。shindan のたびに作り直す。doctor の SKILL.md は、すでにあれば上書きしない。テンプレの変更を入れたいときは、doctor の SKILL.md を消してから回す。

## output-style の書き方

置き場所は `~/.claude/output-styles/<名前>.md` で、settings の `"outputStyle": "<名前>"` で既定にする。反映は Claude Code の次の起動から。

- frontmatter は `name`・`description`・`keep-coding-instructions: true` にする（false だと Claude Code の開発向けの指示が外れる）。
- 本文は文の書き方の指示だけにする。報告の組み立て（未決事項を先に置く、など）は全体の指示書に任せ、ここには書かない。
- 指示は「〜する」の形で書く。決まり文句のように肯定形で言えないものだけ、具体的な書き方と組にして禁じる。
- 本文は `references/preferences.md` の「好み」の行から作る。ニュアンスと根拠は書かない。毎回読み込まれる量を増やさないため。
