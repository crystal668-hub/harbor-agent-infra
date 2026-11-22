"""Archive approved failed attempts, reset their active counters, then continue a campaign."""

from __future__ import annotations

import argparse
import fcntl
import json
import shutil
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path

from harbor_agent_infra.resume.io import write_object
from harbor_agent_infra.timeout_rerun.outcomes import scan
from harbor_agent_infra.timeout_rerun.plan import (
    digest,
    execution_code,
    load_plan,
    object_digest,
)
from harbor_agent_infra.timeout_rerun.reset import validated_reset


def process_command(pid: int) -> str | None:
    result = subprocess.run(
        ["ps", "-p", str(pid), "-o", "command="], capture_output=True, text=True, check=False
    )
    return result.stdout.strip() if result.returncode == 0 and result.stdout.strip() else None


def active_containers(campaign_root: Path) -> list[str]:
    result = subprocess.run(
        ["docker", "ps", "--format", "{{.Names}}"],
        capture_output=True,
        text=True,
        timeout=20,
        check=True,
    )
    trial_dirs = [
        p
        for p in (campaign_root / "jobs").glob("*/*")
        if p.is_dir() and (p / "config.json").is_file()
    ]
    return [
        name
        for name in result.stdout.splitlines()
        if any(
            name.lower() == t.name.lower() or name.lower().startswith(t.name.lower() + "__env-")
            for t in trial_dirs
        )
    ]


def append_event(path: Path, event: str, **data) -> None:
    with path.open("a") as stream:
        stream.write(
            json.dumps({"at": datetime.now(UTC).isoformat(), "event": event, **data}) + "\n"
        )


