# 出典

cli-creator の主張の根拠の一覧。各主張の根拠は、末尾の「主張ごとの根拠」にまとめている。根拠の種類は次の 4 つ。

- **出典**: 下の一覧の資料。
- **取り決め**: 外部の出典ではなく、作者の環境・好み・過去の失敗から決めたもの。どこで決めたかを書く。
- **経験則**: 一般に言われるが、一次情報が見つかっていないもの。新しい出典が見つかったら差し替える。
- **実測**: 実際に動かして確かめた事実（いつ・何で確かめたかを書く）。ライブラリの版が上がったら確かめ直す。

2026-11-25 に、下の資料を読んで主張と突き合わせた。「本文未確認」と書いたものは、要約や目次までしか読めていない。

## CLI 設計の指針

- **Google Cloud Tech「Build a CLI for AI agents & humans in less than 10 mins」**（X の記事、2026-03-31、@ghchinoy・@Saboo_Shubham_・Zack Akil）https://x.com/GoogleCloudTech/status/2038778093104779537
  - エージェントと人の両方に向けた CLI の設計。この skill の中心方針・エージェント向けの節の下敷き。X はログインが要る（未ログインの WebFetch は HTTP 402）ので、ログイン済みのブラウザで読む。
  - 主な主張: data と presentation の分離、`--help` から入る、機能別のグループと `(start here)`、例 3〜5 個、`AGENTS.md` と `skills/`、全 command に `--json` / `--no-tui`、`NO_COLOR` と `[APP]_NO_TUI` と pipe で対話を止める、出力を短く重要順に・秘密を隠す・`--full` / `--verbose` で全量、`--task <ID>` で状態を外に置く、XDG と `--env`、`Hint:`、早く失敗する、終了コード 0/1/2/3、短縮フラグを揃える、中心の対象は positional、安全な既定、色の役割、`--version`、`SIGINT`、書き込んだ人の記録。
  - 参照元として次の 2 つを挙げている: beads の UI_PHILOSOPHY.md https://github.com/steveyegge/beads/blob/main/docs/UI_PHILOSOPHY.md （本文未確認）と clig.dev。
