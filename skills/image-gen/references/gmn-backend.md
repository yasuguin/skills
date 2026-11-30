# gmn（Gemini）で作る手順

`SKILL.md` で生成手段を gmn に決めたあとに読む。保存先・スタイル規範は `SKILL.md` が正本。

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
