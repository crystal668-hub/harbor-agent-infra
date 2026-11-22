"""Recovery execution engine for running approved recovery slots."""

from __future__ import annotations

import asyncio
import json
import os
from datetime import datetime
from pathlib import Path

from harbor import Job

from harbor_agent_infra.harbor.job_config import JobConfig
from harbor_agent_infra.preparation.run_config import RunConfig
from harbor_agent_infra.recovery.claims import (
    claim_approval,
    complete_claim,
    release_unstarted_claim,
)
from harbor_agent_infra.recovery.manifest import RecoveryManifest, RecoverySlot


class RecoveryExecutor:
    """Execute approved recovery slots as a new run."""

    def __init__(
        self,
        manifest: RecoveryManifest,
        run_config: RunConfig,
        output_dir: Path,
    ):
        """
        Args:
            manifest: Recovery manifest with approved slots.
            run_config: Original run configuration.
            output_dir: Output directory for recovery run.
        """
        self.manifest = manifest
        self.run_config = run_config
        self.output_dir = output_dir
        self.recovery_run_name = output_dir.name

    async def execute(self) -> RecoveryResult:
        """Execute all approved recovery slots.

        Returns:
            RecoveryResult summarizing execution.
        """
        self.manifest.validate_for_dispatch()
        approved_slots = self.manifest.get_approved_slots()

        if not approved_slots:
            return RecoveryResult(
                recovery_run_name=self.recovery_run_name,
                total_slots=0,
                executed=0,
                succeeded=0,
                failed=0,
                skipped=0,
                slot_results=[],
            )

        concurrency = await self.concurrency_limit()
        # Validate the entire scope before creating the output or any Harbor Job.
        for slot in approved_slots:
            await self.prepare_job_config(slot)
        # Exclusive directory creation is the batch lock. A crash leaves evidence;
        # never resume a partial batch by silently submitting its slots again.
        self.output_dir.mkdir(parents=True, exist_ok=False)
        self.manifest.save(self.output_dir / "recovery-manifest.json")
        semaphore = asyncio.Semaphore(concurrency)
        outcomes = {}
        states = {slot.slot_id: "pending" for slot in approved_slots}

        def persist(status):
            payload = {
                "status": status,
                "pid": os.getpid(),
                "concurrency": concurrency,
                "slots": states,
                "slot_results": [
                    outcomes[s.slot_id].to_dict() for s in approved_slots if s.slot_id in outcomes
                ],
            }
            temporary = self.output_dir / "recovery-state.json.tmp"
            temporary.write_text(json.dumps(payload, indent=2) + "\n")
            temporary.replace(self.output_dir / "recovery-state.json")

        async def execute_one(slot):
            async with semaphore:
                states[slot.slot_id] = "running"
                persist("running")
                try:
                    outcomes[slot.slot_id] = await self._execute_slot(slot)
                    states[slot.slot_id] = "finished"
                except asyncio.CancelledError:
                    states[slot.slot_id] = "interrupted"
                    raise
                finally:
                    persist("running")

        persist("running")
        tasks = [asyncio.create_task(execute_one(slot)) for slot in approved_slots]
        try:
            await asyncio.gather(*tasks)
        except BaseException:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            persist("interrupted")
            raise
        persist("finished")
        slot_results = [outcomes[slot.slot_id] for slot in approved_slots]

        # Summarize
        executed = sum(1 for r in slot_results if r.executed)
        succeeded = sum(1 for r in slot_results if r.success)
        failed = sum(1 for r in slot_results if r.executed and not r.success)
        skipped = sum(1 for r in slot_results if not r.executed)

        return RecoveryResult(
            recovery_run_name=self.recovery_run_name,
            total_slots=len(approved_slots),
            executed=executed,
            succeeded=succeeded,
            failed=failed,
            skipped=skipped,
            slot_results=slot_results,
        )

    async def concurrency_limit(self) -> int:
        """Resolve the frozen limit and an optional batch-only reduction."""
        limits = set()
        identities = set()
        for slot in self.manifest.get_approved_slots():
            identities.add(
                slot.original_run
                if slot.original_run not in ("", "unknown")
                else self.manifest.run_name
            )
            from harbor_agent_infra.recovery.claims import effective_classification

            effective = effective_classification(self.manifest, slot)
            if effective.category.value != "engineering" or slot.substitution_count >= 2:
                continue
            config = await self._load_original_job_config(slot)
            if config is not None:
                limits.add(config.n_concurrent_trials)
        if len(identities) > 1 or len(limits) > 1:
            raise ValueError("Recovery batch must have one original run and concurrency limit")
        return self._batch_concurrency(next(iter(limits), 1))

    def _batch_concurrency(self, frozen_limit: int) -> int:
        selected = self.manifest.metadata.get("batch_concurrency", frozen_limit)
        if type(selected) is not int or not 1 <= selected <= frozen_limit:
            raise ValueError(
                "batch_concurrency must be a positive integer no greater than the frozen limit"
            )
        return selected

    async def _execute_slot(self, slot: RecoverySlot) -> SlotExecutionResult:
        """Execute a single recovery slot.

        Args:
            slot: The slot to recover.

        Returns:
            SlotExecutionResult with outcome.
        """
        try:
            recovery_job_config = await self.prepare_job_config(slot)
        except ValueError as exc:
            return SlotExecutionResult(
                slot_id=slot.slot_id,
                job_name=slot.job_name,
                task_id=slot.task_id,
                executed=False,
                success=False,
                error=str(exc),
            )

        job_dir = recovery_job_config.jobs_dir / recovery_job_config.job_name

        recovery_metadata = {
            "slot_id": slot.slot_id,
            "is_recovery": True,
            "original_run": (
                self.manifest.run_name
                if slot.original_run in ("", "unknown")
                else slot.original_run
            ),
            "original_job": slot.job_name,
            "original_trial_id": slot.original_trial_id,
            "substitution_count": slot.substitution_count,
            "substitution_attempt": slot.substitution_count + 1,
            "failure_reason": slot.failure_classification.reason,
            "original_classification": {
                "category": slot.failure_classification.category.value,
                "reason": slot.failure_classification.reason,
                "phase": slot.failure_classification.phase,
                "evidence": slot.failure_classification.evidence,
            },
            "recovery_run": self.recovery_run_name,
            "recovery_timestamp": datetime.now().isoformat(),
        }
        if self.manifest.metadata.get("approvals"):
            from harbor_agent_infra.recovery.claims import approval_for, effective_classification

            recovery_metadata["approval"] = approval_for(self.manifest, slot)
            effective = effective_classification(self.manifest, slot)
            recovery_metadata["adjudicated_classification"] = {
                "category": effective.category.value,
                "reason": effective.reason,
                "phase": effective.phase,
                "evidence": effective.evidence,
            }
        if change := self.manifest.metadata.get("condition_change"):
            recovery_metadata["condition_change"] = change
            recovery_metadata["statistical_role"] = "new_condition_observation"
        if "batch_concurrency" in self.manifest.metadata:
            recovery_metadata["batch_concurrency"] = recovery_job_config.n_concurrent_trials

        # A Job.create failure has not started a Trial and consumes no attempt.
        started = False
        claim_path = None
        try:
            if self.manifest.is_formal or self.manifest.metadata.get("approvals"):
                claim_path = claim_approval(self.manifest, slot)
            job_dir.mkdir(parents=True, exist_ok=False)
            recovery_metadata_path = job_dir / "recovery-metadata.json"
            recovery_metadata_path.write_text(json.dumps(recovery_metadata, indent=2) + "\n")
            job = await Job.create(recovery_job_config)
            started = True

            recovery_metadata_path = job_dir / "recovery-metadata.json"
            recovery_metadata_path.write_text(json.dumps(recovery_metadata, indent=2) + "\n")

            result = await job.run()
            complete_claim(claim_path, status="completed")

            # Check if execution succeeded
            harbor_json = job_dir / "harbor.json"
            if harbor_json.exists():
                with open(harbor_json) as f:
                    harbor_data = json.load(f)

                trials = harbor_data.get("trials", [])
                has_success = any(t.get("result", {}).get("success", False) for t in trials)

                if has_success:
                    return SlotExecutionResult(
                        slot_id=slot.slot_id,
                        job_name=slot.job_name,
                        task_id=slot.task_id,
                        executed=True,
                        success=True,
                        recovery_job_dir=str(job_dir),
                    )
                else:
                    return SlotExecutionResult(
                        slot_id=slot.slot_id,
                        job_name=slot.job_name,
                        task_id=slot.task_id,
                        executed=True,
                        success=False,
                        error="Recovery execution completed but no successful trial",
                        recovery_job_dir=str(job_dir),
                    )
            else:
                if result.stats.n_errored_trials == 0 and result.stats.n_cancelled_trials == 0:
                    return SlotExecutionResult(
                        slot_id=slot.slot_id,
                        job_name=slot.job_name,
                        task_id=slot.task_id,
                        executed=True,
                        success=True,
                        recovery_job_dir=str(job_dir),
                    )
                else:
                    return SlotExecutionResult(
                        slot_id=slot.slot_id,
                        job_name=slot.job_name,
                        task_id=slot.task_id,
                        executed=True,
                        success=False,
                        error=f"Job had {result.stats.n_errored_trials} errors, "
                        f"{result.stats.n_cancelled_trials} cancelled",
                        recovery_job_dir=str(job_dir),
                    )

        except asyncio.CancelledError:
            complete_claim(claim_path, status="interrupted")
            raise
        except Exception as e:
            if started:
                complete_claim(claim_path, status="failed")
            if not started:
                has_trial_evidence = any(
                    (child / "config.json").is_file() or (child / "result.json").is_file()
                    for child in job_dir.iterdir() if child.is_dir()
                ) if job_dir.exists() else False
                if not has_trial_evidence:
                    release_unstarted_claim(claim_path)
            return SlotExecutionResult(
                slot_id=slot.slot_id,
                job_name=slot.job_name,
                task_id=slot.task_id,
                executed=started,
                success=False,
                error=f"Execution exception: {type(e).__name__}: {e}",
                recovery_job_dir=str(job_dir),
            )

    async def prepare_job_config(self, slot: RecoverySlot) -> JobConfig:
        """Load the original snapshot and select exactly one recovery task.

        Shared with dry-run validation; never creates a Job or writes files.
        """
        if self.manifest.is_formal or self.manifest.metadata.get("approvals"):
            from harbor_agent_infra.recovery.claims import (
                effective_classification,
                validate_approval,
            )

            validate_approval(self.manifest, slot)
            classification = effective_classification(self.manifest, slot)
        else:
            from harbor_agent_infra.recovery.claims import effective_classification

            classification = effective_classification(self.manifest, slot)
        slot.validate_dispatch_budget()
        if (
            classification.category.value != "engineering"
            or slot.substitution_count >= slot.max_substitutions
        ):
            raise ValueError(
                f"Cannot substitute: count={slot.substitution_count}, max={slot.max_substitutions}"
            )

        # Load original job config from original run
        original_job_config = await self._load_original_job_config(slot)
        if original_job_config is None:
            raise ValueError("Could not load original job config")
        if self.manifest.metadata.get("approval_source") == "auto_test":
            if any(not (agent.import_path or "").endswith("fake_agent:FakeAgent")
                   for agent in original_job_config.agents):
                raise ValueError("auto_test approval is restricted to provider-free FakeAgent jobs")

        spec = getattr(self.run_config, "experiment", None)
        requested = getattr(getattr(spec, "agent", None), "codex_config", None)
        if (requested is not None and not self.manifest.metadata.get("condition_change")
                and any(a.kwargs.get("config") != requested for a in original_job_config.agents)):
            raise ValueError(
                "Codex provider recovery requires an explicit condition_change; "
                "the frozen Job still uses the original provider config"
            )

        if self.manifest.metadata.get("condition_change"):
            from harbor_agent_infra.recovery.codex_provider import SCHEMA, condition_job
            from harbor_agent_infra.recovery.condition_change import preinstalled_condition_job

            change = self.manifest.metadata["condition_change"]
            apply_change = (
                condition_job if change.get("schema_version") == SCHEMA
                else preinstalled_condition_job
            )
            original_job_config = apply_change(
                original_job_config, self.run_config, self.manifest, slot
            )

        original_config = original_job_config.model_dump(mode="python")
        matching_tasks = [
            task for task in original_config.get("tasks", []) if _task_matches(task, slot.task_id)
        ]
        if (
            len(matching_tasks) != 1
            or original_job_config.n_attempts != 1
            or len(original_job_config.agents) != 1
            or original_job_config.retry.max_retries != 0
            or original_job_config.datasets
            or original_job_config.source_jobs
        ):
            raise ValueError(
                "Expected one matching explicit task in original Job config, "
                f"found {len(matching_tasks)} (datasets and source jobs are unsupported)"
            )

        recovery_job_name = f"{slot.job_name}-recovery-{slot.original_trial_id}"

        # Create a modified job config with recovery metadata
        original_config.update(
            {
                "tasks": matching_tasks,
                "job_name": recovery_job_name,
                "jobs_dir": self.output_dir / "jobs",
                "n_concurrent_trials": self._batch_concurrency(
                    original_job_config.n_concurrent_trials
                ),
            }
        )
        return JobConfig.model_validate(original_config)

    async def _load_original_job_config(self, slot: RecoverySlot) -> JobConfig | None:
        """Load the original job config for a slot.

        Args:
            slot: Recovery slot.

        Returns:
            JobConfig if found, None otherwise.
        """
        output_dir = Path(self.run_config.run.output_dir)
        run_name = slot.original_run
        if not run_name or run_name == "unknown":
            run_name = self.manifest.run_name

        run_dirs = []
        if manifest_run_dir := self.manifest.metadata.get("run_dir"):
            run_dirs.append(Path(manifest_run_dir))
        manifest_path = output_dir / "run-manifest.json"
        saved_id = (
            json.loads(manifest_path.read_text()).get("run_id") if manifest_path.is_file() else None
        )
        if output_dir.name == run_name or saved_id == run_name:
            run_dirs.append(output_dir)
        artifacts_root = output_dir.parent
        run_dirs.extend(
            artifacts_root / category / run_name for category in ("formal", "temporary")
        )
        run_dirs.append(artifacts_root / run_name)

        seen: set[Path] = set()
        for run_dir in run_dirs:
            if run_dir in seen or not run_dir.is_dir():
                continue
            seen.add(run_dir)
            job_config = await self._read_job_config(run_dir, slot.job_name)
            if job_config is not None:
                return job_config

        return None

    async def _read_job_config(self, run_dir: Path, job_name: str) -> JobConfig | None:
        """Read job config from run directory.

        Args:
            run_dir: Run directory.
            job_name: Job name.

        Returns:
            JobConfig if found.
        """
        config_path = run_dir / "jobs" / job_name / "config.json"
        if not config_path.exists():
            return None

        with open(config_path) as f:
            config_dict = json.load(f)

        # Reconstruct JobConfig from dict
        return JobConfig.model_validate(config_dict)


