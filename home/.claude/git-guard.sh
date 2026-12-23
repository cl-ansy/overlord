#!/usr/bin/env bash
# PreToolUse hook for Bash. Denies commits and PRs that carry a Claude
# attribution line, since the attribution setting only stops Claude Code from
# asking for one, not the model from typing it. Then forces a permission prompt
# for commands that publish work: git push, gh pr create, gh pr merge. Commits
# are local and allowed. The publish pattern matches anywhere in the command so
# chained or -C forms are caught too.

input="$(cat)"
cmd="$(jq -r '.tool_input.command // empty' <<<"$input")"

decide() {
  jq -n --arg d "$1" --arg r "$2" '{
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: $d,
      permissionDecisionReason: $r
    }
  }'
  exit 0
}

# A command word: the start of a line or after ; & | ` ( or {, behind optional
# shell keywords and VAR=value assignments. Searching for "git commit" passes.
lead='(^|[;&|`({])[[:space:]]*((then|do|else)[[:space:]]+)?([A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*[[:space:]]+)*'
word="(\"[^\"]*\"|'[^']*'|[^[:space:];&|)]+)"
option="(-[cCR][[:space:]]+${word}|-[^[:space:]]+)[[:space:]]+"
writes_message="${lead}(git[[:space:]]+(${option})*commit|gh[[:space:]]+pr[[:space:]]+(${option})*(create|new|edit))([[:space:]]|\$)"

# Claude alone, Claude and a model name, or any anthropic.com address, so a
# person called Claude still gets their credit.
attribution="Generated with \[?Claude Code|Co-Authored-By:[[:space:]]*(Claude([[:space:]]+(Code|Opus|Sonnet|Haiku|Fable)[^<\"']*)?[[:space:]]*([<\"'\\]|\$)|[^<]*<[^>]*@anthropic\.com>)"

message_files() {
  local cwd path
  cwd="$(jq -r '.cwd // empty' <<<"$input")"
  grep -oE "[[:space:]](--body-file|--file|-[A-Za-z]*F)([[:space:]]+|=)?${word}" <<<"$cmd" |
    sed -E "s/^[[:space:]](--body-file|--file|-[A-Za-z]*F)([[:space:]]+|=)?//; s/^[\"']//; s/[\"']\$//" |
    while IFS= read -r path; do
      path="${path/#\~\//$HOME/}"
      path="${path/#\$HOME\//$HOME/}"
      path="${path/#\$TMPDIR\//${TMPDIR:-/tmp}/}"
      [[ "$path" == /* ]] || path="$cwd/$path"
      [[ -f "$path" ]] && printf '%s\n' "$path"
    done
}

if grep -Eq "$writes_message" <<<"$cmd"; then
  reason="No Claude attribution on commits or PRs: the user has it turned off. Take out the Co-Authored-By or Generated with line and run it again."
  grep -Eiq "$attribution" <<<"$cmd" && decide deny "$reason"
  while IFS= read -r file; do
    grep -Eiq "$attribution" -- "$file" && decide deny "$reason"
  done < <(message_files)
fi

publishes='(^|[^[:alnum:]_])(git[[:space:]]+([^;&|[:space:]]+[[:space:]]+)*push([[:space:]]|$)|gh[[:space:]]+pr[[:space:]]+(create|merge)([[:space:]]|$))'

if grep -Eq "$publishes" <<<"$cmd"; then
  decide ask "Pushes and PRs need explicit approval."
fi

exit 0