def require_unscored_failure(result_path: Path) -> dict:
    """An error artifact is diagnostic evidence, not a successful official score."""
    trial = json.loads(result_path.read_text())
    artifact_path = result_path.parent / "verifier/vgb-evaluation.json"
    artifact = json.loads(artifact_path.read_text()) if artifact_path.exists() else {}
    if (
        not trial.get("finished_at")
        or not trial.get("exception_info")
        or trial.get("verifier_result") is not None
        or artifact.get("vgb_status") not in (None, "error")
    ):
        raise ValueError(f"Target attempt is not an unscored terminal failure: {result_path}")
    return trial


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--executor-pid", required=True, type=int)
    parser.add_argument("--audit-dir", required=True, type=Path)
    parser.add_argument("--run", required=True)
    parser.add_argument("--count", required=True, type=int)
    parser.add_argument("--authorization", required=True)
    parser.add_argument("--poll-seconds", type=int, default=20)
    args = parser.parse_args()

    manifest = args.manifest.resolve(strict=True)
    root = manifest.parent.resolve()
    audit_dir = args.audit_dir.resolve()
    audit_dir.mkdir(parents=True, exist_ok=True)
    events = audit_dir / "codex-reset-queue-events.jsonl"
    with (audit_dir / "codex-reset-queue.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        append_event(
            events,
            "queued",
            manifest=str(manifest),
            target_run=args.run,
            target_slots=args.count,
            current_executor_pid=args.executor_pid,
        )

        # Avoid changing dispatch inputs while the existing campaign process can still scan them.
        while command := process_command(args.executor_pid):
            if "timeout-rerun run" not in command or manifest.name not in command:
                break
            time.sleep(max(2, args.poll_seconds))
        while active_containers(root):
            time.sleep(max(2, args.poll_seconds))

        plan = load_plan(manifest)
        state = scan(plan)
        targets = [slot for slot in plan["slots"] if slot["run"] == args.run]
        if len(targets) != args.count:
            raise ValueError(f"Expected {args.count} target slots, found {len(targets)}")
        if any(
            state["slots"][slot["slot_id"]]["status"] != "review"
            or len(state["slots"][slot["slot_id"]]["attempts"]) != 2
            for slot in targets
        ):
            raise ValueError("Every target must have exactly two terminal review attempts")
        for slot in plan["slots"]:
            if slot not in targets and state["slots"][slot["slot_id"]]["status"] == "interrupted":
                raise ValueError(
                    f"Unresolved interrupted slot blocks continuation: {slot['task_name']}"
                )

        job_dirs: dict[str, Path] = {}
        previous_reset = validated_reset(plan)
        prior_deferrals = []
        prior_archived = []
        prior_reset_ids = []
        retained = {}
        if previous_reset:
            previous_reset_path = root / "attempt-reset.json"
            prior_backup = audit_dir / "attempt-reset-before-codex-reset.json"
            if not prior_backup.exists():
                shutil.copy2(previous_reset_path, prior_backup)
            retired = json.loads((root / "terminal-deferrals.json").read_text())
            prior_deferrals = retired["decisions"]
            prior_archived = previous_reset["archived_attempts"]
            prior_reset_ids = previous_reset["reset_slot_ids"]
            retained.update(previous_reset["retained_results"])
        decisions = []
        reset_ids = []
        for slot in targets:
            sid = slot["slot_id"]
            reset_ids.append(sid)
            attempts = state["slots"][sid]["attempts"]
            decision_attempts = []
            for attempt in attempts:
                result_path = Path(attempt["path"]).resolve()
                trial = require_unscored_failure(result_path)
                job_dir = result_path.parents[1]
                if not (job_dir / "timeout-dispatch.json").is_file():
                    raise ValueError(f"Target attempt has no campaign dispatch: {job_dir}")
                job_dirs[str(job_dir)] = job_dir
                decision_attempts.append(
                    {
                        "trial_id": trial["id"],
                        "result_path": str(result_path),
                        "evidence_sha256": digest(result_path),
                    }
                )
            decisions.append(
                {
                    "slot_id": sid,
                    "authorization": args.authorization,
                    "reason": (
                        "Provider network bridge was restored; both previous attempts ended "
                        "without a final answer or score."
                    ),
                    "attempts": decision_attempts,
                }
            )

        for sid, item in state["slots"].items():
            if sid in reset_ids or item["status"] != "completed":
                continue
            attempt = item["attempts"][-1]
            path = Path(attempt["path"]).resolve()
            retained[str(path)] = digest(path)
        if not retained:
            raise ValueError("No completed campaign results were found to preserve")

        # The new certificate must cover archives from earlier reset generations too.
        archive_root = root.parent.parent / "audit"
        archive_batch = audit_dir / "codex-qwen-repeat3-prior-attempts"
        if archive_batch.exists():
            raise FileExistsError(archive_batch)
        archive_batch.mkdir()
        archive_rows = []
        target_tasks = {s["task_name"] for s in targets}
        task_slots = {s["task_name"]: s["slot_id"] for s in targets}
        for job_dir in job_dirs.values():
            archived_job = archive_batch / job_dir.name
            if archived_job.exists():
                raise FileExistsError(archived_job)
            for trial_path in job_dir.glob("*/result.json"):
                trial = json.loads(trial_path.read_text())
                if trial.get("task_name") not in target_tasks:
                    raise ValueError(f"Unexpected task in target Codex batch: {trial_path}")
                archive_rows.append(
                    {
                        "slot_id": task_slots[trial["task_name"]],
                        "trial_id": trial["id"],
                        "source_result_path": str(trial_path.resolve()),
                        "archive_result_path": str(
                            (archived_job / trial_path.parent.name / "result.json").resolve()
                        ),
                        "evidence_sha256": digest(trial_path),
                    }
                )

        expected_trial_ids = {a["trial_id"] for d in decisions for a in d["attempts"]}
        if {a["trial_id"] for a in archive_rows} != expected_trial_ids or len(archive_rows) != len(
            expected_trial_ids
        ):
            raise ValueError("Codex batch contents differ from the approved 20-attempt scope")
        for name in ("active-review-decisions.json", "terminal-deferrals.json", "state.json"):
            shutil.copy2(root / name, audit_dir / ("before-codex-reset-" + name))
        for job_dir in job_dirs.values():
            shutil.move(str(job_dir), archive_batch / job_dir.name)

        by_trial = {a["trial_id"]: a for a in archive_rows}
        for decision in decisions:
            for attempt in decision["attempts"]:
                item = by_trial[attempt["trial_id"]]
                if item["source_result_path"] != attempt["result_path"]:
                    raise ValueError("Archived Codex Trial identity changed")
        all_decisions = prior_deferrals + decisions
        all_archived = prior_archived + archive_rows
        all_reset_ids = list(dict.fromkeys(prior_reset_ids + reset_ids))
        retired = {
            "schema_version": "timeout-terminal-deferrals.v1",
            "plan_sha256": plan["plan_sha256"],
            "decisions": all_decisions,
        }
        retired["sha256"] = object_digest(retired)
        write_object(root / "terminal-deferrals.json", retired)
        # Reviews for other attempts (notably Hermes A007) remain part of their history.
        review_path = root / "active-review-decisions.json"
        active_reviews = json.loads(review_path.read_text())
        active_reviews["decisions"] = [
            d for d in active_reviews["decisions"] if d["slot_id"] not in reset_ids
        ]
        write_object(root / "active-review-decisions.json", active_reviews)
        reset = {
            "schema_version": "timeout-attempt-reset.v1",
            "plan_sha256": plan["plan_sha256"],
            "authorization": args.authorization,
            "reason": (
                "Archive the two explicitly cleared failed attempts per approved Codex × Qwen "
                "slot; preserve all completed representatives and restart these slots at ordinal 1."
            ),
            "previous_implementation_files": plan["implementation_files"],
            "target_implementation_files": execution_code(),
            "archive_root": str(archive_root),
            "terminal_deferrals_sha256": digest(root / "terminal-deferrals.json"),
            "review_decisions_sha256": digest(root / "review-decisions.json"),
            "reset_slot_ids": all_reset_ids,
            "archived_attempts": all_archived,
            "retained_results": retained,
            "recorded_at": datetime.now().astimezone().isoformat(),
        }
        reset["sha256"] = object_digest(reset)
        write_object(root / "attempt-reset.json", reset)
        append_event(
            events,
            "approved_attempts_archived",
            archived_attempts=len(archive_rows),
            reset_slots=len(reset_ids),
            retained_successes=len(retained),
            archive_root=str(archive_root),
        )

        plan = load_plan(manifest)
        state = scan(plan)
        target_states = [state["slots"][sid] for sid in reset_ids]
        if any(x["status"] != "pending" or x["next_ordinal"] != 1 for x in target_states):
            raise ValueError("Reset target slots did not return to pending ordinal 1")
        other_interrupted = [
            s["task_name"]
            for s in plan["slots"]
            if s["slot_id"] not in reset_ids
            and state["slots"][s["slot_id"]]["status"] == "interrupted"
        ]
        if other_interrupted:
            raise ValueError(
                f"Unresolved interrupted slots block continuation: {other_interrupted}"
            )

        preview = subprocess.run(
            [
                "uv",
                "run",
                "--locked",
                "--python",
                "3.12",
                "hai",
                "timeout-rerun",
                "run",
                str(manifest),
                "--dry-run",
            ],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            check=True,
        )
        preview_data = json.loads(preview.stdout)
        if preview_data.get("slots_to_start") != args.count:
            raise ValueError(
                f"Expected exactly {args.count} approved target slots; "
                f"got {preview_data.get('slots_to_start')}"
            )
        (audit_dir / "codex-reset-preview.json").write_text(
            json.dumps(preview_data, ensure_ascii=False, indent=2) + "\n"
        )
        append_event(events, "reset_preflight_passed", slots_to_start=args.count)

        output = audit_dir / "codex-reset-execution.log"
        with output.open("ab", buffering=0) as log:
            child = subprocess.Popen(
                [
                    "uv",
                    "run",
                    "--locked",
                    "--python",
                    "3.12",
                    "hai",
                    "timeout-rerun",
                    "run",
                    str(manifest),
                ],
                cwd=Path(__file__).resolve().parents[1],
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        write_object(
            audit_dir / "codex-reset-launch.json",
            {
                "pid": child.pid,
                "started_at": datetime.now().astimezone().isoformat(),
                "manifest": str(manifest),
                "target_run": args.run,
                "target_slots": args.count,
                "archive_root": str(archive_root),
                "retained_completed_trials": len(retained),
            },
        )
        append_event(events, "codex_reset_launched", pid=child.pid, retained=len(retained))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
