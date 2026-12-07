# Sourced by the local Bash virtual environment activation script.
# Scope automatic logging to normal, noninteractive project module invocations.
if [[ -n ${BASH_VERSION:-} && -n ${VIRTUAL_ENV:-} ]]; then
    if alias python >/dev/null 2>&1 || { declare -F python >/dev/null && [[ -z ${_MATH_VIDEOS_AUTO_LOG_VENV:-} ]]; }; then
        printf 'Automatic logging skipped: existing python alias/function.\n' >&2
    else
        _MATH_VIDEOS_AUTO_LOG_VENV="$VIRTUAL_ENV"
        function python {
            if [[ -n ${VIRTUAL_ENV:-} && "${VIRTUAL_ENV}" == "${_MATH_VIDEOS_AUTO_LOG_VENV:-}" && ${MATH_VIDEOS_AUTO_LOG:-1} != 0 && ${1:-} == -m && ( ${2:-} == pipeline.* || ${2:-} == pytest ) ]]; then
                local root="${VIRTUAL_ENV%/*}"
                bash "$root/scripts/run_logged.sh" --copy "$VIRTUAL_ENV/bin/python" -u "$@"
            else
                command python "$@"
            fi
        }
    fi
fi
