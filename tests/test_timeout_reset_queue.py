import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "reset_queue",
    Path(__file__).resolve().parents[1] / "scripts/queue_approved_timeout_attempt_reset.py",
)
queue = importlib.util.module_from_spec(spec)
spec.loader.exec_module(queue)


@pytest.mark.parametrize("artifact_status", [None, "error", "scored", "unexpected"])
def test_error_artifact_is_not_official_score(tmp_path, artifact_status):
    path = tmp_path / "result.json"
    trial = {
        "finished_at": "2026-11-21T00:00:00Z",
        "exception_info": {"exception_type": "NonZeroAgentExitCodeError"},
        "verifier_result": None,
    }
    path.write_text(json.dumps(trial))
    if artifact_status is not None:
        artifact = tmp_path / "verifier/vgb-evaluation.json"
        artifact.parent.mkdir()
        artifact.write_text(json.dumps({"vgb_status": artifact_status}))
    if artifact_status in (None, "error"):
        assert queue.require_unscored_failure(path) == trial
    else:
        with pytest.raises(ValueError):
            queue.require_unscored_failure(path)


def test_scored_trial_cannot_be_reset(tmp_path):
    path = tmp_path / "result.json"
    path.write_text(
        json.dumps(
            {
                "finished_at": "2026-11-21T00:00:00Z",
                "exception_info": {"exception_type": "RuntimeError"},
                "verifier_result": {"rewards": {"vgb_score": 0}},
            }
        )
    )
    with pytest.raises(ValueError):
        queue.require_unscored_failure(path)
