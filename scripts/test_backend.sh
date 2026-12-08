#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_root="$(cd -- "$script_dir/.." && pwd)"
python="$HOME/.venvs/netscope/bin/python"

if [[ ! -x "$python" ]]; then
    printf 'Linux Python environment not found at %s\n' "$python" >&2
    printf 'Create it with: python3 -m venv ~/.venvs/netscope\n' >&2
    exit 1
fi

"$python" -m unittest discover \
    -s "$repo_root/backend/tests" \
    -t "$repo_root/backend" \
    -v
