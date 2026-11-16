"""Host-level control state shared across output directories and worktrees."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path


def control_path(kind: str, identity: str) -> Path:
    root = Path(
        os.environ.get("HAI_CONTROL_STATE_DIR") or (Path.home() / ".local/state/harbor-agent-infra")
    )
    key = hashlib.sha256(identity.encode()).hexdigest()
    return root / kind / f"{key}.json"
