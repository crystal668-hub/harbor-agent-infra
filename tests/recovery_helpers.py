"""Evidence-bound human decisions for synthetic recovery fixtures only."""

import uuid
from pathlib import Path

from harbor_agent_infra.recovery.review import trial_binding
from harbor_agent_infra.resume.io import write_object


def approve_fixture(manifest, root: Path):
    manifest.metadata.update(run_dir=str(root), approval_source="human")
    decisions = []
    for slot in manifest.slots:
        if not slot.approved:
            continue
        path = root / "jobs" / slot.job_name / slot.original_trial_id / "result.json"
        if not path.is_file():
            write_object(
                path,
                {
                    "id": slot.original_trial_id,
                    "task_name": slot.task_id,
                    "config": {},
                    "exception_info": {"exception_type": "NetworkError"},
                },
            )
        decisions.append(
            {
                **trial_binding(path),
                "schema_version": "recovery-approval.v2",
                "approval_id": str(uuid.uuid4()),
                "approval_source": "human",
                "authorization": "Synthetic human approval for isolated test",
                "reason": "Fixture engineering fault",
                "category": "engineering",
                "action": "agent_replacement", "phase": "agent_setup",
                "run_id": manifest.run_name,
                "slot_id": slot.slot_id,
                "original_trial_id": slot.original_trial_id,
                "next_ordinal": slot.substitution_count + 1,
                "budget_used": slot.substitution_count,
                "budget_limit": 2,
                "result_path": str(path),
            }
        )
    manifest.metadata["approvals"] = decisions


def approve_score(path, *, answer="42", used=0):
    from harbor_agent_infra.recovery.ledger import digest

    decision = {
        **trial_binding(path),
        "schema_version": "recovery-approval.v2",
        "approval_id": str(uuid.uuid4()),
        "approval_source": "human",
        "authorization": "Synthetic human score-only repair approval",
        "reason": "Synthetic scoring infrastructure failure",
        "action": "score_repair", "execution_validity": "valid",
        "category": "engineering",
        "budget_used": used,
        "budget_limit": 2,
        "answer_sha256": digest(answer),
    }
    write_object(path.parent / "scoring-review.json", decision)
    return decision
