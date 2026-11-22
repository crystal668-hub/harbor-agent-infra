"""Continue a frozen timeout campaign after a specifically identified live batch ends."""

from __future__ import annotations

import argparse
import fcntl
import json
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path


def process_command(pid: int) -> str | None:
    result = subprocess.run(["ps", "-p", str(pid), "-o", "command="],
                            capture_output=True, text=True, check=False)
    if result.returncode:
        return None
    command = result.stdout.strip()
    return command or None


def active_batch_containers(job_dir: Path, names: list[str]) -> list[str]:
    trial_names = [p.name.lower() for p in job_dir.iterdir()
                   if p.is_dir() and (p / "config.json").is_file()]
    return [name for name in names if any(
        name == trial or name.startswith(trial + "__") for trial in trial_names
    )]


def active_campaign_containers(campaign_root: Path, names: list[str]) -> list[str]:
    active = []
    for job_dir in (campaign_root / "jobs").iterdir():
        if job_dir.is_dir():
            active.extend(active_batch_containers(job_dir, names))
    return sorted(set(active))


def active_agent_processes(container: str) -> list[str]:
    result = subprocess.run(["docker", "exec", container, "ps", "-eo", "pid=,comm="],
                            capture_output=True, text=True, timeout=15, check=True)
    active = []
    for line in result.stdout.splitlines():
        fields = line.split(None, 1)
        if len(fields) != 2:
            continue
        pid, command = int(fields[0]), fields[1].rsplit("/", 1)[-1]
        if pid == 1 or command in {"sleep", "ps", "sh"}:
            continue
        active.append(line.strip())
    return active


def continuation_ready(*, executor_alive: bool, batch_finished: bool,
                       active_containers: list[str]) -> bool:
    return not executor_alive and not active_containers and batch_finished


def write_event(path: Path, event: str, **fields) -> None:
    with path.open("a") as stream:
        stream.write(json.dumps({"at": datetime.now(UTC).isoformat(),
                                 "event": event, **fields}) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--batch-job", required=True, type=Path)
    parser.add_argument("--launch-record", required=True, type=Path)
    parser.add_argument("--audit-dir", required=True, type=Path)
    parser.add_argument("--poll-seconds", type=int, default=20)
    args = parser.parse_args()

    manifest = args.manifest.resolve(strict=True)
    job_dir = args.batch_job.resolve(strict=True)
    launch = json.loads(args.launch_record.read_text())
    audit_dir = args.audit_dir.resolve()
    workspace = Path(__file__).resolve().parents[1]
    audit_dir.mkdir(parents=True, exist_ok=True)
    events = audit_dir / "continuation-events.jsonl"
    lock_path = audit_dir / "continuation.lock"
    with lock_path.open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        write_event(events, "watch_started", manifest=str(manifest), batch_job=str(job_dir))
        executor_pids = {launch["launcher_pid"]}
        state_path = manifest.parent / "state.json"
        while True:
            state = json.loads(state_path.read_text())
            if state.get("pid"):
                executor_pids.add(state["pid"])
            alive = []
            for pid in executor_pids:
                command = process_command(pid)
                if command and "timeout-rerun run" in command:
                    alive.append(pid)
            job_result_path = job_dir / "result.json"
            batch_finished = (job_result_path.is_file()
                              and bool(json.loads(job_result_path.read_text()).get("finished_at")))
            containers = subprocess.run(["docker", "ps", "--format", "{{.Names}}"],
                                        capture_output=True, text=True, timeout=20, check=True)
            active = active_campaign_containers(manifest.parent, containers.stdout.splitlines())
            workloads = {name: active_agent_processes(name) for name in active}
            busy = {name: processes for name, processes in workloads.items() if processes}
            # If the old executor died mid-batch, wait for orphaned Trial containers to exit,
            # then let the campaign dry-run classify checkpoints before dispatching pending work.
            if not alive and not busy:
                break
            if continuation_ready(executor_alive=bool(alive), batch_finished=batch_finished,
                                  active_containers=list(busy)):
                break
            time.sleep(max(2, args.poll_seconds))

        # The previous Harbor process is gone. Agent files live in the host Trial dirs;
        # remove only these now-idle orphan environments before retrying interruption checks.
        idle_containers = subprocess.run(["docker", "ps", "--format", "{{.ID}} {{.Names}}"],
                                         capture_output=True, text=True, timeout=20, check=True)
        names = [line.split(None, 1)[1] for line in idle_containers.stdout.splitlines()
                 if len(line.split(None, 1)) == 2]
        idle = active_campaign_containers(manifest.parent, names)
        for container in idle:
            if active_agent_processes(container):
                raise ValueError(f"Trial became active during orphan cleanup: {container}")
        if idle:
            ids = [line.split(None, 1)[0] for line in idle_containers.stdout.splitlines()
                   if len(line.split(None, 1)) == 2 and line.split(None, 1)[1] in idle]
            subprocess.run(["docker", "rm", "--force", *ids], check=True,
                           capture_output=True, text=True, timeout=60)
        write_event(events, "current_batch_quiescent", finished_at=(
            json.loads(job_result_path.read_text()).get("finished_at")
            if job_result_path.is_file() else None),
            dead_executor_pids=sorted(executor_pids), idle_orphan_containers_removed=idle)
        preview = subprocess.run(
            ["uv", "run", "--locked", "--python", "3.12", "hai", "timeout-rerun",
             "run", str(manifest), "--dry-run"], cwd=workspace,
            capture_output=True, text=True, check=True,
        )
        preview_data = json.loads(preview.stdout)
        if preview_data.get("complete") or preview_data.get("dry_run") is not True:
            raise ValueError("Continuation preview is complete or malformed")
        pending = [sid for sid, slot in preview_data["slots"].items()
                   if slot.get("status") == "pending" and slot.get("next_ordinal") is not None]
        if not pending:
            raise ValueError("No pending timeout slots remain after the batch")
        if preview_data.get("jobs_to_start", 0) < 1:
            raise ValueError("No runnable Jobs remain after the batch")
        preview_path = audit_dir / "continuation-preview.json"
        preview_path.write_text(json.dumps(preview_data, ensure_ascii=False, indent=2) + "\n")
        write_event(events, "continuation_preflight_passed", pending_slots=len(pending),
                    preview=str(preview_path), manifest=str(manifest))
        log_path = audit_dir / "continued-execution.log"
        with log_path.open("ab", buffering=0) as output:
            process = subprocess.Popen(
                ["uv", "run", "--locked", "--python", "3.12", "hai", "timeout-rerun",
                 "run", str(manifest)], cwd=workspace,
                stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        record = {"started_at": datetime.now().astimezone().isoformat(),
                  "pid": process.pid, "manifest": str(manifest),
                  "pending_slots_at_start": len(pending), "log": str(log_path)}
        (audit_dir / "continued-launch.json").write_text(
            json.dumps(record, ensure_ascii=False, indent=2) + "\n")
        write_event(events, "continuation_launched", **record)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
