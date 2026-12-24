#!/usr/bin/env bash
# PreToolUse hook for Bash. Denies commits and PRs that carry a Claude
# attribution line, since the attribution setting only stops Claude Code from
# asking for one, not the model from typing it. Then forces a permission prompt
# for commands that publish work: git push, gh pr create, gh pr merge. The one
# exception is a plain push of a feature branch from its own linked worktree.
# Commits are local and allowed. The publish pattern matches anywhere in the
# command so chained or -C forms are caught too.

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

# Only a push this can read in full passes: an optional cd, one git push with
# plain arguments, and nothing chained after it. Anything else prompts.
is_feature_push() {
  local plain="^(cd[[:space:]]+(${word})[[:space:]]*&&[[:space:]]*)?git[[:space:]]+(-C[[:space:]]+(${word})[[:space:]]+)?push(([[:space:]]+[A-Za-z0-9_./:=@+-]+)*)([[:space:]]+2>&1)?[[:space:]]*\$"
  local protected='(^|[[:space:]:+/=])(main|master)([[:space:]:]|$)'
  local many_refs='[[:space:]](--(al|br|mi|pru)[a-z]*|\+?:)([[:space:]]|$)'
  local dir step args git_dir common_dir branch target

  [[ "$cmd" != *$'\n'* && "$cmd" =~ $plain ]] || return 1
  local steps=("${BASH_REMATCH[2]}" "${BASH_REMATCH[5]}")
  args="${BASH_REMATCH[7]}"
  [[ "$args" =~ $protected || "$args" =~ $many_refs ]] && return 1

  dir="$(jq -r '.cwd // empty' <<<"$input")"
  for step in "${steps[@]}"; do
    [[ -n "$step" ]] || continue
    [[ "$step" == *[\$\`\\]* ]] && return 1
    step="${step#[\"\']}"
    step="${step%[\"\']}"
    step="${step/#\~\//$HOME/}"
    [[ "$step" == /* ]] || step="$dir/$step"
    dir="$step"
  done

  git_dir="$(git -C "$dir" rev-parse --path-format=absolute --git-dir 2>/dev/null)" || return 1
  common_dir="$(git -C "$dir" rev-parse --path-format=absolute --git-common-dir 2>/dev/null)" || return 1
  [[ "$git_dir" != "$common_dir" ]] || return 1

  branch="$(git -C "$dir" symbolic-ref --quiet --short HEAD)" || return 1
  [[ "$branch" != main && "$branch" != master ]] || return 1
  [[ "$(git -C "$dir" config push.default)" != matching ]] || return 1

  # A worktree made from origin/main can track it, so a bare push may land there.
  target="$(git -C "$dir" rev-parse --symbolic-full-name '@{push}' 2>/dev/null)"
  [[ "$target" != */main && "$target" != */master ]]
}

if grep -Eq "$publishes" <<<"$cmd" && ! is_feature_push; then
  decide ask "PRs, and any push that isn't a plain push of a feature branch from its own worktree, need explicit approval."
fi

exit 0
