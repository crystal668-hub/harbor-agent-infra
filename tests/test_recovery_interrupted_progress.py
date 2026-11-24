import json

import pytest

from harbor_agent_infra.timeout_rerun.outcomes import invalid_answer_review
from harbor_agent_infra.timeout_rerun.plan import digest, object_digest


@pytest.mark.parametrize('mutation', [None, 'score', 'text', 'hash', 'final', 'timeout'])
def test_interrupted_codex_progress_requires_bound_parse_error_zero(tmp_path, mutation):
    def write(relative, value):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value))
        return target

    text = 'Stopping the slow optimization and restarting it.'
    if mutation == 'final':
        text = 'FINAL ANSWER: candidate'
    path = write('result.json', {
        'finished_at': '2026-11-24T07:59:06Z',
        'exception_info': {'exception_type': (
            'AgentTimeoutError' if mutation == 'timeout' else 'NonZeroAgentExitCodeError'
        )},
    })
    write('agent/trajectory.json', {
        'agent': {'name': 'codex'},
        'steps': [{'source': 'agent', 'message': text}],
    })
    write('verifier/vgb-evaluation.json', {
        'vgb_status': 'scored',
        'domain_result': {
            'scores': {'score': 1 if mutation == 'score' else 0},
            'failure_type': 'parse_error',
            'raw_answer': {'response': 'different' if mutation == 'text' else text},
        },
    })
    evidence = {
        'answer_sha256': object_digest(text), 'authorization': 'User approved replacement',
        'reason': 'Interrupted progress is not a submitted answer',
        'files': {str(p.relative_to(tmp_path)): digest(p)
                  for p in tmp_path.rglob('*') if p.is_file()},
    }
    if mutation == 'hash':
        evidence['files']['agent/trajectory.json'] = 'stale'
    decision = {'category': 'engineering', 'action': 'agent_replacement',
                'invalid_answer': evidence}
    args = (path, {'harness': 'codex'}, decision, {'status': 'completed', 'score': 0})
    if mutation is None:
        with pytest.raises(ValueError):
            invalid_answer_review(*args)
        assert invalid_answer_review(*args, allow_interrupted_progress=True)
    else:
        with pytest.raises(ValueError):
            invalid_answer_review(*args, allow_interrupted_progress=True)
