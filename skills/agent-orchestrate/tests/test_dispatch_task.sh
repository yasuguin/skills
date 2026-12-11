#!/usr/bin/env bash
# dispatch_task.sh が、tmux の worker へ task を投函し、処理が始まったのを確かめるまでを完了にすることを確かめる(tmux の中で回す)。
set -euo pipefail

source_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
dispatch="$source_dir/scripts/dispatch_task.sh"
test_dir=$(mktemp -d /tmp/agent-orchestrate-dispatch.XXXXXX)
# 偽の TUI は、画面に出ないテスト専用の session に開く。使っている人のウィンドウを分割しない(2026-12-01、作業中の
# ウィンドウに pane が開いて残った)。終わったら session ごと消すので、pane の ID を控えなくてよい。
session="agent-orchestrate-dispatch-test-$$"
tmux new-session -d -s "$session" -x 200 -y 50
cleanup() {
  tmux kill-session -t "$session" 2>/dev/null || true
  rm -rf "$test_dir"
}
trap cleanup EXIT

# 偽の TUI。受け取った行を received に書き、mode に応じて実行中の表示を出す。
cat >"$test_dir/fake_tui.sh" <<'EOF'
#!/usr/bin/env bash
mode="$1" received="$2"
: >"$received"
# 起動中(Initializing の間)に届いた入力は early に書く。起動しきる前に送っていれば、ここで分かる
echo "Initializing..."
if IFS= read -r -t 3 early; then printf '%s\n' "$early" >>"$received.early"; fi
clear
if [[ "$mode" == hooks-trust ]]; then
  printf '  6 hooks are new or changed.\n  Hooks can run outside the sandbox after you trust them.\n› 1. Review hooks\n  2. Trust all and continue\n'
  IFS= read -r line; printf '%s\n' "$line" >>"$received"; sleep 60; exit 0
fi
printf '› '
case "$mode" in
  swallow)   # 起動直後の再描画で本文が丸ごと落ちる。入力欄は空に戻る
    stty -echo; IFS= read -r _; stty echo; clear; printf '› ' ;;
  lost-enter) # 本文は入力欄に残ったまま、最初の Enter が効かない
    IFS= read -r line; printf '%s\n' "$line" >>"$received"; printf '› %s' "$line"
    IFS= read -r _; echo; echo "Working (esc to interrupt)"; sleep 60; exit 0 ;;
esac
if [[ "$mode" == stuck ]]; then IFS= read -r line; printf '%s\n' "$line" >>"$received"; sleep 60; exit 0; fi
IFS= read -r line; printf '%s\n' "$line" >>"$received"
echo "Working (esc to interrupt)"; sleep 60
EOF

start_fake() {
  tmux new-window -d -t "$session" -P -F '#{pane_id}' "bash '$test_dir/fake_tui.sh' $1 '$test_dir/$1.received'"
}

msg='/tmp/dispatch-test-task.md を読んで、その指示どおり作業してください。'
export AGENT_ORCHESTRATE_RUNNING_TIMEOUT=6

for mode in normal lost-enter swallow; do
  pane=$(start_fake "$mode")
  bash "$dispatch" "$pane" "$msg" >"$test_dir/$mode.log" 2>&1 || { echo "fail: $mode で失敗した"; cat "$test_dir/$mode.log"; exit 1; }
  [[ ! -s "$test_dir/$mode.received.early" ]] || { echo "fail: $mode で起動しきる前に送った"; cat "$test_dir/$mode.received.early"; exit 1; }
  count=$(grep -cxF "$msg" "$test_dir/$mode.received" || true)
  [[ "$count" == 1 ]] || { echo "fail: $mode で本文を $count 回受け取った(1 回のはず)"; cat "$test_dir/$mode.log"; exit 1; }
done

pane=$(start_fake stuck)
if bash "$dispatch" "$pane" "$msg" >"$test_dir/stuck.log" 2>&1; then
  echo "fail: 始まらない worker で成功と言った"; exit 1
fi
grep -q '投函を確かめられない' "$test_dir/stuck.log" || { echo "fail: 失敗の理由が出ていない"; cat "$test_dir/stuck.log"; exit 1; }
[[ "$(grep -cxF "$msg" "$test_dir/stuck.received" || true)" == 1 ]] || { echo "fail: stuck で本文を二重に送った"; exit 1; }
pane=$(start_fake hooks-trust)
code=0; bash "$dispatch" "$pane" "$msg" >"$test_dir/hooks-trust.log" 2>&1 || code=$?
[[ "$code" == 3 ]] || { echo "fail: hooks の信頼ダイアログで exit $code(3 のはず)"; cat "$test_dir/hooks-trust.log"; exit 1; }
[[ ! -s "$test_dir/hooks-trust.received" ]] || { echo "fail: 信頼ダイアログに本文を送った"; exit 1; }
echo ok
