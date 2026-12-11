#!/usr/bin/env bash
# worker の pane へ task の 1 行を投函し、worker が処理を始めたのを確かめるまでを完了にする。
#   dispatch_task.sh <worker-pane> <1 行のメッセージ>
# 送るのは tmux-messenger skill の送信スクリプト(隣に入れた skill の scripts/)。ここでは送る前後の確認だけを持つ。
# - Herdr(wN:pN): herdr_send.sh が着弾と working への切り替わりを確かめ、Enter だけを 1 回送り直すので、それに任せる。
# - tmux(%NN): tmux は TUI が受け付けたかを返さないので、画面で確かめる。
#   1. 起動中の表示が消え、入力欄が出るまで待つ。起動バナーの間に送ると本文が丸ごと飲まれる(codex で 2 回続けて消えた実測)。
#   2. 送ったあと、実行中の表示が出るまで待つ。
#   3. 出なければ 1 回だけ立て直す。画面に本文が残っていれば Enter だけ、消えていれば本文を送り直す。
#      本文が入力欄に残っているのに本文を送り直すと、同じ task を二重に投函するため。
# 終了コード: 0 投函を確かめた / 1 確かめられない(「worker に任せた」と言わない) / 2 使い方 / 3 信頼の確認ダイアログ(references/dispatch.md のとおり答えてから投函し直す)
set -euo pipefail
[[ $# -eq 2 ]] || { echo "usage: dispatch_task.sh <worker-pane> <1 行のメッセージ>" >&2; exit 2; }
pane="$1" msg="$2"
sender_dir="${AGENTS_PLAY_CATCH_SENDER_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)/tmux-messenger/scripts}"

if [[ "$pane" != %* ]]; then
  [[ -f "$sender_dir/herdr_send.sh" ]] || { echo "error: $sender_dir/herdr_send.sh がない。agent-orchestrate の隣に tmux-messenger skill を入れること" >&2; exit 1; }
  exec bash "$sender_dir/herdr_send.sh" "$pane" "$msg"
fi
[[ -f "$sender_dir/tmux_send.sh" ]] || { echo "error: $sender_dir/tmux_send.sh がない。agent-orchestrate の隣に tmux-messenger skill を入れること" >&2; exit 1; }

ready_timeout="${AGENT_ORCHESTRATE_READY_TIMEOUT:-60}"
running_timeout="${AGENT_ORCHESTRATE_RUNNING_TIMEOUT:-20}"
loading_re='loading|Initializing|MCP startup'
prompt_re="${AGENT_ORCHESTRATE_PROMPT_RE:-›|Ctx:|Ask anything|\\(auto\\)}"   # agent ごとの入力欄
running_re="${AGENT_ORCHESTRATE_RUNNING_RE:-Working|esc to interrupt|esc to cancel}"
trust_re='[Tt]rust (this|the) (folder|directory)|Do you trust|[Hh]ooks can run outside the sandbox|Trust all and continue'
prefix="$(printf '%s' "${msg:0:20}" | tr -d '[:space:]')"

snap() { tmux capture-pane -p -t "$pane"; }
wait_for() { # <秒> <正規表現>
  local deadline=$((SECONDS + $1))
  while ((SECONDS < deadline)); do grep -qE "$2" <<<"$(snap)" && return 0; sleep 1; done
  return 1
}

# 1. 入力を受け付けるまで待つ
deadline=$((SECONDS + ready_timeout)) ready=""
while ((SECONDS < deadline)); do
  s=$(snap)
  if grep -qE "$trust_re" <<<"$s"; then
    echo "error: $pane に信頼の確認ダイアログが出ている。答え方は references/dispatch.md の「初回起動の信頼ダイアログ」" >&2; exit 3
  fi
  if ! grep -qE "$loading_re" <<<"$s" && grep -qE "$prompt_re" <<<"$s"; then ready=1; break; fi
  sleep 1
done
[[ -n "$ready" ]] || { echo "error: $ready_timeout 秒待っても $pane の入力欄が出ない。投函しない。pane を見てユーザーに相談する" >&2; snap | tail -15 >&2; exit 1; }

# 2. 送って、実行中の表示を待つ
bash "$sender_dir/tmux_send.sh" "$pane" "$msg" >/dev/null
if wait_for "$running_timeout" "$running_re"; then echo "dispatched to $pane(処理の開始を確かめた)"; exit 0; fi

# 3. 1 回だけ立て直す
if tr -d '[:space:]' <<<"$(snap | tail -15)" | grep -qF -- "$prefix"; then
  echo "warn: 実行中にならず、本文は画面に残っている。Enter だけを 1 回送り直す" >&2
  tmux send-keys -t "$pane" Enter
else
  echo "warn: 実行中にならず、本文が画面に無い(起動直後に飲まれた)。本文を 1 回だけ送り直す" >&2
  bash "$sender_dir/tmux_send.sh" "$pane" "$msg" >/dev/null
fi
if wait_for "$running_timeout" "$running_re"; then echo "dispatched to $pane(立て直して処理の開始を確かめた)"; exit 0; fi

echo "error: 投函を確かめられない($pane が実行中にならない)。「worker に任せた」と報告しない" >&2
snap | tail -15 >&2
exit 1
