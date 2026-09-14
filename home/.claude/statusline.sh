#!/bin/bash
input=$(cat)

IFS=$'\t' read -r MODEL DIR PCT < <(echo "$input" | jq -r '[.model.display_name, .workspace.current_dir, (.context_window.used_percentage // 0 | floor)] | @tsv')

BOLD=$'\033[1m'
DIM=$'\033[2m'
CYAN=$'\033[36m'
PURPLE=$'\033[35m'
YELLOW=$'\033[33m'
GREEN=$'\033[32m'
RED=$'\033[31m'
DARK_GREEN=$'\033[38;5;22m'
RESET=$'\033[0m'

if [ "$PCT" -ge 90 ]; then BAR_COLOR="$RED"
elif [ "$PCT" -ge 70 ]; then BAR_COLOR="$YELLOW"
else BAR_COLOR="$GREEN"; fi

BAR_WIDTH=10
FILLED=$((PCT * BAR_WIDTH / 100))
EMPTY=$((BAR_WIDTH - FILLED))
FILL_CHAR='━'
EMPTY_CHAR='─'
[ "$FILLED" -gt 0 ] && BAR=$(printf "%${FILLED}s" | sed "s/ /$FILL_CHAR/g")
[ "$EMPTY" -gt 0 ] && BAR="${BAR}${DARK_GREEN}$(printf "%${EMPTY}s" | sed "s/ /$EMPTY_CHAR/g")${RESET}"

if [[ "$(uname)" == "Darwin" ]]; then
    CACHE_FILE="/tmp/statusline-git-cache-$(echo "$DIR" | md5 -q)"
else
    CACHE_FILE="/tmp/statusline-git-cache-$(echo "$DIR" | md5sum | cut -d' ' -f1)"
fi
CACHE_MAX_AGE=5  # seconds

cache_is_stale() {
    [ ! -f "$CACHE_FILE" ] || \
    # stat -f %m is macOS, stat -c %Y is Linux
    [ $(($(date +%s) - $(stat -f %m "$CACHE_FILE" 2>/dev/null || stat -c %Y "$CACHE_FILE" 2>/dev/null || echo 0))) -gt $CACHE_MAX_AGE ]
}

if cache_is_stale; then
    if git -C "$DIR" rev-parse --git-dir > /dev/null 2>&1; then
        BRANCH=$(git -C "$DIR" branch --show-current 2>/dev/null)
        STAGED=$(git -C "$DIR" diff --cached --numstat 2>/dev/null | wc -l | tr -d ' ')
        MODIFIED=$(git -C "$DIR" diff --numstat 2>/dev/null | wc -l | tr -d ' ')
        echo "$BRANCH|$STAGED|$MODIFIED" > "$CACHE_FILE"
    else
        echo "||" > "$CACHE_FILE"
    fi
fi

IFS='|' read -r BRANCH STAGED MODIFIED < "$CACHE_FILE"

SEP="${DIM}·${RESET}"

GIT_INFO=""
if [ -n "$BRANCH" ]; then
    GIT_STATUS=""
    [ "$STAGED" -gt 0 ] 2>/dev/null && GIT_STATUS=" ${GREEN}+$STAGED${RESET}"
    [ "$MODIFIED" -gt 0 ] 2>/dev/null && GIT_STATUS="$GIT_STATUS ${YELLOW}~$MODIFIED${RESET}"
    [ -z "$GIT_STATUS" ] && GIT_STATUS=" ${DIM}✓${RESET}"
    GIT_INFO=" ${SEP} ${BOLD}${GREEN}$BRANCH${RESET}${GIT_STATUS}"
fi

printf '%s\n' "${BOLD}${CYAN}${MODEL}${RESET} ${SEP} ${BOLD}${PURPLE}${DIR##*/}${RESET}${GIT_INFO} ${SEP} ${BAR_COLOR}${BAR}${RESET}"
