# gotchas

- 作業ツリーに他セッションの未コミット変更があるので、`git stash` で退避しない。自分の差分は
  `git diff -- <編集したファイル>` で確かめる。
- transcript（`~/.claude/projects/**/*.jsonl`）を走査して使用実績を数えるときは、実行中セッション自身の transcript を除外する。
  自分が打った `grep` の引数に skill のパスが入り、「今日その skill が参照された」と誤検出した（2026-09-10）。
- skill 名の文字列一致は使用の証拠にならない（AGENTS.md の転載、skill 一覧、skill を編集したセッションに当たる）。数えるのは
  Skill dispatch（`~/.claude.json` の `skillUsage` にも残る）と、assistant の tool_use の `Read` で `file_path` が `skills/<name>/` のものだけ。
  `Edit` / `Write` は保守であって利用ではない。
- Claude Code の transcript は `cleanupPeriodDays`（既定 30 日）で消える。集計の窓は日数で報告し、薄いときは
  `skillUsage.lastUsedAt` の経過日数を併用する。Codex のログは長く残る。
