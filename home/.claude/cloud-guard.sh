#!/usr/bin/env bash
# PreToolUse hook for Bash. Asks the user before commands that act on a
# cloud account by hand: deploys, logins, secrets and remote resources on
# Cloudflare, Firebase and Google Cloud. Deploys that CI/CD runs are
# unaffected. It asks rather than denies, so a false positive (a tool name in
# a heredoc or commit message) costs a prompt, not a blocked command. Local
# cf commands (dev, build, types, init, a dry-run deploy, local D1) pass.

cmd="$(jq -r '.tool_input.command // empty')"

ask() {
  jq -n --arg r "$1" '{
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: "ask",
      permissionDecisionReason: $r
    }
  }'
  exit 0
}

reason="Cloud account action (deploy, login, secret or remote resource). Agents don't do these by hand; approve only if this isn't one."

# A command word: the start of a line or after ; & | ` or $(, behind optional
# VAR=value assignments and an optional package runner. A bare ( is left out
# because prose in commit messages and PR bodies is full of them.
lead='(^|[;&|`]|\$\()[[:space:]]*([A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*[[:space:]]+)*((npx|bunx|pnpx)([[:space:]]+-[^[:space:]]+)*[[:space:]]+|(pnpm|yarn)[[:space:]]+(exec|dlx)[[:space:]]+)?'

if printf '%s' "$cmd" | grep -Eq "${lead}(firebase|firebase-tools|gcloud|gsutil|wrangler)(@[^[:space:]]*)?([[:space:]]|$)"; then
  ask "$reason"
fi

if printf '%s' "$cmd" | grep -Eq "${lead}(pnpm|npm|yarn|bun)([[:space:]]+run)?[[:space:]]+deploy([[:space:]]|$)"; then
  ask "$reason"
fi

while IFS= read -r call; do
  args="$(printf '%s' "$call" | sed -E 's/^.*(^|[^[:alnum:]_-])cf([[:space:]]+|$)//')"
  read -r first second _ <<<"$args"
  case "$first" in
    ''|dev|build|init|types|help|--help|-h|--version|-v) continue ;;
    workers) [[ "$second" == "types" ]] && continue ;;
    deploy) [[ "$args" =~ (^|[[:space:]])--dry-run([[:space:]=]|$) ]] && continue ;;
    d1) [[ "$args" =~ (^|[[:space:]])--local([[:space:]]|$) ]] && continue ;;
  esac
  ask "$reason"
done < <(printf '%s' "$cmd" | grep -oE "${lead}cf([[:space:]]+[^;&|)\`]*)?([;&|)\`]|$)")

exit 0
