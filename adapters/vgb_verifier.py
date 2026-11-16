from __future__ import annotations

import asyncio
import json
import math
from typing import Any

from harbor.models.verifier.result import VerifierResult
from harbor.verifier.base import BaseVerifier

from adapters.openclaw.failure import OpenClawAgentIncompleteError
from harbor_agent_infra.harness_runner import harness_runner_for
from integrations.vgb.evaluator import project_agent_output
from integrations.vgb.runtime import VgbRuntime


class VgbVerifierError(RuntimeError):
    pass


async def evaluate_final_response(runtime: VgbRuntime, *, track: str, task_id: str,
                                  response: str) -> dict:
    """Shared scoring kernel; callers must establish final-answer provenance first."""
    domain = await asyncio.to_thread(
        project_agent_output, runtime, track=track, task_id=task_id,
        agent_output={"schema_version": "agent-output.v1",
                      "answer": {"full_text": response}},
    )
    score: Any = domain.get("scores", {}).get("score")
    if domain.get("status") != "scored" or isinstance(score, bool) or not isinstance(
        score, int | float
    ) or not math.isfinite(score):
        raise VgbVerifierError("VGB evaluation did not return a finite scored result")
    return domain


class VgbVerifier(BaseVerifier):
    """Score downloaded agent output with the isolated host-side VGB runtime."""

    async def verify(self) -> VerifierResult:
        # Harbor deliberately reaches verification after an AgentTimeoutError.
        # A Gateway run that never finished must not score an intermediate reply.
        completion = self.trial_paths.agent_dir / "openclaw-status.json"
        if completion.exists() and json.loads(completion.read_text()).get("state") != "completed":
            raise OpenClawAgentIncompleteError("OpenClaw execution ended before parent completion")
        artifact = self.trial_paths.verifier_dir / "vgb-evaluation.json"
        artifact.parent.mkdir(parents=True, exist_ok=True)
        try:
            track, task_id = self.task.name.split("__", 1)
            verifier_context = {**self.override_env, **(self.verifier_env or {})}
            agent_name = verifier_context.get("VGB_AGENT_NAME", "openclaw")
            response = harness_runner_for(agent_name).response_from_artifacts(
                self.trial_paths.agent_dir
            )
            configured_python = verifier_context.get("VGB_PYTHON")
            runtime = (
                VgbRuntime.from_executable(configured_python)
                if configured_python
                else VgbRuntime.from_environment()
            )
            from harbor_agent_infra.recovery.ledger import digest
            from harbor_agent_infra.resume.io import write_object

            invocation = self.trial_paths.agent_dir.parent / "scoring-invocation.json"
            evidence = {"schema_version": "scoring-invocation.v1", "task_name": self.task.name,
                        "answer_sha256": digest(response), "status": "started"}
            write_object(invocation, evidence)
            try:
                domain = await evaluate_final_response(
                    runtime, track=track, task_id=task_id, response=response,
                )
            except BaseException as exc:
                evidence["status"] = "failed" if isinstance(exc, Exception) else "interrupted"
                write_object(invocation, evidence)
                raise
            evidence["status"] = "completed"
            write_object(invocation, evidence)
            score = domain["scores"]["score"]
        except Exception as exc:
            artifact.write_text(
                json.dumps(
                    {"schema_version": "vgb-verifier-artifact.v1", "vgb_status": "error",
                     "error": {"type": type(exc).__name__, "message": str(exc)}},
                    indent=2,
                    sort_keys=True,
                ) + "\n",
                encoding="utf-8",
            )
            raise VgbVerifierError(f"VGB verifier failed: {exc}") from exc
        artifact.write_text(
            json.dumps(
                {"schema_version": "vgb-verifier-artifact.v1", "vgb_status": "scored",
                 "domain_result": domain},
                indent=2,
                sort_keys=True,
            ) + "\n",
            encoding="utf-8",
        )
        return VerifierResult(rewards={"vgb_score": float(score), "reward": float(score)})
