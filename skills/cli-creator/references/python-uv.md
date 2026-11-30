# Python + uv で実装する

SKILL.md の「7. Python + uv で実装する」の詳細。Python で CLI を作る・直すときに、書く前に読む。各主張の根拠は [sources.md](sources.md) の「主張ごとの根拠」。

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
