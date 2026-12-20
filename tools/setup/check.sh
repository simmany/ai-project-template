#!/bin/sh
set -eu
printf '%-12s %s\n' TOOL PATH
for program in git python3 python py uv node bun claude codex gemini antigravity agy
do
    found=$(command -v "$program" 2>/dev/null || true)
    printf '%-12s %s\n' "$program" "${found:-not found}"
done
printf '%s\n' 'Path lookup only. Optional commands may be absent.'
