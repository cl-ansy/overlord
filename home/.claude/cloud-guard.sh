#!/usr/bin/env bash
# PreToolUse hook for Bash. Denies commands that act on a cloud account by
# hand: deploys, logins, secrets and remote resources on Cloudflare,
# Firebase and Google Cloud. Deploys that CI/CD runs are unaffected; this
# keeps agents from pushing those buttons themselves. Local cf commands
# (dev, build, types, init, a dry-run deploy, local D1) pass.

cmd="$(jq -r '.tool_input.command // empty')"

deny() {
  jq -n --arg r "$1" '{
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: "deny",
      permissionDecisionReason: $r
    }
  }'
  exit 0
}

reason="Cloud account actions (deploys, logins, secrets, remote resources, console settings) are the user's to do. Stop and give them the exact command to run with ! or the console steps, then wait for them to say it's done."

# A command word: the start of the command or after ; & | ( ` or $(, behind
# optional VAR=value assignments and an optional package runner.
lead='(^|[;&|(`]|\$\()[[:space:]]*([A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*[[:space:]]+)*((npx|bunx|pnpx)([[:space:]]+-[^[:space:]]+)*[[:space:]]+|(pnpm|yarn)[[:space:]]+(exec|dlx)[[:space:]]+)?'

if printf '%s' "$cmd" | grep -Eq "${lead}(firebase|firebase-tools|gcloud|gsutil|wrangler)(@[^[:space:]]*)?([[:space:]]|$)"; then
  deny "$reason"
fi

if printf '%s' "$cmd" | grep -Eq "${lead}(pnpm|npm|yarn|bun)([[:space:]]+run)?[[:space:]]+deploy([[:space:]]|$)"; then
  deny "$reason"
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
  deny "$reason"
done < <(printf '%s' "$cmd" | grep -oE "${lead}cf([[:space:]]+[^;&|)\`]*)?([;&|)\`]|$)")

exit 0
