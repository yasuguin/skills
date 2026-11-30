# eval の形式の選び方

SKILL.md の Workflow 4 で eval を足すときに読む。

- eval の形式は目的で選ぶ。2 つの形式は互換ではないが、併存してよい
  - skill を作る・大きく作り直すときに、出力を人が見比べて良し悪しを決めるなら `evals/evals.json`(`skill-creator` の形式とループ)
  - 直した振る舞いが戻らないかを機械の判定で繰り返し確かめたいなら、公式の形式の `evals/<case>/prompt.md` + `graders/*.md`(`claude plugin eval`)。
    振る舞いを直すときは、直す前に落ちる case を先に足すと、直した効果を示せる
  - 既存の `evals.json` を公式の形式へ一括で移さない。公式の形式の置き場所の設定は `experimental` の下にあり仕様が動きうるので、公式の形式を足すのは回帰を見張りたい skill に限る
  - 文言だけの修正では、どちらの eval も足さない
  - 根拠: 公式ドキュメントは移行を求めておらず、互換性が無いとだけ書いている(https://code.claude.com/docs/en/plugin-evals.md)
