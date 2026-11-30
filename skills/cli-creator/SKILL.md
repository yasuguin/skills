---
name: cli-creator
description: CLI を作る・直す・設計を確かめるときに使う。新規ツールも、サービスの API を叩く CLI（MCP・API と並ぶ入口）も、command 構成・--help の例・--json・失敗のヒントと終了コード・テストまで揃える。対話起動の起動画面と入力欄も。
---

# CLI Creator

最高の CLI を作るための skill。単に動く script を作るのではなく、人間にも AI Agent にも使いやすい command-line product として仕上げる。

**中心方針: data と presentation を分離する。** 内部ロジックは構造化データを返す engine、人間向け TUI や色付き表示は renderer の 1 つとして実装する。Agent-friendly な設計の詳細は [references/agent-friendly-cli.md](references/agent-friendly-cli.md) を参照。

各主張の根拠（出典・取り決め・経験則・実測）は [references/sources.md](references/sources.md) の「主張ごとの根拠」にある。根拠を確かめたい・説明したいときに読む。主張を足すときは、根拠もそこへ足す。

サービスの API を叩く CLI で、MCP や HTTP API と並ぶ入口の 1 つになるとき（起動画面・対話より、エージェントとパイプが主な利用者）は、[references/service-client-cli.md](references/service-client-cli.md) の入口の揃え方・失敗の形・テストを先に読む。

## Core Defaults

- repo に既存の言語・ビルドがあればそれに合わせる（API の型を共有できる）。新規の単独ツールの既定は Python + `uv`。
- 単発ツールでも、将来の変更を見越して `main(argv=None) -> int`、テスト可能な core logic、README、実行例を用意する。
- 他言語のほうが適切なら、理由を明示して選ぶ。
  - shell: 依存なしの薄い wrapper や glue script
  - Go / Rust: 単一バイナリ配布、速度、並行処理、OS 横断が重要
  - Node.js / TypeScript: 既存 ecosystem や frontend tooling と密接
- Python CLI framework は repo と用途で選ぶ。
  - `argparse`: 依存を増やしたくない、小さめ、標準ライブラリで十分
  - `Typer`: 型ヒント中心で、help や subcommand を読みやすくしたい
  - `Click`: 既存 project が Click 系、plugin / command group を活かしたい
  - `Rich`: presentation renderer として使う。machine-readable output に混ぜない

## Workflow

### 1. Product surface を決める

まず次を短く固定する。

- ツール名、対象ユーザー、1 行価値
- CLI コマンド名、project / package 名、起動画面のバッジに出す名前の対応
- 起動画面と入力欄に使う accent color
- 最初に実行する典型 command
- 入力元: positional URL / file / stdin / config / env
- 出力先: stdout / file / download directory / service
- human mode と machine mode の両方が必要か
- destructive action の有無

起動画面のバッジに出す名前は、原則として CLI の product / command 名と一致させる。既存有名 CLI と名前が重なる場合でも、personal tool、repo 内 tool、公開配布予定の有無を見て判断し、ユーザーの意図が明確なら短く気持ちよい名前を優先してよい。

起動画面の色は、ユーザーに希望色を聞く。ブランド色やドメイン色が明らかで、ユーザーもそれを示唆している場合は、その色を既定として提案または採用する。色を決めたら名前のバッジと入力欄の `?` / `›` を同じ accent color で揃え、`NO_COLOR` / 非 TTY / machine mode では色を出さない。

その他が不明なら質問する。ただし小さい personal tool なら保守的に仮定して進める。

### 2. Architecture を分ける

次の分離を基本にする。

- core engine: 入力を受け、JSON 互換の data model か明確な result object を返す
- CLI adapter: argv parse、env、config、exit code、stderr diagnostics を扱う
- renderer: human text / banner / table / JSON / NDJSON を出す
- side effects: file write、network、subprocess、download は境界に寄せる

presentation を core logic に混ぜない。これがテスト、Agent 利用、将来の `--json` 対応を楽にする。

