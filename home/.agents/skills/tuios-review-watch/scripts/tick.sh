#!/usr/bin/env bash
# Ticker for the tuios review watch. Runs in its own pane beside the
# orchestrator and asks it to run a tick on an interval. Nothing else.
#
#   tick.sh [window] [interval-seconds]      defaults: watch, 900
#
# `tuios ask-agent` waits while the orchestrator is mid-tick and refuses a pane
# on needs_input, so ticks never pile up and never answer a prompt. A tick the
# orchestrator cannot take (still busy after --ready-timeout) is skipped; the
# next one comes at the next interval.
set -u

window="${1:-watch}"
interval="${2:-900}"
session="${TUIOS_SESSION:?run inside a tuios pane}"

tuios set-window -w "$TUIOS_PANE_ID" --name "ticker: every ${interval}s" >/dev/null 2>&1

while :; do
  sleep "$interval"
  printf '%s tick -> %s\n' "$(date +%H:%M:%S)" "$window"
  tuios ask-agent -s "$session" -w "$window" --from "$TUIOS_PANE_ID" \
    --ready-timeout 60000 --timeout 1200000 --lines 5 'tick' 2>&1 | tail -n 3
done
