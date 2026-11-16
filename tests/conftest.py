"""Keep tests from reading or consuming the live experiment approval registry."""
import pytest


@pytest.fixture(autouse=True)
def isolated_control_state(tmp_path, monkeypatch):
    monkeypatch.setenv("HAI_CONTROL_STATE_DIR", str(tmp_path / "control-state"))