### 3. Command surface を作る

- root `--help` だけで「何ができるか」「最初に何をすべきか」が分かるようにする。エージェントも人も `--help` から入る。
- `-h` と `--help` の両方で help を出し、他の flag があっても help を優先する。`-h` を別の意味に使わない。
- command は機能別に group 化し、初手には `(start here)` のように明示する。
- 各 command に、動詞で始まる 1 行の要約・詳しい説明・コピーして使える例 3〜5 個を付ける。例は説明文より効く。人は読む前にコピーし、エージェントは例から flag の形を推定する。
- 中心の対象（URL・ファイル・ID）1 つは positional argument、それ以外の指定は `--flag`。
- shorthand は全 command で意味を揃える。例: `-o` は常に output 系。
- subcommand や長い flag の省略形を受けない（argparse は `allow_abbrev=False`）。後から command を足したときに、省略形の意味が変わるため。
- 知らない command を既定の command に流さず、exit 2 と、打ち間違いなら近い候補を出す。候補を勝手に実行はしない。
- `--version` を入れる。
- 長い workflow は `start / status / get / cancel / resume` など stateless command に分ける。Agent を CLI process 内の interactive loop に閉じ込めない。
- 既定の振る舞いは、いちばん安全でよく使う道にする。destructive action は `--yes` / `--force` / `--confirm <resource-name>` のような明示 flag を要求し、危険度で段階を分ける。
- 変更を伴う command には `--dry-run` を付ける。

### 4. Output mode を設計する

data-producing command には原則 structured mode を付ける。

- `--json`: 1 result = JSON
- `--plain` または `--no-tui`: prompt、spinner、color、起動画面を抑える。
- watch / stream: NDJSON (1 line = 1 event)
- stdout: data / normal result
- stderr: diagnostics、warnings、progress、hints

pipe（非 TTY）、CI、`<APP>_NO_TUI`、`--no-input` では interactive UI を自動で避ける。`NO_COLOR` と `TERM=dumb` と `--no-color` は色だけを止める。

Agent の context window を守る設計:
- default output は短く、重要順に sort する
- 長大な log / diff / blob は truncate し、`--full` / `--verbose` で opt-in。truncate したら、次にどう絞ればよいかを出力に書く
- secrets / tokens は mask し、見せるときは明示の opt-in にする

config は XDG に従い `$XDG_CONFIG_HOME/<app>/config.yaml`（未設定なら `~/.config/<app>/config.yaml`）に置く。`--env prod` で named environment を切り替えられるようにする。詳細は [references/agent-friendly-cli.md](references/agent-friendly-cli.md) を参照。

時間のかかる処理は 100ms 以内に何かを出し、長い処理には進捗を stderr に出す。

### 5. 起動画面と入力欄を作る（対話起動する CLI だけ）

対話起動で人が最初に見る画面と、続く問いかけは [references/startup-screen.md](references/startup-screen.md) に従う。既定はスマホの 40 桁でも崩れない形で、枠もブロックアートのロゴも使わない。名前のバッジ・1 行の説明・今の状態（出力先・既定の設定）・ヒント 1 行を出し、問いかけは「? 問い  既定 x」と「› 」の 2 行にする。折り返しは文字数ではなく表示幅で数える。エージェントとパイプが主な利用者の CLI（サービスの API を叩く CLI など）には作らない。状態に出す既定値は、引数の定義と同じ定数から取る。

### 6. Error guidance と exit code

error は次の action まで示す。エージェントはヒントを読んで自分で直し、人はドキュメントを探さずに済む。見出しは、本文が日本語の CLI でも英語の `Error:` / `Hint:` / `Warning:` にする。

```text
Error: output directory does not exist
Hint: run '<tool> ... --output ~/Downloads/<name>' or create the directory first
```

- 重い処理や API 呼び出しの前に、設定・認証・接続を確かめて早く失敗する。
- 成功したときも、次に打つとよい command があれば 1 行で示す。

exit code:

