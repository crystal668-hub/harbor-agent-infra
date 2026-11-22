#!/bin/bash
set -euo pipefail
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$repo_root"
exec uv run --locked --python 3.12 python -m scripts.experiments.run_formal_matrix --interactive "$@"
