#!/usr/bin/env bash
# Install an idempotent project-local Bash venv activation hook.
{ set +x; } 2>/dev/null
set -eu
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
activate="$root/.venv/bin/activate"
marker='# math-videos automatic logging hook'
if [[ ! -f "$activate" || ! -x "$root/.venv/bin/python" ]]; then
    printf 'Create the project .venv before installing automatic logging.\n' >&2
    exit 1
fi
mkdir -p "$root/.tmp"
if ! grep -Fxq -- "$marker" "$activate"; then
    cp -p -- "$activate" "$root/.tmp/activate.before-auto-log"
    cat >> "$activate" <<'HOOK'

# math-videos automatic logging hook
if [ -n "${BASH_VERSION:-}" ] && [ -f "$VIRTUAL_ENV/../scripts/auto_log.sh" ]; then
    . "$VIRTUAL_ENV/../scripts/auto_log.sh"
fi
HOOK
    printf 'Automatic project logging installed.\n'
else
    printf 'Automatic project logging already installed.\n'
fi
printf 'Activate with: source .venv/bin/activate\n'
