#!/usr/bin/env bash
# Run from the repository root, log stdout and stderr, preserve failure status.
# Disable inherited/explicit Bash xtrace without printing the disable command.
{ set +x; } 2>/dev/null
set -u
copy=0
if [[ ${1:-} == --copy ]]; then
    copy=1
    shift
fi
if (( $# == 0 )); then
    printf 'Usage: %s [--copy] COMMAND [ARG ...]\n' "$0" >&2
    exit 2
fi
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)" || exit 1
cd -- "$root" || exit 1
mkdir -p .tmp || exit 1
log="$root/.tmp/temp.txt"
"$@" 2>&1 | tee -- "$log"
statuses=("${PIPESTATUS[@]}")
if (( statuses[1] != 0 )); then
    printf '\nLog write failed: %s\n' "$log" >&2
else
    printf '\nLog saved: %s\n' "$log" >&2
    if (( copy )); then
        copied=0
        if [[ -n ${WAYLAND_DISPLAY:-} ]] && command -v wl-copy >/dev/null 2>&1; then
            if wl-copy < "$log"; then copied=1; fi
        fi
        if (( ! copied )) && [[ -n ${DISPLAY:-} ]] && command -v xclip >/dev/null 2>&1; then
            if xclip -selection clipboard < "$log"; then copied=1; fi
        fi
        if (( copied )); then
            printf 'Log copied to clipboard.\n' >&2
        else
            printf 'Clipboard unavailable; open the saved log instead.\n' >&2
        fi
    fi
fi
if (( statuses[0] != 0 )); then
    exit "${statuses[0]}"
fi
exit "${statuses[1]}"
