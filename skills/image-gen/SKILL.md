---
name: image-gen
description: "写真・図解・イラスト・アイコン・アイキャッチなどの画像を AI で作る、または既存の画像を直して差し替える。生成手段は 2 つ持ち、同梱の uv スクリプト（gemini-api か gmn の CLI で gemini-nano-banana-2.1 を呼ぶ）か、codex の imagegen skill（GPT Image）への委譲かを選ぶ。trigger は「画像を作って」「写真を生成して」「図解を画像にして」「イラストを生成して」「アイコン画像を作って」「背景を透過して」「この画像だけテイストが違うので直して」「画像を差し替えて」「nano-banana で」「image-gen で」など画像の生成・修正の依頼全般。"
---

# image-gen

画像を作り、決めた場所に置く。生成手段の選び方と、どの手段でも同じに守るスタイル・保存先をここに置き、
手段ごとの手順は下の節と `references/codex-backend.md`・`references/claude-svg.md` に分ける。

つまずきやすい点は [references/gotchas.md](references/gotchas.md) にある。生成を始める前に一度読む。

## 生成手段の選び方

**新しく絵を描かせる前に、毎回 `AskUserQuestion`（無ければ番号付きの選択肢）で手段を 3 つから選んでもらう。**
手段ごとに絵柄も、元の素材の形をどこまで保てるかも大きく変わり、どれが合うかはユーザーにしか決められないため。
既定の手段で黙って進めない。

- 聞く場面: 新規作成、絵柄から描き直す差し替え、ほかの skill から呼ばれて頼まれたとき、
  選ばれた手段が失敗して別の手段に替えるとき（黙って替えない）。
- 聞かない場面: 同じ依頼の中でユーザーが手段を名指ししたとき（「gmn で」「SVG で」）、選んだ手段での 2 回目の直し、
  生成せず画像処理だけで直す差し替え（下の「保存先と共有」）。
- 選択肢は次の 3 つを常に出す。下の表の「向いている画像」で依頼に合うものを先頭に置き、`(Recommended)` を付ける。
  各選択肢の description には、その依頼で何がどう違って出るかを 1 文で書く（例:「元のペンギンの形をそのまま使える」）。

| | gmn（Gemini、同梱の `scripts/generate.py`、gemini-nano-banana-2.1） | codex（`imagegen` skill、GPT Image） | Claude の SVG（主 session がコードで描く） | <!-- skill-ref: ignore -->
| --- | --- | --- | --- |
| 向いている画像 | 写真・実写風、透過素材、参照画像を渡す編集・描き足し | 図解・イラスト・アイキャッチ | 既存のキャラクター・ロゴの形を崩さず使う絵、アイコン、色数の少ない平面の絵、後から部品を動かす絵 |
| 向かない画像 | 長い日本語ラベル | 写真の細かい質感 | 写真・実写風、質感や陰影の多い絵 |
| 動かし方 | 主 session がスクリプトを直接実行する（下の「gmn（Gemini）の使い方」） | codex worker に委譲する（`references/codex-backend.md`） | 主 session が SVG を組み立てて書き出す（`references/claude-svg.md`） |
| 2 回目の直し | `-r <生成画像>` で渡して直させる | 生成画像を入力画像として渡して直させる | スクリプトの値（位置・角度・形）を直して描き直す |

## スタイル（どの手段でも同じ）

### 写真・実写風

風景・建物・食べ物・人物の写真は、**毎回** 先に `references/photo-realism.md` を読み、そのテンプレートと語彙で
プロンプトを組む。何も足さずに頼むと、鮮やかすぎる色・夕焼けの光・浅いボケ・つるつるの肌・崩れた文字という
AI 臭さが出るため。Gemini では `--photo` を付けて生成し、codex の写真は受け取った後に `scripts/photo_tone.py` をかける。
どちらのモデルも暗部を真っ黒につぶしがちで、プロンプトや 2 回目では直らないため、決まったトーン補正で黒を浮かせる。
生成後は Read で開き、同じファイルの「AI 臭さの正体」を目視で探し、構図や中身の問題が残っていれば 2 回目をかける。
下の図解のスタイル規範は写真に当てはめない。

### 図解のスタイル規範（構成図・フロー図・概念図。新規作成ではプロンプトかタスクファイルに毎回転記する）