- **Command Line Interface Guidelines（clig.dev）** https://clig.dev/
  - 人向けの CLI の作法の総まとめ。節: [The Basics](https://clig.dev/#the-basics)・[Help](https://clig.dev/#help)・[Documentation](https://clig.dev/#documentation)・[Output](https://clig.dev/#output)・[Errors](https://clig.dev/#errors)・[Arguments and flags](https://clig.dev/#arguments-and-flags)・[Interactivity](https://clig.dev/#interactivity)・[Subcommands](https://clig.dev/#subcommands)・[Robustness](https://clig.dev/#robustness-guidelines)・[Signals](https://clig.dev/#signals)・[Configuration](https://clig.dev/#configuration)・[Environment variables](https://clig.dev/#environment-variables)。
- **Anthropic「Writing effective tools for agents — with agents」** https://www.anthropic.com/research/writing-tools-for-agents
  - エージェントが呼ぶ道具の設計。出力の切り詰め方、自然言語の名前、引数名、例の載せ方、失敗の伝え方。
- **Justin Poehnelt「You Need to Rewrite Your CLI for AI Agents」**（2026-03-04）https://justin.poehnelt.com/posts/rewrite-your-cli-for-ai-agents/
  - Google Workspace CLI の設計を説明した個人ブログ（Google の公式文書ではない）。入力の検証、`--describe`、`--dry-run`、応答のサニタイズ、入口を 1 つの正本から作ること。

## 規格・仕様

- **NO_COLOR** https://no-color.org/ — `NO_COLOR` が空でない値なら ANSI の色を付けない。定めているのは色だけ。
- **XDG Base Directory Specification** https://specifications.freedesktop.org/basedir/latest/ — 設定は `$XDG_CONFIG_HOME`、未設定か空なら `$HOME/.config`。
- **NDJSON** https://github.com/ndjson/ndjson-spec ／ **JSON Lines** https://jsonlines.org/ — 1 行 1 つの JSON、UTF-8、行の中に改行を含めない、各行の終わりに `\n`。
- **POSIX Utility Syntax Guidelines** https://pubs.opengroup.org/onlinepubs/9799919799/basedefs/V1_chap12.html#tag_12_02 — Guideline 10 の `--` はオプションの終わり、13 の `-` は標準入力・標準出力。
- **RFC 9457 Problem Details for HTTP APIs** https://www.rfc-editor.org/rfc/rfc9457.html — 標準のメンバーは type・status・title・detail・instance。他は拡張メンバー（§3.2）。
- **Unicode UAX #11 East Asian Width** https://www.unicode.org/reports/tr11/ — F・W は全角、Na・H は半角、A（Ambiguous）は文脈で決まらなければ半角扱い（§5）。端末での利用は意図していない（§2）。結合文字の値は表示幅と一致しない（§6.2）。
- **Bash Reference Manual: Exit Status** https://www.gnu.org/software/bash/manual/html_node/Exit-Status.html — 番号 N のシグナルで終わったら 128+N（SIGINT なら 130）。gnu.org は続けて取得すると HTTP 429 になる。
- **GNU Readline Library: Redisplay** https://tiswww.case.edu/php/chet/readline/readline.html#Redisplay — プロンプト中の幅を取らない文字を `RL_PROMPT_START_IGNORE`（`\001`）と `RL_PROMPT_END_IGNORE`（`\002`）で囲む（本文未確認。目次と要約で確認）。
- **GitHub CLI: exit codes** https://cli.github.com/manual/gh_help_exit-codes — 0 成功・1 失敗・2 キャンセル・4 要認証。終了コードの割り当ては CLI ごとに割れている例。
- **sysexits(3)** https://man.freebsd.org/cgi/man.cgi?query=sysexits&sektion=3 — 64 以降の値を定めるが、同じページで非推奨とされている。使わない根拠。

## Python・ツールの公式ドキュメント

- argparse https://docs.python.org/3/library/argparse.html — 使い方の誤りは終了コード 2。`allow_abbrev`。3.14 からは親の `usage=` がサブパーサの `prog` に影響しない。
- shutil.get_terminal_size https://docs.python.org/3/library/shutil.html#shutil.get_terminal_size — `COLUMNS`、端末、fallback の順に幅を決める。
- textwrap https://docs.python.org/3/library/textwrap.html — 幅は文字数で数える（全角を考えない）。
- unicodedata https://docs.python.org/3/library/unicodedata.html — `east_asian_width`、`combining`。
- input https://docs.python.org/3/library/functions.html#input — プロンプトは標準出力に書かれる。readline が読み込まれていれば使う。
- uv https://docs.astral.sh/uv/guides/projects/ ・ https://docs.astral.sh/uv/reference/cli/ — `uv run`、依存と lockfile。
- pyproject.toml https://packaging.python.org/en/latest/guides/writing-pyproject-toml/ — `[project.scripts]` でコマンドを登録する。
- Typer https://typer.tiangolo.com/ ・ Click https://click.palletsprojects.com/ ・ Rich https://rich.readthedocs.io/en/stable/console.html — フレームワークと表示の部品。

uv・packaging・Typer・Click・Rich の URL は、2026-11-25 には取得し直していない。

## 主張ごとの根拠

SKILL.md と references/python-uv.md の主張と、その根拠の対応。主張を足す・直すときは、ここに根拠を足す。

### 冒頭

- 内部ロジックは構造化データを返す engine、人間向け TUI や色付き表示は renderer の 1 つとして実装する。 — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)

### Core Defaults

