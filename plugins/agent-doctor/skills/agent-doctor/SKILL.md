---
name: agent-doctor
description: AI エージェント（Claude Code・Codex）の開発環境を、強制とのずれ・速度・コストの面から診断し、症状を生んでいるルールの場所まで辿って直す。強制の診断は、決まりを settings.json・hook・agent 定義・Codex の rules・profile のどれに置くかを決め、書いてあることと実際の強制のずれを直す。速度の診断は会話ログの時刻と hook の実測で遅い原因（モデル応答・コンテキスト肥大・テスト・hook・ガードの拒否・委譲・質問の往復）を特定する。コストの診断は利用を API の定価に換算し、押し上げている内訳（サブエージェントの型・project・セッション・キャッシュ読み）から原因のルールを探す。「この決まりは hook と permissions のどちらに置く」「書いてあるのに止まらない」「なぜ遅いか診断して」「API 料金に換算して」「コストが高い原因を見て」「無駄な読み込みをしている skill や指示を直して」のような依頼で使う。承認された項目だけ直す。指示文の棚卸しと圧縮は no-prose。
disable-model-invocation: true
---

# agent-doctor

AI エージェントの開発環境を診断する。症状ではなく、それを生んでいるルールの場所
（`ファイル:行`）まで辿って直す。ルールを直さないと同じ問題が再発するため。

つまずきやすい点は [references/gotchas.md](references/gotchas.md) にある。診断を始める前に一度読む。

## 面

依頼の言葉から面を選ぶ。手がかりが無ければルールの最適化から始める。速度やコストの診断で
見つかった原因も、多くはルールの置き場所の問題に行き着く。

- **ルールの最適化**: 文章の決まりを機械へ移す・減らす棚卸しは `no-prose`、繰り返すミスを起こせなくするのは `kaizen` を入口にする。
  ここでは、hook・permissions・Codex rules のどれに置くかと、書いてあることと実際の強制とのずれを扱う。`references/rule-placement.md`。
- **速度の診断**: 開発が遅い、どこで時間を使っているか知りたい。手順は `references/speed.md`。
- **コストの診断**: API の定価に換算したい、料金を押し上げている原因を知りたい。手順は `references/cost.md`。
- **読み込みの無駄**: skill のスクリプトや指示文が、worktree や `node_modules` など不要なものを読み込み、出力を膨らませている。手順は `references/reads.md`。

面を足すときは、ここに 1 行と `references/<面>.md` を足し、下の共通の流れに乗せる。

## 共通の流れ

1. 面の手順で棚卸し・集計・実測をする。数字や「強制済み」の判断は、生の根拠（ログ・grep・実測）で
   1〜2 件確かめてから原因と言う。
2. 原因ごとに、誘発しているルールの場所を `ファイル:行` で示す。instruction file・skill・hook・settings の
   正本（配備先ではなく編集する元）を grep する。
3. 次の形で報告し、どれを直すかをユーザーに聞く。互いに影響しない選択は 1 回にまとめて聞いてよい。
   面ごとの手順が、先頭に置く内訳（時間・金額・分類）を決める。

   ```markdown
   ## 原因（効いている順）
   ### 1. <原因>
   - 根拠: <数値・grep の結果>
   - 誘発しているルール: <ファイル:行>
   - 直し方の案: <案>（守りが弱くなるか・トレードオフ）
   ```

4. 承認された項目だけ直す。hook・script の振る舞いを変えるなら失敗するテストを先に書く。
   prose のルールを直すなら、置き場所は `references/rule-placement.md` で決める。
   方針の判断（守りの強さ、委譲の範囲、質問の粒度）はユーザーに聞いてから直す。
5. 直したら、面の手順の集計・実測を回し直して効果を数字で示す。

## 前提にしている skill

名前で呼ぶだけで、本文は写していない。入っていなければ入れる。

- `grilling`（[mattpocock/skills](https://github.com/mattpocock/skills)、MIT）: `npx skills@latest add mattpocock/skills --skill grilling`
- `writing-for-agents`（[mattpocock/skills](https://github.com/mattpocock/skills)、MIT）: `npx skills@latest add mattpocock/skills --skill writing-for-agents`
- `no-prose`（[cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack) の pstack、MIT）: `npx skills@latest add cursor/plugins --skill no-prose`
- `kaizen`（この repo）: `npx skills@latest add yasuguin/skills --skill kaizen`