- 背景は `#fff`（純白）に固定。
- フラット・ミニマルなビジネス資料向けデザイン。グラデーション・過度な装飾・写実表現は避ける。
- アクセントカラーは青系 1 色 + 補助 1 色まで。
- 日本語ラベルは短く（1 ラベル 10 文字以内目安）。画像生成は長文日本語が崩れやすい。
- 絵文字は使わない。
- ユーザーがスタイルを明示指定した場合は、背景 `#fff` 以外はユーザー指定を優先する。
- 既存画像の修正・差し替えでは、背景 `#fff` と絵文字禁止だけを残し、それ以外（配色・アクセント・ラベルの有無）は
  同じセットの手本に合わせる。例: 黒ベタのキャラクター画像のセットに青のアクセントを足さない。

生成後は Read で開き、背景が白か・グラデーションが入っていないかを目視で確かめる。アイコン・透過素材・UI モックアップには適用しない。

## 保存先と共有

- 依頼文で場所が明示されているとき、または呼び出し元の skill が保存先を決めているときは、そこに置く。
- 決まっていない新規作成は、**毎回保存先を `AskUserQuestion`（Claude Code。無ければ番号付きの選択肢）で聞く**。
  ファイル名は内容を表す英語 kebab-case。同じ主題の再生成は同名で上書きし、URL を安定させる。
- 既存画像の修正・差し替えは、元のファイルを同じパス・ファイル名・形式・寸法で上書きする。保存先は聞かない。
  参照側（HTML・Markdown）のパスを変えずに済み、URL も安定するため。差が背景色・色味・余白・トリミング・形式・寸法だけなら、
  生成し直さず主 session が画像処理で直す（生成し直すと絵柄まで変わるため。手順は `references/codex-backend.md` の 1）。
- Git の repo に置いたら、その repo の commit・push の決まりに従い、GitHub の URL
  `https://github.com/<owner>/<repo>/blob/<branch>/<path>`（`git remote get-url origin` から組み立てる）を報告に載せる。
- 作業ツリーにある他人の未コミット変更を混ぜないよう、自分が書き出した画像（と直した alt）だけを add する。

## gmn（Gemini）の使い方

```bash
SKILL=~/.claude/skills/image-gen  # この skill を置いたディレクトリ
uv run "$SKILL/scripts/generate.py" "<prompt>" -a 4:3 -s 1K -o <name> -d <出力先>
```

- Gemini は CLI で呼ぶ。本家の `gemini-api`（google-gemini/gemini-api-cli）が入っていればそれを、無ければ `gmn`（`gmn-cli` skill）を使う。スクリプトが自動で選ぶ。
  - `gemini-api` は Gemini API を `GEMINI_API_KEY` で呼ぶ。キーはユーザーが作る。
  - `gmn` は Gemini API と Vertex AI のどちらでも呼べる。backend・project・認証は gmn の解決順に任せ、スクリプトでは固定しない。生成の前に `gmn whoami` で backend と project を確かめる。
  - どちらも無いときは、承認を取ってから `mise use -g "github:yasuguin/gmn-cli[version_prefix=gmn-v]"`（または [Release](https://github.com/yasuguin/gmn-cli/releases) のバイナリ）で `gmn` を入れる。
- 失敗したら CLI の終了コード（3 は認証）をそのまま返し、直し方は CLI が stderr に出す。サインインや API キーの作成はユーザーに頼む。
- Pillow の依存はスクリプト先頭のインライン依存（PEP 723）に書いてあり、`uv run` が初回に入れる。
- モデルの既定は `gemini-nano-banana-2.1`（Vertex AI では `global` のみ）。`-m` で別の Gemini 画像モデルに替えられる。
- サイズは `1K`（既定）/ `2K` / `4K`。縦横比は `-a`（1:1, 3:2, 2:3, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9 など）。
- 参照画像は `-r <path>` を繰り返す（14 枚まで。PNG / JPEG / WebP / HEIC / HEIF）。2 回目の直しもこれで渡す。
- 透過素材は `-t`。緑の背景で生成し、Pillow で背景を抜いて余白を切り詰めた PNG にする。
- 写真・実写風は `--photo`。黒の底を 22・白の上限を 248 に詰め、彩度を 8% 落とす（`scripts/photo_tone.py`）。既にある画像には `uv run "$SKILL/scripts/photo_tone.py" <画像>...` で同じ補正を上書きでかける（形式・寸法は保つ。2 回かけない）。
- 実行コマンド（枚数・サイズ）を提示してから生成する。複数枚は `&` と `wait` で並列に流してよい。
- 出典: Nano Banana 2.1（Google Cloud）https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/nano-banana-2-1

## codex の使い方

`references/codex-backend.md` の手順（worker の起動・タスクファイル・レビュー・commit・push）に従う。
主 session は GPT Image の API を直接叩かない。

## Claude の SVG の使い方

`references/claude-svg.md` の手順（素材の部品化・SVG の組み立て・PNG での目視・書き出し）に従う。