- 新規の単独ツールの既定は Python + `uv`。 — 取り決め: cli-creator の既定
- 単発ツールでも、将来の変更を見越して `main(argv=None) -> int`、テスト可能な core logic、README… — 取り決め
- 他言語のほうが適切なら、理由を明示して選ぶ。 — 経験則
- Python CLI framework は repo と用途で選ぶ。 — 経験則。各フレームワークの機能は上の一覧の公式ドキュメント
- `Rich` は presentation renderer として使い、machine-readable output に混ぜない — 出典: [clig: Output](https://clig.dev/#output)

### 1. Product surface を決める

- まず次を短く固定する。 — 取り決め: 作り始める前に決めておくと手戻りが減る項目
- 起動画面のバッジの名前は CLI の product / command 名と一致させる(既存の CLI と重なっても、用途と意図で決める) — 取り決め
- 色を決めたら名前のバッジと入力欄の `?` / `›` を同じ accent color で揃え、`NO_COLOR` / 非 TTY … — 取り決め。色を止める条件の出典: [NO_COLOR](https://no-color.org/)、[clig: Output](https://clig.dev/#output)

### 2. Architecture を分ける

- 次の分離を基本にする。 — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537) の data と presentation の分離。4 つへの分け方は経験則

### 3. Command surface を作る

- root `--help` だけで、何ができるかと最初に何をすべきかが分かるようにする — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)、[clig: Help](https://clig.dev/#help)
- `-h` と `--help` の両方で help を出し、ほかの flag より優先する。`-h` を別の意味に使わない — 出典: [clig: Help](https://clig.dev/#help)
- command は機能別に group 化し、初手には `(start here)` のように明示する。 — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)
- 各 command に、動詞で始まる 1 行の要約・詳しい説明・コピーして使える例 3〜5 個を付ける — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)、[clig: Help](https://clig.dev/#help)、[Anthropic](https://www.anthropic.com/research/writing-tools-for-agents)
- 中心の対象（URL・ファイル・ID）1 つは positional argument、それ以外の指定は `--flag`。 — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)。[clig: Arguments and flags](https://clig.dev/#arguments-and-flags) は flag を優先するよう勧めるので、positional は中心の 1 つに限る。2026-11-25 に維持を決めた
- shorthand は全 command で意味を揃える(`-o` は常に output 系) — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)、[clig: Arguments and flags](https://clig.dev/#arguments-and-flags)
- subcommand や長い flag の省略形を受けない(argparse は `allow_abbrev=False`) — 出典: [clig: Subcommands](https://clig.dev/#subcommands)、[argparse](https://docs.python.org/3/library/argparse.html)
- 知らない command は既定の command に流さず、exit 2 と近い候補を出す。候補を勝手に実行しない — 出典: [clig: Subcommands](https://clig.dev/#subcommands)、[clig: Errors](https://clig.dev/#errors)
- `--version` を入れる。 — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)、[clig: Arguments and flags](https://clig.dev/#arguments-and-flags)
- 長い workflow は `start / status / get / cancel / resume` などの stateless command に分ける — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)。動詞の組は経験則
- destructive action は `--yes` / `--force` / `--confirm <resource-name… — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)、[clig: Arguments and flags](https://clig.dev/#arguments-and-flags)
- 変更を伴う command には `--dry-run` を付ける。 — 出典: [clig: Arguments and flags](https://clig.dev/#arguments-and-flags)、[Poehnelt](https://justin.poehnelt.com/posts/rewrite-your-cli-for-ai-agents/)

### 4. Output mode を設計する

- data-producing command には原則 structured mode を付ける。 — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)、[clig: Output](https://clig.dev/#output)
- `--plain` または `--no-tui` で prompt・spinner・color・起動画面を抑える — `--no-tui` の出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)。`--plain` は clig では「grep しやすい 1 行 1 件」の意味だが、ここでは装飾を抑える意味で使う。取り決め: 手元の 21 ツールがこの意味で使っている
- NDJSON (1 line = 1 event) — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)、[NDJSON](https://github.com/ndjson/ndjson-spec)
- stdout は data・通常の結果、stderr は diagnostics・warnings・progress・hints — stdout と stderr の分け方の出典: [clig: The Basics](https://clig.dev/#the-basics)
- `NO_COLOR` と `TERM=dumb` と `--no-color` は色だけを止める。 — 出典: [clig: Interactivity](https://clig.dev/#interactivity)、[Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)、[NO_COLOR](https://no-color.org/)、[clig: Output](https://clig.dev/#output)。CI は経験則
- Agent の context window を守る設計: — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)、[Anthropic](https://www.anthropic.com/research/writing-tools-for-agents)
- `--env prod` で named environment を切り替えられるようにする。 — 出典: [XDG](https://specifications.freedesktop.org/basedir/latest/)、[Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)
- 時間のかかる処理は 100ms 以内に何かを出し、長い処理には進捗を stderr に出す。 — 出典: [clig: Robustness](https://clig.dev/#robustness-guidelines)

### 5. 起動画面と入力欄を作る（対話起動する CLI だけ）

- 折り返しは文字数ではなく表示幅で数える。 — 取り決め: 2026-11-25。根拠の詳細は startup-screen.md

### 6. Error guidance と exit code

- error は次の action まで示す — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)、[clig: Errors](https://clig.dev/#errors)、[Anthropic](https://www.anthropic.com/research/writing-tools-for-agents)
- 見出しは、本文が日本語の CLI でも英語の `Error:` / `Hint:` / `Warning:` にする — 取り決め: 2026-11-25 の作者の指定。grep しやすく、エージェントも見出しで見分けやすい
- 重い処理や API 呼び出しの前に、設定・認証・接続を確かめて早く失敗する。 — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)
- 成功したときも、次に打つとよい command があれば 1 行で示す。 — 出典: [clig: Output](https://clig.dev/#output)
- exit code: — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)。2 = 使い方の誤りは [argparse](https://docs.python.org/3/library/argparse.html) とも一致。値の割り当ては CLI ごとに割れていて、[gh](https://cli.github.com/manual/gh_help_exit-codes) は 4 = 要認証。sysexits は非推奨なので使わない
- 操作が失敗したら non-zero にする。 — 出典: [clig: The Basics](https://clig.dev/#the-basics)

### 7. Python + uv で実装する(references/python-uv.md)

- 実装は「8. Tests」の観点を 1 つずつ先にテストで書き、赤を確認してから通す（red-green）。 — 取り決め
- root project なら `pyproject.toml` に dependency と `[project.scripts]` … — 出典: [pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- 単発 script なら `uv run path/to/script.py` を README に書く — 出典: [uv](https://docs.astral.sh/uv/guides/projects/)
- 外部依存追加時は `uv lock` まで更新する。 — 出典: [uv](https://docs.astral.sh/uv/guides/projects/)
- エントリポイントは `main(argv=None, *, input_func=input, output=sys.stdout, error=sys.stderr) -> int` — 取り決め: テストで入出力を差し替えるため
- Ctrl-C と問いかけ中の Ctrl-D は `main` 自身で受け止め、exit 130 にする(128 + SIGINT の 2) — 出典: [Bash: Exit Status](https://www.gnu.org/software/bash/manual/html_node/Exit-Status.html)、[clig: Signals](https://clig.dev/#signals)
- `[project.scripts]` から入るコマンドは `main` を直接呼ぶので、`if __name__ == "__main__":` の try/except は通らない — 実測: 2026-11-25、手元の 21 ツールで Ctrl-C・Ctrl-D とも Traceback が出ていた
- 色の判定（起動画面・入力欄）は `environ` 引数を受け、テストで `os.environ` を差し替えられるようにする。 — 取り決め
- prompt / output / downloader / subprocess は注入できる形にしてテスト可能にする。 — 取り決め

### 8. Tests と verification

- 7 の実装は、最低限、次を 1 つずつテスト先行で固定する。 — 取り決め
- テストを外部ネットワークや本物の destructive action に依存させない — 取り決め
- CLI のディレクトリを repo の型検査・lint の対象に入れる — 取り決め: 型検査の外にあって誤りを見逃した実例から([service-client-cli.md](service-client-cli.md))

### 9. Docs

- README には次を置く。 — 出典: [clig: Documentation](https://clig.dev/#documentation) の「端末の中でも Web でも引ける、版に合った説明」。項目の並びは取り決め
- エージェント向けには repo の root に `AGENTS.md`、複雑な workflow は `skills/` に置く。 — 出典: [Google Cloud Tech](https://x.com/GoogleCloudTech/status/2038778093104779537)
