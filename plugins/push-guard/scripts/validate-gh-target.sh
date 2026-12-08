#!/bin/bash
# PreToolUse hook (matcher: Bash): gh の書き込み(issue・PR・release・label を作る・書き換える・閉じる)は、
# 向き先が自分の repo だと決められるときだけ通す。
#
# gh は既定の repo（gh repo set-default）が無いと upstream の remote を選ぶ。その選び方は help に書かれていないので当てにしない。
# 他人の公開 repo に出た issue は、作った本人でも消せない。
# macOS 標準の bash 3.2 で動くよう、bash 4 以降の構文は使わない。

DECISION="${1:-ask}"
INPUT=$(cat)
COMMAND=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty' 2>/dev/null)
CWD=$(printf '%s' "$INPUT" | jq -r '.cwd // empty' 2>/dev/null)
# 自分の owner（GitHub のユーザー名・組織名）を 1 行に 1 つ書く。無ければ、gh の書き込みはどれも確認に回る。
OWNERS="${GH_WRITE_OWNERS:-$HOME/.claude/gh-write-owners.txt}"

WRITE='(^|[[:space:];&|(])gh[[:space:]]+(issue|pr|release|label)[[:space:]]+(create|comment|edit|close|reopen|delete|transfer|lock|unlock|pin|unpin|merge|review|ready|upload|develop)([[:space:]]|$)'

# 引用符の中身を外してから見る(本文に書いた gh や -R で判定が動いていた)。strip-shell-literals.pl は validate-push.sh と同じ。
HOOK_DIR="$(cd "$(dirname "$0")" && pwd)"
STRIP_LITERALS="$HOOK_DIR/strip-shell-literals.pl"
MATCH=$(printf '%s' "$COMMAND" | perl "$STRIP_LITERALS" 2>/dev/null) || MATCH="$COMMAND"
[ -n "$MATCH" ] || MATCH="$COMMAND"
printf '%s' "$MATCH" | grep -Eq "$WRITE" || exit 0

slug_of_url() {
  # git@host:owner/repo.git・https://host/owner/repo・ssh://git@host/owner/repo を owner/repo にそろえる。
  printf '%s' "$1" | sed -E 's#\.git$##; s#^.*[:/]([^/:]+/[^/]+)$#\1#'
}

# gh の書き込みは 1 本ずつ、その中の -R を読む(別の書き込みの -R を流用すると、-R 無しの 2 本目が upstream に向く)。
# 1 本だけで -R が無いときに限り、cwd の既定の repo・ただ 1 つの remote で決める。
WRITE_SEGMENT='(^|[[:space:];&|(])gh[[:space:]]+(issue|pr|release|label)[[:space:]]+(create|comment|edit|close|reopen|delete|transfer|lock|unlock|pin|unpin|merge|review|ready|upload|develop)($|[[:space:]][^;&|]*)'
SEGMENTS=$(printf '%s' "$MATCH" | grep -oE "$WRITE_SEGMENT")
SLUG=""
HOW="-R の指定"
owned() { [ -f "$OWNERS" ] && grep -v '^#' "$OWNERS" | grep -Fxq -- "${1%%/*}"; }
repo_of_segment() {
  V=$(printf '%s' "$1" | grep -oE '(-R|--repo)([[:space:]]+|=)[^[:space:];&|]+' | tail -n 1 | sed -E 's#^(-R|--repo)([[:space:]]+|=)##')
  # -R $R・-R ${R} は、同じコマンドの引用符なしの代入 R=<owner>/<repo> で決める。値の違う代入が 2 つ以上なら決めない。
  NAME=$(printf '%s' "$V" | sed -nE 's#^\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?$#\1#p')
  if [ -n "$NAME" ]; then
    V=$(printf '%s' "$MATCH" | grep -oE "(^|[[:space:];&|(])$NAME=[^[:space:];&|]+" | sed -E "s#^.*$NAME=##" | sort -u)
    [ "$(printf '%s\n' "$V" | wc -l | tr -d ' ')" = "1" ] || V=""
    case "$V" in *'$'*|*'`'*) V="" ;; esac
  fi
  slug_of_url "$V"
}
# 2 本以上でも、どの書き込みにも自分の repo への -R があれば、向き先はすべて決まっているので通す。
# 1 本でも -R が無ければ向き先を決めず、他人の repo があればその repo を示して確認に回す。
if [ "$(printf '%s\n' "$SEGMENTS" | wc -l | tr -d ' ')" != "1" ]; then
  ALL_OWNED=1
  while IFS= read -r SEG; do
    S=$(repo_of_segment "$SEG")
    if [ -z "$S" ]; then SLUG=""; ALL_OWNED=0; break; fi
    owned "$S" || { SLUG="$S"; ALL_OWNED=0; }
  done <<EOF
$SEGMENTS
EOF
  [ "$ALL_OWNED" = 1 ] && exit 0
fi
if [ "$(printf '%s\n' "$SEGMENTS" | wc -l | tr -d ' ')" = "1" ]; then
  SLUG=$(repo_of_segment "$SEGMENTS")

  if [ -z "$SLUG" ] && printf '%s' "$MATCH" | grep -Eq '^[[:space:]]*gh[[:space:]][^;&|]*$' && [ -n "$CWD" ]; then
    REMOTE=$(git -C "$CWD" config --get-regexp '^remote\..*\.gh-resolved$' 2>/dev/null | awk '$2 == "base" { sub(/^remote\./, "", $1); sub(/\.gh-resolved$/, "", $1); print $1; exit }')
    HOW="gh repo set-default の既定"
    if [ -z "$REMOTE" ] && [ "$(git -C "$CWD" remote 2>/dev/null | wc -l | tr -d ' ')" = "1" ]; then
      REMOTE=$(git -C "$CWD" remote)
      HOW="ただ 1 つの remote"
    fi
    [ -n "$REMOTE" ] && SLUG=$(slug_of_url "$(git -C "$CWD" remote get-url "$REMOTE" 2>/dev/null)")
  fi
fi

OWNER="${SLUG%%/*}"
if [ -n "$SLUG" ] && [ -f "$OWNERS" ] && grep -v '^#' "$OWNERS" | grep -Fxq -- "$OWNER"; then
  exit 0
fi

if [ -z "$SLUG" ]; then
  WHY="gh の書き込みの向き先を決められません(-R が無く、gh repo set-default の既定も無く、remote が複数あるか、cd などとつないでいます)。gh は既定が無いと upstream の remote を選びます。-R <owner>/<repo> を付けてください。"
else
  WHY="gh の書き込みの向き先 $SLUG($HOW)は自分の repo($OWNERS)ではありません。他人の repo に書いたものは消せないので、ユーザーの承認を取ってから実行します。"
fi
if [ "$DECISION" = "deny" ]; then
  WHY="$WHY 必要ならユーザーに \`! gh ...\` の実行を頼んでください。"
fi
jq -n --arg decision "$DECISION" --arg reason "$WHY" '{hookSpecificOutput: {hookEventName: "PreToolUse",
  permissionDecision: $decision, permissionDecisionReason: $reason}}'
exit 0
