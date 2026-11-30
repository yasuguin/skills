---
name: output-style-doctor
description: 診断した日本語の好みで、スキル・AGENTS.md・docs・記事を Gemini で直す。「好みに合わせて直して」で使う。再診断は output-style-shindan。
---

# output-style-doctor

output-style-shindan が作ったスキル。好みの正本は shindan の references にあり、この skill の `references/` はそこから写した生成物なので、手で直さない（次に shindan を回すと上書きされる）。好みを変えたいときは shindan で診断し直す。

- `references/preferences.md`: 今の好み。項目ごとに、根拠の診断とニュアンスのメモがある。書き直しには毎回これを渡す。
- `references/diagnoses/`: 診断 1 回ごとの記録。好みの解釈に迷ったときだけ読む。

質問はすべて AskUserQuestion で出す。AskUserQuestion が無いハーネスでは、Codex なら `request_user_input`（1 回 3 問まで。Default モードでは feature `default_mode_request_user_input` を有効にしないと使えない）で、それも無ければ文章で聞く。

## 1. 直す文書を決める

依頼で名指しされた文書を直す。無ければ AskUserQuestion で聞く。設定管理の道具が配備するファイルは、配備元の source を直す。

文書ごとに、良し悪しを測るものが違うので、頼み方を分ける。

- **人が読む文書**（docs・README・記事）: 文書そのものを好みに寄せる。頼み方は `prompts/human-doc.md`。
- **エージェント向けの指示書**（SKILL.md・AGENTS.md・CLAUDE.md）: 指示書の文章は整えない。その指示書から出てくる成果物（報告・説明・記事・commit メッセージなど）が好みに沿うように、書き方の指示を足す・直す。頼み方は `prompts/agent-doc.md`。指示書の文章だけを整えても成果物は変わらなかった（2026-11-30 の診断で 10 問中 3 対 5）。

## 2. Gemini で書き直す

書き直しは output-style-shindan のスクリプトを使う。Gemini の CLI の選び方（本家の `gemini-api` を優先し、無ければ `gmn`）と、意味のずれの検出はそちらにある。

```sh
S=~/.claude/skills/output-style-shindan/scripts/shindan.py  # shindan を置いたディレクトリ
D=~/.claude/skills/output-style-doctor  # この skill を置いたディレクトリ
W=$(mktemp -d)/doctor
uv run --script $S rewrite --target <文書> --dir $W --prompt-file $D/prompts/<human-doc か agent-doc>.md --extra-file $D/references/preferences.md
```

`要確認` の行と `git diff --no-index --word-diff $W/before.md $W/after.md` で、意味が変わった箇所を確かめる。規則の条件・強さ・事実の記述が変わった箇所と、好みに書いていない変更は元に戻してから、`$W/after.md` を文書へ書く。

## 3. 反映して commit する

直した文書は全部書き換えて commit する。戻せる操作なので、文書ごとに承認は取らない（ユーザー決定）。気に入らなければ git で戻す。配備元の source を直したら配備し直し、repo の決まりに従って commit・push する。

## 4. 最後に再診断へ誘導する

報告の最後に、次の 1 文を必ず添える。

> 直した結果が好みに合わなければ、output-style-shindan で好みを診断し直してください。エージェント向けの指示書なら、直す前と後の成果物をブラインドテストで比べられます。
