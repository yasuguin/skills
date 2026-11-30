---
name: writing-ja-gemini
description: "Gemini（既定は gemini-4-neon、carbon・3.8 Flash も選べる）に日本語を書かせる・自然なビジネス日本語へ書き直させる。ユーザーが Gemini を名指ししたとき（「Geminiでリライトして」）と、writing- の skill が書いた日本語を仕上げるときに使う。gemini-api か gmn の CLI で呼ぶ。"
---

# writing-ja-gemini

Gemini に、実際に文章を生成させる skill。校正の指摘を出すのではなく、本文そのものを Gemini に書かせる／書き直させることが目的。

## モード判定

- 既存の文章があり、自然な表現に直したい → `rewrite`
- メモ・要点だけで、まだ本文がない → `write`

## モデルを決める

使うのは `gemini-4-neon`（既定）・`gemini-4-carbon`・`gemini-3.8-flash` の 3 つ（2026-11-27 ユーザー決定）。

- 依頼文にモデル名がある（「carbon で」）→ 聞かずにそれを使う。
- ユーザーが Gemini を名指しで依頼した → 呼び出す前に AskUserQuestion で 3 つから選んでもらう。先頭は `gemini-4-neon (Recommended)` にする。
- writing- の skill の仕上げなど、ほかの skill から呼ばれた → 聞かずに `gemini-4-neon` を使う。
- やり直しで再実行するときは、最初に決めたモデルのまま実行する。

## 前提

