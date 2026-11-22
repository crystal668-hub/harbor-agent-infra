import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "slot_waiter",
    Path(__file__).resolve().parents[1] / "scripts/wait_timeout_slot_after_executor.py",
)
waiter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(waiter)


def preview():
    return {
        "slots_to_start": 1,
        "slots": {
            "target": {"status": "engineering_approved", "next_ordinal": 3},
            "done": {"status": "completed", "next_ordinal": None},
            "failed_predecessor": {"status": "review", "next_ordinal": None},
        },
    }


def test_only_target_retries_even_if_codex_requires_review():
    assert waiter.validate_dispatch(preview(), "target", 3)


@pytest.mark.parametrize("change", ["extra", "wrong_ordinal", "unapproved", "count"])
def test_rejects_broader_or_unapproved_dispatch(change):
    p = preview()
    if change == "extra":
        p["slots"]["other"] = {"status": "pending", "next_ordinal": 1}
    elif change == "wrong_ordinal":
        p["slots"]["target"]["next_ordinal"] = 2
    elif change == "unapproved":
        p["slots"]["target"]["status"] = "review"
    else:
        p["slots_to_start"] = 2
    with pytest.raises(ValueError):
        waiter.validate_dispatch(p, "target", 3)


def test_closed_target_never_restarts():
    p = preview()
    p["slots"]["target"] = {"status": "completed", "next_ordinal": None}
    assert not waiter.validate_dispatch(p, "target", 3)
