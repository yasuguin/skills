# skills

[English](README.md) | 日本語

[![skills.sh](https://skills.sh/b/yasuguin/skills)](https://skills.sh/yasuguin/skills)

AI エージェント（主に Claude Code）と毎日開発するなかで育てた skill です。どれも、困ったことを 1 つずつ機械で解決してきた結果を、ほかの人の環境でも動く形にしたものです。

skill の本文は日本語で書いています。

## Install

```bash
npx skills@latest add yasuguin/skills
```

1 つだけ入れるときは `--skill` で選べます。

```bash
npx skills@latest add yasuguin/skills --skill grill-visual
```

## Skills

- **[agent-doctor](skills/agent-doctor)**: AI エージェント（Claude Code・Codex）の開発環境を 3 つの面から診断し、問題を生んでいるルールの場所まで辿って、承認したものだけ直します。強制の診断は、決まりを settings・hook・agent 定義・Codex の rules と profile のどれに置くかを決め、書いてあることと実際の強制のずれを直します。速度の診断は、会話ログと hook の実測から開発が遅い原因を見つけます。コストの診断は、利用を API の定価に換算し、料金を押し上げているもの（サブエージェントの型・project・セッション・キャッシュ読み）を見つけます。Python（`uv`）が要ります。週 1 回の自動集計まで欲しいときは、skill を同梱した [agent-doctor の plugin](plugins/agent-doctor) を代わりに入れてください（両方入れると skill が 2 つになります）。
- **[agent-orchestrate](skills/agent-orchestrate)**: tmux（または Herdr）の pane で動く codex・claude・pi に実装を任せ、完了報告のレビューと再依頼を繰り返してゴールまで進めます。pane への送信は tmux-messenger を使います。
- **[ask-me](skills/ask-me)**: エージェントが聞きたいことを長い文章にまとめて返してきたとき、その問いを 1 論点 1 問の質問カードに分け直させます。全部を読んで答えを組み立てる手間をなくし、選ぶだけで答えられるようにするためのものです。
- **[ban-rule-manager](skills/ban-rule-manager)**: 「〜は使わない」という決まりを文章で頼まず、Claude Code の PreToolUse hook で止めます。禁止の内容は JSON の registry に書くだけで、hook のエンジンは同梱しています。hook を入れる前のコードや、ほかのエージェントが書いたコードを遡ってスキャンする script も付いています。`jq` と `perl` が要ります。
- **[cli-creator](skills/cli-creator)**: CLI を作る・直すときに、command の構成・`--help` の例・`--json`・失敗のヒントと終了コード・テストまでを、エージェントにも人にも使いやすい形にそろえます。
- **[code-as-spec](skills/code-as-spec)**: 情報をコード・テスト・型・コミット本文・用語集・ADR のどこに置くかの基準です。今ある repo をその形に正す入口でもあり、no-docs・no-comments・no-prose を順に進めます。
- **[grill-visual](skills/grill-visual)**: 質問を詰めていく途中で「読むより見た方が早い」問い（mockup・レイアウトの比較・ナビゲーションの構成・状態遷移図）が出たとき、localhost のブラウザに案を並べて、クリックで選んでもらいます。選んだ結果・案への補足・要素へのコメント・スライダーでの微調整が、そのままエージェントへの指示文になります。Node の標準機能だけで動き、外部へのリクエストはしません。
- **[image-gen](skills/image-gen)**: 写真・図解・イラスト・アイコンを AI で作る、または既存の画像を直して差し替えます。`gemini-api` の CLI（Vertex AI も使える `gmn` でも可）で `gemini-nano-banana-2.1` を呼ぶか、codex の GPT Image に任せます。写真の AI 臭さを抑える工夫（黒つぶれを持ち上げるトーン補正、プロンプトのテンプレート）、緑背景を抜く透過素材、生成し直さずに色や余白だけを直す手順を持っています。`uv` が要ります。
- **[just-ask](skills/just-ask)**: 編集せずに読むだけで答えるモード。仕組みの質問はコードから（how）、理由の質問は commit や PR の記録から（why）答えます。
- **[kaizen](skills/kaizen)**: 会話で起きた指摘・手戻り・繰り返しの修正を、次に起きない形へ変えます。その場の 1 件も、会話全体の振り返りも扱い、検査・skill・常時読む文書・道具のどこを直すかを決めて直します。
- **[no-comments](skills/no-comments)**: コードのコメントを仕分け、理由はコミット本文へ、守らせたい制約は構造・型・lint・テストへ移して消します。
- **[no-docs](skills/no-docs)**: 溜まった仕様書・計画・作業メモを棚卸しし、残すべき情報をテスト・型・コミット本文・用語集・ADR へ移して消します。
- **[output-style-shindan](skills/output-style-shindan)**: Gemini で書き直した AGENTS.md・skill・docs が本当に好みかを確かめます。書き直し前と後をそれぞれ指示書にしてサブエージェントに同じお題へ答えさせ、左右を伏せた返事から選んでもらいます。溜めた好みは、Claude Code の output style や、文書を好みに直す output-style-doctor の skill にできます。`uv` と、`gemini-api` か `gmn` の CLI が要ります。
- **[principle-ask-only-decisions](skills/principle-ask-only-decisions)**: 調べるか動かせば分かることは自分で確かめ、ユーザーにしか決められない判断だけを、推奨を添えて聞く原則です。
- **[principle-keep-why-in-history](skills/principle-keep-why-in-history)**: なぜその実装かをコミット本文に残し、変更の前に履歴から読む原則です。
- **[principle-single-source-of-truth](skills/principle-single-source-of-truth)**: 同じ判断・値・手順の持ち主を 1 つに決め、ほかからは名前で指す原則です。
- **[test-human-walkthrough](skills/test-human-walkthrough)**: 架空のユーザーになって、Web アプリ（claude-in-chrome）や macOS のアプリを一操作ずつ触り、気になる点を根拠と証拠付きで報告する探索的テストです。
- **[tmux-messenger](skills/tmux-messenger)**: tmux や Herdr の pane で動くエージェントへ、1 行のメッセージを確実に届けます（Enter の分離・着弾の確認・時刻指定の送信）。
- **[writing-ja-gemini](skills/writing-ja-gemini)**: Gemini に日本語を書かせる・自然なビジネス日本語へ書き直させ、差分を見せてから反映します。モデルの選び方、長文を構造を崩さずに分ける手順、ほかの writing の skill が書いた下書きの仕上げを持っています。`gemini-api` の CLI か、Vertex AI も使える `gmn` で呼びます。

## Plugins（Claude Code の hook）

hook は Claude Code の plugin として配っています。入れるだけで hook が登録され、要らなくなったら plugin ごと外せます。

```text
/plugin marketplace add yasuguin/skills
/plugin install safety-guard@yasuguin
```

- **[agent-doctor](plugins/agent-doctor)**: agent-doctor の skill に、週 1 回の自動集計を足したものです。
- **[gcloud-readonly](plugins/gcloud-readonly)**: 読み取りだけと判定できた `gcloud` コマンドを確認なしで通します。
- **[orphan-reaper](plugins/orphan-reaper)**: 終わったセッションが置き去りにした dev server やテストのワーカーを片付け、CPU を使い続けている孤児を知らせます。
- **[push-guard](plugins/push-guard)**: 既定ブランチへの `git push` と `gh` での書き込みを、許可リストにある自分の repo だけ確認なしで通します。fork で他人の公開 repo に issue を作ってしまう事故を防ぎます。
- **[safety-guard](plugins/safety-guard)**: 危ないコマンド（`rm -rf`・破壊的な `git checkout`・作業ブランチ以外の削除）を確認に回し、`~/.ssh` の鍵や `.env` の読み出しを止めます。commit メッセージや grep の検索語に書いただけの語では止まりません。
- **[zundamon-notify](plugins/zundamon-notify)**: 完了と入力待ちを VOICEVOX のずんだもんの声で知らせます。

plugin の中の hook は 1 本ずつ外せないので、用途ごとに分けています。

## 謝辞

いくつかの skill は、[mattpocock/skills](https://github.com/mattpocock/skills)（Matt Pocock さん）、[anthropics/skills](https://github.com/anthropics/skills)、[pstack](https://github.com/cursor/plugins/tree/main/pstack)（Lauren Tan さん）の skill を名前で呼びます。原則を 1 つずつ skill に分ける形は、pstack に倣いました。何を呼ぶかと入れ方は、各 SKILL.md の「前提にしている skill」に書いています。とくに grill-visual と ask-me は、1 問ずつ推奨を添えて詰めていく `grilling` の進め方があったからこそ、小さな形にできました。

## License

[MIT](LICENSE)
