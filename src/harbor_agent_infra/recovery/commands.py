"""Explicit score-only repair and read-only recovery manifest migration."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path


def register(subparsers):
    repair = subparsers.add_parser(
        "score-repair", help="repair an existing answer without an Agent"
    )
    repair.add_argument("trial", type=Path)
    repair.add_argument("--harness", choices=("codex", "claude-code", "hermes", "openclaw"))
    repair.add_argument("--review", type=Path)
    repair.add_argument("--runtime", type=Path)
    repair.add_argument("--dry-run", action="store_true")
    migrate = subparsers.add_parser(
        "recovery-migrate", help="preview legacy recovery classifications"
    )
    migrate.add_argument("manifest", type=Path)
    migrate.add_argument("--output", type=Path, help="new output only; never overwrite source")


def dispatch(args) -> int:
    try:
        if args.command == "recovery-migrate":
            from harbor_agent_infra.recovery.manifest import RecoveryManifest

            manifest = RecoveryManifest.load(args.manifest)
            payload = manifest.to_dict()
            payload["metadata"]["legacy_approval_migration"] = "requires_bound_human_decisions"
            payload["metadata"].pop("approvals", None)
            payload["approved_slot_ids"] = []
            for slot in payload["slots"]:
                slot["approved"] = False
            if args.output:
                with args.output.open("x") as stream:
                    json.dump(payload, stream, indent=2, ensure_ascii=False)
                    stream.write("\n")
            print(json.dumps(payload, indent=2, ensure_ascii=False))
            return 0
        from adapters.vgb_verifier import evaluate_final_response
        from harbor_agent_infra.recovery.scoring import score_output
        from harbor_agent_infra.resume.answers import final_answer
        from integrations.vgb.runtime import VgbRuntime

        path = args.trial.resolve()
        trial = json.loads(path.read_text())
        if not trial.get("finished_at"):
            raise ValueError("Score-only repair requires a terminal native Trial")
        from harbor_agent_infra.recovery.native_plan import assessment

        validity, existing = assessment(path, trial)
        if validity == "valid" and existing:
            print(json.dumps(existing, indent=2, ensure_ascii=False))
            return 0
        cfg = trial["config"]
        harness = args.harness or cfg["agent"].get("name")
        if not harness:
            raise ValueError("Provide --harness for an imported AgentConfig")
        answer = final_answer(path.parent / "agent", harness)
        if not answer:
            raise ValueError("No verified final answer for score-only repair")
        from harbor_agent_infra.recovery.ledger import ledger_path, scoring_state
        from harbor_agent_infra.recovery.review import scoring_review

        scoring = scoring_state(ledger_path(path.parent), trial=trial, answer=answer.text)
        if scoring.needs_reconciliation:
            raise ValueError("Scoring attempt needs evidence reconciliation before another action")
        used = scoring.used
        if not scoring.exhausted:
            scoring_review(path, answer.text, used, args.review)
        from harbor_agent_infra.recovery.resolution import protocol_domain

        closed = protocol_domain(path, trial)
        if closed:
            print(json.dumps(closed, indent=2, ensure_ascii=False))
            return 0
        if args.dry_run:
            print(
                json.dumps(
                    {
                        "action": "protocol_zero" if scoring.exhausted else "score_repair",
                        "trial_id": trial["id"],
                        "repairs_used": used,
                        "repair_limit": 2,
                        "dry_run": True,
                    }
                )
            )
            return 0
        runtime = (
            VgbRuntime.from_executable(args.runtime)
            if args.runtime
            else (VgbRuntime.from_environment())
        )
        task = Path(cfg["task"]["path"])
        import tomllib

        task_config = tomllib.loads((task / "task.toml").read_text())
        verifier = cfg.get("verifier") or {}
        timeout = verifier.get("override_timeout_sec") or task_config["verifier"]["timeout_sec"]
        multiplier = cfg.get("verifier_timeout_multiplier")
        timeout *= cfg.get("timeout_multiplier", 1) if multiplier is None else multiplier
        if verifier.get("max_timeout_sec") is not None:
            timeout = min(timeout, verifier["max_timeout_sec"])
        domain = asyncio.run(
            score_output(
                path,
                answer.text,
                runtime,
                evaluate=evaluate_final_response,
                timeout=timeout,
                review_path=args.review,
            )
        )
        print(json.dumps(domain, indent=2, ensure_ascii=False))
        return 0
    except (ValueError, OSError) as exc:
        print(f"Recovery action blocked: {exc}")
        return 1
