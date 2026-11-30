# 出口: output-style-doctor と output-style

SKILL.md の 4 で「output-style-doctor を作る・更新する」か「output-style に反映する」が選ばれたときに読む。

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
