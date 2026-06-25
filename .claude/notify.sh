#!/usr/bin/env bash
# Cross-platform desktop notification for Claude Code hooks (macOS + Linux).
# Reads the hook payload (JSON) on stdin and uses its .message if present,
# otherwise falls back to a generic message.

title="Claude Code"
msg="$(jq -r '.message // empty' 2>/dev/null)"
[ -z "$msg" ] && msg="Claude needs your attention"

if command -v terminal-notifier >/dev/null 2>&1; then
  terminal-notifier -title "$title" -message "$msg"
elif command -v osascript >/dev/null 2>&1; then
  # strip double quotes so the AppleScript string stays valid
  osascript -e "display notification \"${msg//\"/}\" with title \"$title\""
elif command -v notify-send >/dev/null 2>&1; then
  notify-send "$title" "$msg"
fi

exit 0
