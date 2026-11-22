"""Repository script entry points remain usable after directory organization."""

from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PYTHON_MODULES = sorted(
    ".".join(path.relative_to(ROOT).with_suffix("").parts)
    for path in (ROOT / "scripts").rglob("*.py")
    if not path.name.startswith("_")
)


@pytest.mark.parametrize("module", PYTHON_MODULES)
def test_python_entrypoint_help_from_repository_root(module):
    result = subprocess.run(
        [sys.executable, "-B", "-m", module, "--help"],
        cwd=ROOT,
        env={
            **os.environ,
            "PYTHONDONTWRITEBYTECODE": "1",
            "LITELLM_LOCAL_MODEL_COST_MAP": "True",
        },
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "usage:" in result.stdout.lower()


@pytest.mark.parametrize(
    "script,executable,module,extra",
    [
        ("setup/build_agent_image.sh", "uv", "scripts.setup.build_agent_image", []),
        (
            "experiments/run_formal_experiments.sh",
            "uv",
            "scripts.experiments.run_formal_matrix",
            [],
        ),
        (
            "experiments/run_formal_experiments_interactive.sh",
            "uv",
            "scripts.experiments.run_formal_matrix",
            ["--interactive"],
        ),
        ("validation/build_test_image.sh", "docker", None, []),
    ],
)
def test_shell_entrypoint_resolves_root_and_forwards_arguments(
    tmp_path, script, executable, module, extra,
):
    binary_dir = tmp_path / "bin"
    binary_dir.mkdir()
    program = "import json,os,sys; print(json.dumps({'cwd':os.getcwd(),'args':sys.argv[1:]}))"
    stub = binary_dir / executable
    stub.write_text(
        f"#!/bin/sh\nexec {shlex.quote(sys.executable)} -B -c {shlex.quote(program)} \"$@\"\n"
    )
    stub.chmod(0o755)
    arguments = ["--help", "argument with spaces"] if module else []
    result = subprocess.run(
        ["bash", str(ROOT / "scripts" / script), *arguments],
        cwd=tmp_path,
        env={**os.environ, "PATH": f"{binary_dir}:/usr/bin:/bin"},
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    call = json.loads(result.stdout)
    assert Path(call["cwd"]).resolve() == ROOT.resolve()
    expected = (
        ["run", "--locked", "--python", "3.12", "python", "-m", module, *extra, *arguments]
        if module
        else [
            "build", "--tag", "hai-fake-agent:acceptance",
            str(ROOT / "tests/fixtures/fake-agent/task/environment"),
        ]
    )
    assert call["args"] == expected
