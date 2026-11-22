"""Wait for an executor to exit, then continue exactly one approved timeout slot."""

from __future__ import annotations

import argparse
import fcntl
import json
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path


def validate_dispatch(preview: dict, slot_id: str, ordinal: int) -> bool:
    """Return False for an already closed target; reject any broader dispatch."""
    target = preview["slots"][slot_id]
    if target["status"] in {"completed", "capability_zero", "engineering_zero", "scoring_zero"}:
        return False
    runnable = {
        sid for sid, state in preview["slots"].items() if state.get("next_ordinal") is not None
    }
    if (
        target["status"] != "engineering_approved"
        or target["next_ordinal"] != ordinal
        or runnable != {slot_id}
        or preview.get("slots_to_start") != 1
    ):
        raise ValueError("Preview must dispatch exactly the approved target and ordinal")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--launch-record", type=Path, required=True)
    parser.add_argument("--slot-id", required=True)
    parser.add_argument("--ordinal", type=int, required=True)
    parser.add_argument("--predecessor-run", required=True)
    parser.add_argument("--audit-dir", type=Path, required=True)
    args = parser.parse_args()
    manifest = args.manifest.resolve(strict=True)
    workspace = Path(__file__).resolve().parents[1]
    audit = args.audit_dir.resolve()
    audit.mkdir(parents=True, exist_ok=True)
    launch = json.loads(args.launch_record.read_text())
    launch_pid = launch["pid"]

    def event(kind: str, **fields) -> None:
        with (audit / "events.jsonl").open("a") as stream:
            stream.write(
                json.dumps({"at": datetime.now(UTC).isoformat(), "event": kind, **fields}) + "\n"
            )

    with (audit / "waiter.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (audit / "launch.json").exists():
            raise ValueError("This waiter has already launched its target")
        event(
            "waiting",
            predecessor_pid=launch_pid,
            target_slot=args.slot_id,
            target_ordinal=args.ordinal,
            manifest=str(manifest),
        )
        try:
            while True:
                processes = subprocess.run(
                    ["ps", "-axo", "pid=,ppid=,command="],
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout
                alive = False
                for line in processes.splitlines():
                    fields = line.strip().split(None, 2)
                    if len(fields) != 3:
                        continue
                    pid, parent = int(fields[0]), int(fields[1])
                    if pid == launch_pid or parent == launch_pid:
                        if "timeout-rerun run" in fields[2] and "manifest.json" in fields[2]:
                            alive = True
                if not alive:
                    break
                time.sleep(20)

            # Reconcile only after the old executor exits. No container or result mutations here.
            from harbor_agent_infra.timeout_rerun.plan import load_plan

            plan = load_plan(manifest)
            if launch["target_run"] != args.predecessor_run:
                raise ValueError("Predecessor launch identity differs from the approved queue")
            result_count = 0
            for job in (manifest.parent / "jobs").glob(args.predecessor_run + "-12h-*"):
                for result in job.glob("*/result.json"):
                    if not json.loads(result.read_text()).get("finished_at"):
                        raise ValueError("Predecessor contains a nonterminal Trial")
                    result_count += 1
            if result_count != launch["target_slots"]:
                raise ValueError("Predecessor Trial count differs from its launch record")
            containers = subprocess.run(
                ["docker", "ps", "--format", "{{.Names}}"],
                capture_output=True,
                text=True,
                timeout=20,
                check=True,
            )
            trial_names = [
                p.name.lower()
                for p in (manifest.parent / "jobs").glob("*/*")
                if p.is_dir() and (p / "config.json").exists()
            ]
            if any(
                name.lower().startswith(trial + "__env-")
                for name in containers.stdout.splitlines()
                for trial in trial_names
            ):
                raise ValueError("An active campaign container remains after executor exit")
            command = [
                "uv",
                "run",
                "--locked",
                "--python",
                "3.12",
                "hai",
                "timeout-rerun",
                "run",
                str(manifest),
            ]
            preview = subprocess.run(
                [*command, "--dry-run"], cwd=workspace, capture_output=True, text=True, check=True
            )
            (audit / "preview.json").write_text(preview.stdout)
            if not validate_dispatch(json.loads(preview.stdout), args.slot_id, args.ordinal):
                event("already_completed")
                return 0
            with (audit / "execution.log").open("ab") as stream:
                child = subprocess.Popen(
                    command,
                    cwd=workspace,
                    stdin=subprocess.DEVNULL,
                    stdout=stream,
                    stderr=subprocess.STDOUT,
                    start_new_session=True,
                )
            record = {
                "pid": child.pid,
                "started_at": datetime.now(UTC).isoformat(),
                "slot_id": args.slot_id,
                "ordinal": args.ordinal,
                "manifest": str(manifest),
                "plan_sha256": plan["plan_sha256"],
            }
            (audit / "launch.json").write_text(json.dumps(record, indent=2) + "\n")
            event("launched", **record)
        except Exception as exc:
            event("blocked", error_type=type(exc).__name__, reason=str(exc))
            raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
