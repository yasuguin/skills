#!/bin/bash
set -u

STATE="${ORPHAN_NOTICE_STATE_DIR:-$HOME/.local/state/agent-doctor}"
# 累積の CPU 時間がこれを超えた孤児だけを見る。待機しているだけの常駐プロセスはほぼ増えない
LIMIT_MINUTES=10
# 同じ内容を並列のセッションごとに繰り返さない
QUIET_MINUTES=360

if [[ -n "${ORPHAN_NOTICE_PS_FILE:-}" ]]; then
  table=$(cat "$ORPHAN_NOTICE_PS_FILE")
else
  table=$(ps -axo pid=,ppid=,uid=,time=,command= 2>/dev/null) || exit 0
fi

# launchd のジョブ（KeepAlive など）は止めても起こし直されるため、孤児の候補から外す
if [[ -n "${ORPHAN_NOTICE_LAUNCHD_FILE:-}" ]]; then
  jobs=$(cat "$ORPHAN_NOTICE_LAUNCHD_FILE")
else
  jobs=$(launchctl list 2>/dev/null) || jobs=""
fi
job_pids=$(awk '$1 ~ /^[0-9]+$/ { printf "%s ", $1 }' <<<"$jobs")

found=$(awk -v me="$(id -u)" -v limit="$LIMIT_MINUTES" -v jobs=" $job_pids" '
  $2 == 1 && $3 == me && index(jobs, " " $1 " ") == 0 {
    # macOS の ps の time は「分:秒.小数」、Linux は「[日-]時:分:秒」
    t = $4; days = 0
    if (index(t, "-")) { split(t, d, "-"); days = d[1]; t = d[2] }
    n = split(t, p, ":")
    minutes = (n == 2) ? p[1] + p[2] / 60 : (days * 24 + p[1]) * 60 + p[2] + p[3] / 60
    command = $0; sub(/^ *[0-9]+ +[0-9]+ +[0-9]+ +[^ ]+ +/, "", command)
    if (minutes >= limit && command ~ /(^|[\/ ])(node|tsx|vite|vitest|bun|deno|python3?|uv|pnpm|playwright|esbuild|next)( |$)/)
      printf "%s\t%d\t%s\n", $1, minutes, substr(command, 1, 120)
  }' <<<"$table")

[[ -n "$found" ]] || exit 0
mkdir -p "$STATE" 2>/dev/null
marker="$STATE/orphan-cpu-notified"
if [[ -n "$(find "$marker" -mmin -"$QUIET_MINUTES" 2>/dev/null)" && "$(cat "$marker")" == "$(cut -f1 <<<"$found")" ]]; then
  exit 0
fi
cut -f1 <<<"$found" >"$marker"

echo "親のセッションが終わった後も CPU を使い続けている開発用プロセスがある（テストや dev server の止め忘れの可能性が高い）。"
echo "最初の返答の最後に、ユーザーへ一覧を示し、ポートを待ち受けていない・作業中でないなら止めてよいかを聞く（自分では kill しない）:"
while IFS=$'\t' read -r pid minutes command; do
  echo "- PID ${pid}（CPU 時間 ${minutes} 分）: \`$command\`"
done <<<"$found"
echo "止めるコマンド: \`kill $(cut -f1 <<<"$found" | paste -sd' ' -)\`（SIGTERM で終わらなければ kill -9）"
