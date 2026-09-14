#!/usr/bin/env bash
# PreToolUse hook for Bash. Forces a permission prompt for commands that
# publish work: git commit, git push, gh pr create, gh pr merge. Matches
# anywhere in the command so chained or -C forms are caught too.

cmd="$(jq -r '.tool_input.command // empty')"

pattern='(^|[^[:alnum:]_])(git[[:space:]]+([^;&|[:space:]]+[[:space:]]+)*(commit|push)([[:space:]]|$)|gh[[:space:]]+pr[[:space:]]+(create|merge)([[:space:]]|$))'

if printf '%s' "$cmd" | grep -Eq "$pattern"; then
  jq -n '{
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: "ask",
      permissionDecisionReason: "Commits, pushes, and PRs need explicit approval."
    }
  }'
fi

exit 0
