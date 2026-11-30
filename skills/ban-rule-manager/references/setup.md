# 初回の導入

SKILL.md の「入れる（初回だけ）」の詳細。hook がまだ入っていない環境で読む。

1. エンジンと前処理を hook の置き場へ写し、`assets/` のサンプルを registry として隣に置く。

   ```sh
   mkdir -p ~/.claude/hooks
   cp scripts/validate-banned-patterns.sh scripts/strip-shell-literals.pl ~/.claude/hooks/
   cp assets/ui-banned-pattern.example.json ~/.claude/hooks/ui-banned-pattern.json
   cp assets/command-banned-pattern.example.json ~/.claude/hooks/command-banned-pattern.json
   ```

2. `~/.claude/settings.json` の `hooks.PreToolUse` に 2 つ登録する（既にある配列には足す）。

   ```json
   {
     "hooks": {
       "PreToolUse": [
         { "matcher": "Bash", "hooks": [{ "type": "command", "command": "bash \"$HOME\"/.claude/hooks/validate-banned-patterns.sh command" }] },
         { "matcher": "Write|Edit|NotebookEdit", "hooks": [{ "type": "command", "command": "bash \"$HOME\"/.claude/hooks/validate-banned-patterns.sh ui" }] }
       ]
     }
   }
   ```

3. 止まるかを 1 件ずつ確かめる。違反なら `{"decision":"block","reason":"…"}` が出て、違反でなければ何も出ない。

   ```sh
   echo '{"tool_name":"Write","tool_input":{"file_path":"a.css","content":"a{background:linear-gradient(red,blue)}"}}' \
     | bash ~/.claude/hooks/validate-banned-patterns.sh ui
   ```

## Codex 対応について

Codex は `command-banned-pattern.json` / `ui-banned-pattern.json` を PreToolUse hook から
読み込まない。コマンドの許可・確認・禁止は `~/.codex/rules/default.rules`、内容の検査は
Codexのhookではなく通常のレビューや検証へ委ねる。このskillのregistryとエンジンはClaude Codeの
PreToolUse専用であり、Codexから共用しない。
