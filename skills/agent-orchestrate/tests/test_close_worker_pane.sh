#!/usr/bin/env bash
# close_worker_pane.sh が、作業中の worker の pane を閉じず、手が空いた pane だけを閉じることを確かめる(tmux の中で回す)。
# 報告のあとでユーザーが worker の pane へ直接続きを頼み、worker が作業している最中に orchestrator が閉じた事故(2026-12-01)の再現。
set -euo pipefail

source_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
close="$source_dir/scripts/close_worker_pane.sh"
# 偽の TUI は、画面に出ないテスト専用の session に開く(使っている人のウィンドウを分割しない)
session="agent-orchestrate-close-test-$$"
tmux new-session -d -s "$session" -x 200 -y 50
trap 'tmux kill-session -t "$session" 2>/dev/null || true' EXIT

start_fake() { # <画面に出す行>
  tmux new-window -d -t "$session" -P -F '#{pane_id}' "printf '%s\n' '$1'; sleep 60"
}
alive() { tmux list-panes -a -F '#{pane_id}' | grep -qxF "$1"; }
sleep_until_drawn() { sleep 0.5; }

# 作業中(実行中の表示が出ている)は閉じない
busy=$(start_fake "• Working (12s • esc to interrupt)")
sleep_until_drawn
if bash "$close" "$busy" >/tmp/close-test-busy.log 2>&1; then
  echo "fail: 作業中の pane を閉じたと言った"; exit 1
fi
alive "$busy" || { echo "fail: 作業中の pane が閉じられた"; exit 1; }
grep -q '作業中' /tmp/close-test-busy.log || { echo "fail: 閉じない理由が出ていない"; cat /tmp/close-test-busy.log; exit 1; }

# 入力待ちは閉じる
idle=$(start_fake "› Ask Codex to do anything")
sleep_until_drawn
bash "$close" "$idle" >/tmp/close-test-idle.log 2>&1 || { echo "fail: 入力待ちの pane を閉じられなかった"; cat /tmp/close-test-idle.log; exit 1; }
! alive "$idle" || { echo "fail: 入力待ちの pane が残った"; exit 1; }

# 既に無い pane は、閉じ済みとして成功にする
bash "$close" "$idle" >/dev/null 2>&1 || { echo "fail: 既に無い pane で失敗した"; exit 1; }

# 自分の pane は閉じない
if TMUX_PANE="$busy" bash "$close" "$busy" >/dev/null 2>&1; then
  echo "fail: 自分の pane を閉じようとした"; exit 1
fi

rm -f /tmp/close-test-busy.log /tmp/close-test-idle.log
echo "ok: close_worker_pane.sh"