Gemini は CLI で呼び出す。本家の `gemini-api`（[google-gemini/gemini-api-cli](https://github.com/google-gemini/gemini-api-cli)）が入っていればそれを、無ければ [`gmn`](https://github.com/yasuguin/gmn-cli)（`gmn-cli` skill）を使う。`generate` のフラグはどちらも同じ。

- `gemini-api` は Gemini API を `GEMINI_API_KEY` で呼ぶ。キーはユーザーが作る。
- `gmn` は Gemini API と Vertex AI のどちらでも呼べる。backend・project・認証は gmn の解決順（フラグ・環境変数・`~/.config/gmn/config.yaml`）に任せ、この skill では固定しない。呼び出す前に `gmn whoami` で backend と project を確かめる。動作確認済みの版は 0.2.0。
- どちらも無いときは、承認を取ってから `mise use -g "github:yasuguin/gmn-cli[version_prefix=gmn-v]"` で `gmn` を入れる（Release のバイナリでもよい）。

## 実行例

モードごとの指示文は `prompts/rewrite.md` と `prompts/write.md` にあり、`--system` で渡す。追加の要望（文体・長さ・宛先・呼び出し元の制約）は、指示文の後ろに `追加の指示: ` を付けて加える。

ファイル入力（rewrite）:

```sh
P=~/.claude/skills/writing-ja-gemini/prompts  # この skill を置いたディレクトリの prompts
MODEL=gemini-4-neon
G=$(command -v gemini-api || command -v gmn)
"$G" generate --model "$MODEL" --timeout 3m \
  --system "$(cat "$P/rewrite.md")" --stdin < draft.md > /tmp/draft.rewritten.md
```

stdin 入力（write、追加指示つき）:

```sh
P=~/.claude/skills/writing-ja-gemini/prompts  # この skill を置いたディレクトリの prompts
MODEL=gemini-4-neon
G=$(command -v gemini-api || command -v gmn)
"$G" generate --model "$MODEL" --timeout 3m \
  --system "$(cat "$P/write.md")

追加の指示: メールの本文として、宛先への挨拶を含めて300字程度で" --stdin <<'EOF'
- 来週の定例を火曜10時に変更したい
- 議題は予算の中間報告
EOF
```

- 本文は stdout に、`Interaction ID` は stderr に出力される。`--stream=false` は付けない（本文ではなく interaction 全体の YAML が出力されるため、2026-11-27 実測）。
- 失敗すると、直し方を stderr に出力して 0 以外で終了する（3 は認証）。
- `--timeout 3m` は外さない。gemini-api にも gmn にも既定のタイムアウトがなく、応答が返らないと仕上げ処理ごと止まってしまう（2026-11-27、Gemini API で 5 分以上返らなかった）。時間切れは呼び出しの失敗として扱う（下の「失敗時」。writing- の skill の仕上げなら「崩れたとき」のとおり下書きをそのまま使う）。
- 末尾の改行は入力と揃わないことがある。diff の最終行の差分は、内容の変更として扱わない。

## ファイル対象のとき

1. Gemini の出力を一時ファイルに保存する。
2. 「lint で検査する」の手順で出力を検査し、必要に応じて再実行する。
3. `diff -u draft.md /tmp/draft.rewritten.md` または `git diff --no-index -- draft.md /tmp/draft.rewritten.md` で差分をユーザーに提示し、承認を得てから元ファイルへ反映する。
4. 貼り付けられた文章（ファイルでないもの）も一時ファイルに書き出して同じ検査を行い、結果を提示する。

## lint で検査する

Gemini の出力がどれだけ自然になったかを、日本語の lint（禁止語・翻訳調・文長の単調さなどを機械的に検出するもの。textlint のプリセットなど）があれば、それで確かめる。無ければこの節を飛ばし、差分だけを提示する。rewrite では元の文章にも同じ lint をかけ、前後の件数を比較できるようにする。


- 指摘は疑わしい箇所の提示であり、すべてを直す指示ではない。直すべき指摘（禁止語・翻訳調など）だけを選び、Claude が本文を直接直さずに「追加の指示」へ具体的に書いて再実行する（例:「『と言えるだろう』『〜することができる』を使わない」）。文脈上そのままでよい指摘は、理由を添えて残す。
- 再実行は最大 2 周までとする。2 周しても消えない指摘は、残っている旨を差分提示時に伝える（Gemini を何周も実行しても同じ癖が出るだけで収束しないため）。
- ユーザーへ提示するときは、diff に加えて、カテゴリ別の lint 前後件数を添える。

## 出力をそのまま扱う

Gemini に書かせることがこの skill の目的であるため、Claude が出力を勝手に書き直さない。事実の改変、Markdown の崩れ、コードブロックの変更に気づいた場合は、差分提示時にその点を指摘するにとどめる。修正が必要な場合は、「追加の指示」を足して再実行する。lint の指摘に対応するときも同様。

## 長文の分割

数千字を超える長文は、見出しなど意味の区切りで分割し、区切りごとに実行する（1 回の生成が長いほど、省略や要約による崩れが起きやすいため）。

分割した出力をつなぎ直したら、反映する前に**つなぎ目の空行と構造を元と照合する**。Gemini は各断片の末尾にある空行を落とすことがあるため、そのまま連結すると区切りの直前の空行が消えてしまう。Marp では HTML ブロックの直後に空行なしで `---` が来ると区切りと見なされず、スライドが2枚ずつ潰れる（2026-10-13、22枚が17枚になった）。区切り行（`---`）の数だけでは気づけないため、生成物の枚数（Marp なら HTML の `<section>` 数）や、区切りの直前に空行があることを確かめる。

## writing- の skill から仕上げに使う

`writing-` で始まる skill（メール・チャット・README を書く skill など）が日本語を書いたら、渡す前にここで仕上げる（2026-11-26 ユーザー決定）。何を書くか・何を削るかは呼び出し元の skill で決めておき、ここでは言い回しだけを整える。

- **仕上げるもの**: Claude が書いた日本語の本文。ユーザーが渡した文面・引用・コード・コマンド・識別子・URL は、そのまま使う。
- **指示文**: 次の共通の指示文に、呼び出し元の skill がそれぞれの制約（媒体、敬語の範囲、文体、記法）を足して「追加の指示」として渡す。

  ```text
  事実・数字・日付・URL・固有名・コード・識別子と、構成（見出し・段落・箇条書き・番号・行の数・Markdown や HTML などの記法）を変えず、情報を足さず削らない。文体（です・ます／である）はそのまま保つ。自然で平易な日本語にする。「様」「存じます」「させていただく」「恐縮ですが」のような重い敬語は使わない。
  ```

- **手順**: 下書きを `/tmp/<skill名>-draft.md` に書き出し、上の「実行例」の `rewrite` で書き直したうえで、「lint で検査する」の手順で検査する。長文の場合は「長文の分割」に従う。
- **崩れたとき**: 下書きと比べて、事実が変わった・情報が増えた・構成が崩れた・重い敬語が出た場合は、修正内容を指示文に足して 1 回だけやり直す。それでも直らないときや、認証の失敗などで Gemini を呼び出せないときは、下書きをそのまま使い、理由を一言添える。
- 出力は「出力をそのまま扱う」のとおり、Claude が書き換えずに使う。

## 失敗時

CLI のエラーに表示される `Fix:` に従う。サインイン（`gcloud auth application-default login`）や API キーの作成はユーザーに依頼し、自分では行わない。Vertex AI の `VPC_SERVICE_CONTROLS` による 403 は、組織の境界で止められている。
