---
name: principle-keep-why-in-history
description: "コミット本文を書くとき、意外に見えるコードを変える前に読む原則。なぜその実装かは、コメントや文書ではなくコミット本文に残し、変更の前に履歴から読む。"
---

# 理由は履歴に残す

なぜその実装にしたか、なぜ別のやり方にしないか、なぜ今変えたかは、コミット本文に書く。本文は diff と一緒に固定されるため、コードとずれない。コメントはコードとは別に古くなるのに、読み手は正しいものとして読んでしまう。

- **書く**: 変更のきっかけ、前の実装から変えた理由、見送った案、障害から生じた制約、自分たちで決めた数値の根拠を書く。関数名を入れ、diff を開かなくても分かる文にする。
- **読む**: 一見すると足りない処理、根拠のない数値、不自然な順序を変える前に、`git log -L :<関数名>:<file>` と `git log --grep=<関数名>` で本文を読む。関数の外は `-L <開始>,<終了>:<file>` で読む。`-L` は範囲内を変えた commit しか拾わないため、消されたコメントや spec の理由は `--grep` で探す。`git blame` ではどちらも拾えない。
- **移す**: issue や PR にしかない理由は、remote が変わると消える。main に残る commit の本文に書き写し、番号は補助として添える。squash merge なら squash の commit に、merge commit ならブランチ上の各 commit に書く。PR のレビューで決まった「別のやり方にしない理由」は特に失われやすいため、テストに落とせるものはテストへ、残りは本文へ移す。

本文に書いただけの制約は守られない。守らせたいことは `principle-encode-lessons-in-structure` で構造・型・lint・test に落とし込む。

見分け方: この関数に初めて触る人が、本文だけで「元に戻してはいけない理由」を説明できるか。

## 前提にしている skill

- `principle-encode-lessons-in-structure`（[cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack) の pstack、MIT）: `npx skills@latest add cursor/plugins --skill principle-encode-lessons-in-structure`
