#!/usr/bin/env bash
# 報告を済ませた worker の pane を閉じる。worker が作業中なら閉じない。
#   close_worker_pane.sh <worker-pane>
# 報告のあとでユーザーが worker の pane へ直接続きを頼み、worker がそれを作業していることがある。
# 報告が届いたことだけを根拠に閉じると、その作業ごと消える(2026-12-01、画像の第二案を描いている最中の codex を閉じた)。
# 作業中かの判定は dispatch_task.sh と同じ: Herdr は agent_status、tmux は画面の実行中の表示。
# 終了コード: 0 閉じた(既に無いときも) / 1 作業中なので閉じない(pane を見てユーザーに確かめる) / 2 使い方・自分の pane
set -euo pipefail
[[ $# -eq 1 && -n "$1" ]] || { echo "usage: close_worker_pane.sh <worker-pane>" >&2; exit 2; }
pane="$1"
running_re="${AGENT_ORCHESTRATE_RUNNING_RE:-Working|esc to interrupt|esc to cancel}"

if [[ "$pane" != %* ]]; then
  [[ "$pane" != "${HERDR_PANE_ID:-}" ]] || { echo "error: $pane は自分の pane。閉じない" >&2; exit 2; }
  info=$(herdr pane get "$pane" 2>/dev/null) || { echo "closed: $pane は既に無い"; exit 0; }
  status=$(jq -r '.result.pane.agent_status // "unknown"' <<<"$info")
  if [[ "$status" == working ]]; then
    echo "error: $pane は作業中(agent_status=working)。報告のあとに pane で直接頼まれた作業かもしれないので閉じない" >&2
    exit 1
  fi
  herdr pane close "$pane"
  echo "closed: $pane"
  exit 0
fi

[[ "$pane" != "${TMUX_PANE:-}" ]] || { echo "error: $pane は自分の pane。閉じない" >&2; exit 2; }
snap=$(tmux capture-pane -p -t "$pane" 2>/dev/null) || { echo "closed: $pane は既に無い"; exit 0; }
if grep -qE "$running_re" <<<"$snap"; then
  echo "error: $pane は作業中(画面に実行中の表示がある)。報告のあとに pane で直接頼まれた作業かもしれないので閉じない" >&2
  tail -8 <<<"$snap" >&2
  exit 1
fi
tmux kill-pane -t "$pane"
echo "closed: $pane"
