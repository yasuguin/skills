#!/bin/sh
# 案の URL(またはファイルの絶対パス)を、ユーザーの既定のブラウザで開く。
#   open.sh <url | 絶対パス>
# 開く道具は、GRILL_VISUAL_OPENER(使う人が自分の道具を指定する) → macOS の open → Linux の xdg-open → WSL の wslview の順に探す。
# どれも無ければ失敗にせず URL を出す。ユーザーが自分で開けば足りるため(サーバーの起動などは済んでいる)。
[ $# -eq 1 ] || { echo "usage: open.sh <url | 絶対パス>" >&2; exit 2; }
target="$1"
for opener in "${GRILL_VISUAL_OPENER:-}" open xdg-open wslview; do
  [ -n "$opener" ] || continue
  if command -v "$opener" >/dev/null 2>&1; then
    exec "$opener" "$target"
  fi
done
echo "ブラウザを開く道具が見つからないので、次の URL をブラウザで開いてください:"
echo "$target"
