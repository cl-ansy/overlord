#!/usr/bin/env bash
# PreToolUse hook for Bash. Appends the URLs of every curl command to
# ~/.claude/curl-urls.log as tab-separated timestamp, working directory and
# URL, so curl can run without a prompt and still leave a trail. A curl with
# no http(s) URL in it logs the whole command instead.

log="${HOME}/.claude/curl-urls.log"
input="$(cat)"
cmd="$(jq -r '.tool_input.command // empty' <<<"$input")"

printf '%s' "$cmd" | grep -Eq '(^|[^[:alnum:]_-])curl([[:space:]]|$)' || exit 0

cwd="$(jq -r '.cwd // empty' <<<"$input")"
timestamp="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
urls="$(printf '%s' "$cmd" | grep -Eo "https?://[^[:space:]\"'<>|;)]+")"

if [ -z "$urls" ]; then
  urls="(no url) $(printf '%s' "$cmd" | tr '\n\t' '  ')"
fi

while IFS= read -r url; do
  printf '%s\t%s\t%s\n' "$timestamp" "$cwd" "$url" >> "$log"
done <<<"$urls"

exit 0
