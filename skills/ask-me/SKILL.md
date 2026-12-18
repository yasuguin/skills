---
name: ask-me
description: エージェントが聞きたいことを長い文章にまとめて返してきたとき、その問いを 1 論点 1 問の質問カード（AskUserQuestion）に分け直させ、ユーザーが選ぶだけで答えられるようにする。明示的に呼ばれたときだけ使う。
disable-model-invocation: true
---

# ask-me

目的は、ユーザーの認知負荷を下げること。聞きたいことを文章で並べられると、ユーザーは全部を読み、どの問いに何を答えるかを自分で組み立てることになる。それを、1 つずつ選ぶだけで答えられる質問カードに分け直す。新しい問いを増やす skill ではない（計画を問い詰めるなら `grilling`）。

1. 直前の自分の応答（無ければ続けて書かれた依頼）から、ユーザーに答えてもらう必要がある問いを全部拾う。
2. `principle-ask-only-decisions` に従い、調べれば分かる事実を外して判断だけを残し、選択肢と推奨を絞り、聞く順番を決める。
3. 1 論点を 1 問にして `AskUserQuestion` で出す。推奨の選択肢を先頭に置いて label の末尾に `(Recommended)` を付け、理由は description に 1 文で書く。1 回に出すのは 4 問まで。
4. 答えを受けたら、決まったことを短くまとめて作業に戻る。この依頼の間は、新しく出た問いも同じ形で出す。

`AskUserQuestion` が無い環境では、番号付きの選択肢で 1 問ずつ出し、推奨に `(推奨)` を付けて応答を終える。

## 前提にしている skill

名前で呼ぶだけで、本文は写していない。入っていなければ入れる。

- `principle-ask-only-decisions`（この repo）: `npx skills@latest add yasuguin/skills --skill principle-ask-only-decisions`
- `grilling`（[mattpocock/skills](https://github.com/mattpocock/skills)、MIT）: `npx skills@latest add mattpocock/skills --skill grilling`
