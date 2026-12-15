#!/bin/bash
input=$(cat)

# DIR goes last so a "|" in the path can't shift the other fields.
IFS='|' read -r MODEL EFFORT AGENT CTX_PCT FIVE_PCT FIVE_RESET WEEK_PCT WEEK_RESET DIR < <(echo "$input" | jq -r '[
    .model.display_name,
    (.effort.level // ""),
    (.agent.name // ""),
    (.context_window.used_percentage // 0 | floor),
    (.rate_limits.five_hour.used_percentage // "" | if . == "" then . else floor end),
    (.rate_limits.five_hour.resets_at // ""),
    (.rate_limits.seven_day.used_percentage // "" | if . == "" then . else floor end),
    (.rate_limits.seven_day.resets_at // ""),
    .workspace.current_dir
] | map(tostring) | join("|")')

BOLD=$'\033[1m'
DIM=$'\033[2m'
CYAN=$'\033[36m'
PURPLE=$'\033[35m'
YELLOW=$'\033[33m'
GREEN=$'\033[32m'
RESET=$'\033[0m'

RED_INDEX=1
GREEN_INDEX=2
YELLOW_INDEX=3
TRACK_INDEX=238
FILL_CHAR='━'
EMPTY_CHAR='─'
BAR_WIDTH=10
WARN_PCT=70
CRIT_PCT=90
SECONDS_PER_DAY=86400
SECONDS_PER_HOUR=3600
NOW=$(date +%s)

SEP="${DIM}·${RESET}"

fg() { printf '\033[38;5;%dm' "$1"; }

level_index() {
    if [ "$1" -ge "$CRIT_PCT" ]; then echo "$RED_INDEX"
    elif [ "$1" -ge "$WARN_PCT" ]; then echo "$YELLOW_INDEX"
    else echo "$GREEN_INDEX"; fi
}

filled_cells() {
    local cells=$(($1 * BAR_WIDTH / 100))
    [ "$cells" -gt "$BAR_WIDTH" ] && cells=$BAR_WIDTH
    echo "$cells"
}

meter() {
    local pct=$1 filled fill track color
    filled=$(filled_cells "$pct")
    printf -v fill "%${filled}s" ''
    printf -v track "%$((BAR_WIDTH - filled))s" ''
    color=$(fg "$(level_index "$pct")")
    printf '%s' "${color}${fill// /$FILL_CHAR}$(fg "$TRACK_INDEX")${track// /$EMPTY_CHAR}${RESET} ${color}${pct}%${RESET}"
}

time_until() {
    local left=$(($1 - NOW)) days hours minutes
    [ "$left" -le 0 ] && return
    days=$((left / SECONDS_PER_DAY))
    hours=$((left % SECONDS_PER_DAY / SECONDS_PER_HOUR))
    minutes=$((left % SECONDS_PER_HOUR / 60))
    if [ "$days" -gt 0 ]; then printf '%dd%dh' "$days" "$hours"
    elif [ "$hours" -gt 0 ]; then printf '%dh%02dm' "$hours" "$minutes"
    else printf '%dm' "$minutes"; fi
}

limit_segment() {
    local label=$1 pct=$2 reset=$3 left
    [ -z "$pct" ] && return
    left=$(time_until "$reset")
    printf '%s %s' "${DIM}${label}${RESET}" "$(fg "$(level_index "$pct")")${pct}%${RESET}"
    [ -n "$left" ] && printf ' %s' "${DIM}(${left})${RESET}"
}

if [[ "$(uname)" == "Darwin" ]]; then
    CACHE_FILE="/tmp/statusline-git-cache-$(echo "$DIR" | md5 -q)"
else
    CACHE_FILE="/tmp/statusline-git-cache-$(echo "$DIR" | md5sum | cut -d' ' -f1)"
fi
CACHE_MAX_AGE=5  # seconds

cache_is_stale() {
    [ ! -f "$CACHE_FILE" ] || \
    # stat -f %m is macOS, stat -c %Y is Linux
    [ $((NOW - $(stat -f %m "$CACHE_FILE" 2>/dev/null || stat -c %Y "$CACHE_FILE" 2>/dev/null || echo 0))) -gt $CACHE_MAX_AGE ]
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

GIT_INFO=""
if [ -n "$BRANCH" ]; then
    GIT_STATUS=""
    [ "$STAGED" -gt 0 ] 2>/dev/null && GIT_STATUS=" ${GREEN}+$STAGED${RESET}"
    [ "$MODIFIED" -gt 0 ] 2>/dev/null && GIT_STATUS="$GIT_STATUS ${YELLOW}~$MODIFIED${RESET}"
    [ -z "$GIT_STATUS" ] && GIT_STATUS=" ${DIM}✓${RESET}"
    GIT_INFO=" ${SEP} ${BOLD}${GREEN}$BRANCH${RESET}${GIT_STATUS}"
fi

CTX_INFO=" ${SEP} ${DIM}ctx${RESET} $(meter "$CTX_PCT")"
FIVE_INFO=$(limit_segment 5h "$FIVE_PCT" "$FIVE_RESET")
WEEK_INFO=$(limit_segment 7d "$WEEK_PCT" "$WEEK_RESET")
USAGE_INFO="${FIVE_INFO}${FIVE_INFO:+${WEEK_INFO:+ $SEP }}${WEEK_INFO}"

EFFORT_INFO="${EFFORT:+ ${DIM}${EFFORT}${RESET}}"
AGENT_INFO="${AGENT:+ ${SEP} ${BOLD}${YELLOW}${AGENT}${RESET}}"

printf '%s\n' "${BOLD}${CYAN}${MODEL}${RESET}${EFFORT_INFO}${AGENT_INFO} ${SEP} ${BOLD}${PURPLE}${DIR##*/}${RESET}${GIT_INFO}${CTX_INFO}"
[ -n "$USAGE_INFO" ] && printf '%s\n' "$USAGE_INFO"