- `0`: success
- `1`: general operation error
- `2`: invalid usage / bad flags / parse error
- `3`: auth / connection / prerequisite failure

操作が失敗したら non-zero にする。

### 7. Python + uv 実装ルール

実装は「8. Tests」の観点を 1 つずつ先にテストで書き、赤を確認してから通す（red-green）。

- root project なら `pyproject.toml` に dependency と `[project.scripts]` を置く。
- 単発 script なら `uv run path/to/script.py` を README に書く。必要なら project script 化する。
- 外部依存追加時は `uv lock` まで更新する。
- エントリポイントは `main(argv=None, *, input_func=input, output=sys.stdout, error=sys.stderr) -> int`。`input_func` は対話プロンプトのテスト注入用。
- Ctrl-C（`KeyboardInterrupt`）と、問いかけ中の Ctrl-D（`EOFError`）は、**`main` 自身で**受け止めて「中断しました。」を stderr に出し、exit 130 にする。130 は SIGINT（2）で終わったときのシェルの値 128+2。`[project.scripts]` から入るコマンドは `main` を直接呼ぶので、`if __name__ == "__main__":` に書いた try/except は通らず Traceback が出る。
  ```python
  def exits_on_interrupt(main):
      @functools.wraps(main)
      def wrapper(*args, **kwargs):
          try:
              return main(*args, **kwargs)
          except (KeyboardInterrupt, EOFError):
              print("\n中断しました。", file=sys.stderr)
              return 130
      return wrapper

  @exits_on_interrupt
  def main(argv=None, *, input_func=input, output=sys.stdout, error=sys.stderr) -> int: ...

  if __name__ == "__main__":
      raise SystemExit(main())
  ```
  確かめるときは `python cli.py` ではなく、インストールしたコマンド（`uv run <command>`）を疑似 TTY（`script -q /dev/null`）で起動して Ctrl-C を送る。
- 色の判定（起動画面・入力欄）は `environ` 引数を受け、テストで `os.environ` を差し替えられるようにする。
- prompt / output / downloader / subprocess は注入できる形にしてテスト可能にする。

### 8. Tests と verification

7 の実装は、最低限、次を 1 つずつテスト先行で固定する。

- parser: default、invalid usage、主要 flag
- core engine: external API を mock / fake して contract を確認
- renderer: human output と `--json` / `--plain`
- 起動画面と入力欄: TTY では color、非TTYでは escape sequence なし、40 桁で表示幅が収まる（観点の一覧は [references/startup-screen.md](references/startup-screen.md) の「テスト」）
- error guidance: `Error:` と `Hint:`、exit code

テストは外部ネットワークや本物の destructive action に依存させない。CLI のディレクトリを repo の型検査・lint の対象に入れる（外にあって誤りを見逃した実例は [references/service-client-cli.md](references/service-client-cli.md)）。Ctrl-C で止めても data を壊さない。

検証コマンドは README と完了報告に残す。

### 9. Docs

README には次を置く。

- 1 行説明
- setup / dependencies
- typical usage
- examples 3-5 個
- options summary
- machine mode examples
- test command
- known prerequisites / external tools

起動画面のバッジ・help の command・README の名前をそろえる。repo に `AGENTS.md` や tool list がある場合は、同じ変更で更新する。エージェント向けには repo の root に `AGENTS.md`、複雑な workflow は `skills/` に置く。

## When To Search Docs

次は公式 docs / primary source を確認する。

- uv、Python packaging、CLI framework、Rich、外部 API の使い方が不明
- library の version によって挙動が変わりそう
- `pyproject.toml`、entry points、dependency、lockfile を更新する
- Agent-friendly output や color behavior の根拠を説明したい

参照:
- `references/sources.md`: 出典の一覧と各資料の要点、根拠の種類
- `references/agent-friendly-cli.md`: Agent-friendly CLI の詳細ガイダンス
- `references/argparse-japanese-help.md`: argparse の usage / -h を日本語化するときの罠
