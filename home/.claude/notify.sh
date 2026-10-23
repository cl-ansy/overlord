#!/usr/bin/env bash
# Desktop notification for Claude Code's Notification hook (macOS + Linux).
#
# Reads the hook payload (JSON) on stdin. Claude Code's own messages are generic
# ("Claude needs your input"), so for an idle prompt the body is the first line
# of Claude's last message, which is the actual question being asked. The title
# names the project (cwd basename) so parallel sessions are distinguishable.
#
# NOTIFY_DRY_RUN=1 prints what would be sent instead of sending it.

# Inside a tuios pane the daemon's after-agent-state hook notifies instead
# (~/.config/tuios/hooks/agent-alert.sh), so don't notify twice.
[ "${TUIOS_ENV:-}" = "1" ] && exit 0

payload="$(cat)"
field() { printf '%s' "$payload" | jq -r "$1 // empty" 2>/dev/null; }

type="$(field .notification_type)"
message="$(field .message)"
cwd="$(field .cwd)"
transcript="$(field .transcript_path)"
session="$(field .session_id)"

project="${cwd##*/}"
title="Claude Code"
[ -n "$project" ] && title="Claude Code · $project"

case "$type" in
  permission_prompt)   subtitle="Permission needed" ;;
  elicitation_dialog)  subtitle="Question" ;;
  idle_prompt)         subtitle="Waiting for you" ;;
  *)                   subtitle="" ;;
esac

# Claude's last message, first non-empty line. Only the tail of the transcript
# is read so this stays cheap on long sessions; a cut first line is tolerated.
last_assistant_line() {
  [ -n "$transcript" ] && [ -f "$transcript" ] || return
  tail -c 400000 "$transcript" | jq -Rrs '
    [ split("\n")[] | fromjson?
      | select(.type == "assistant")
      | .message.content
      | if type == "array" then (map(select(.type == "text") | .text) | join("\n")) else . end
      | select(length > 0) ]
    | last // ""
    | split("\n") | map(select(test("\\S"))) | .[0] // ""
    | gsub("^[#*>\\s-]+"; "")
  ' 2>/dev/null
}

body="$message"
if [ "$type" = "idle_prompt" ] || [ -z "$body" ]; then
  line="$(last_assistant_line)"
  [ -n "$line" ] && body="$line"
fi
[ -z "$body" ] && body="Claude needs your attention"
[ "${#body}" -gt 160 ] && body="${body:0:157}..."

if [ -n "${NOTIFY_DRY_RUN:-}" ]; then
  printf 'title:    %s\nsubtitle: %s\nbody:     %s\n' "$title" "$subtitle" "$body"
  exit 0
fi

if command -v terminal-notifier >/dev/null 2>&1; then
  # -group replaces the previous notification from the same session instead of stacking.
  terminal-notifier -title "$title" ${subtitle:+-subtitle "$subtitle"} -message "$body" \
    ${session:+-group "claude-$session"} >/dev/null 2>&1
elif command -v osascript >/dev/null 2>&1; then
  safe_body="${body//\\/}"; safe_body="${safe_body//\"/}"
  safe_title="${title//\"/}"
  osascript -e "display notification \"$safe_body\" with title \"$safe_title\"${subtitle:+ subtitle \"$subtitle\"}" >/dev/null 2>&1
elif command -v notify-send >/dev/null 2>&1; then
  notify-send "$title" "${subtitle:+$subtitle: }$body"
fi

exit 0