def _task_matches(task: dict, task_id: str) -> bool:
    """Match the canonical track__task name saved in a native task path."""
    if task.get("path") is not None:
        return Path(task["path"]).name == task_id
    return task.get("name") == task_id


class RecoveryResult:
    """Result of a recovery execution."""

    def __init__(
        self,
        recovery_run_name: str,
        total_slots: int,
        executed: int,
        succeeded: int,
        failed: int,
        skipped: int,
        slot_results: list[SlotExecutionResult],
    ):
        self.recovery_run_name = recovery_run_name
        self.total_slots = total_slots
        self.executed = executed
        self.succeeded = succeeded
        self.failed = failed
        self.skipped = skipped
        self.slot_results = slot_results

    def to_dict(self) -> dict:
        """Serialize to dictionary."""
        return {
            "recovery_run_name": self.recovery_run_name,
            "total_slots": self.total_slots,
            "executed": self.executed,
            "succeeded": self.succeeded,
            "failed": self.failed,
            "skipped": self.skipped,
            "slot_results": [r.to_dict() for r in self.slot_results],
        }


class SlotExecutionResult:
    """Result of executing a single recovery slot."""

    def __init__(
        self,
        slot_id: str,
        job_name: str,
        task_id: str,
        executed: bool,
        success: bool,
        error: str | None = None,
        recovery_job_dir: str | None = None,
    ):
        self.slot_id = slot_id
        self.job_name = job_name
        self.task_id = task_id
        self.executed = executed
        self.success = success
        self.error = error
        self.recovery_job_dir = recovery_job_dir

    def to_dict(self) -> dict:
        """Serialize to dictionary."""
        return {
            "slot_id": self.slot_id,
            "job_name": self.job_name,
            "task_id": self.task_id,
            "executed": self.executed,
            "success": self.success,
            "error": self.error,
            "recovery_job_dir": self.recovery_job_dir,
        }
