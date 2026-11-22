#!/bin/bash
set -euo pipefail
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$repo_root"
# One canonical original directory per harness/provider/repeat; no implicit resume.
exec uv run --locked --python 3.12 python -m scripts.experiments.run_formal_matrix "$@"
