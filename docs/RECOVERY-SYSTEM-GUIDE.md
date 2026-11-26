# 失败审计、恢复与合并

本手册处理已结束运行的失败，流程为 audit → 人工审查 → recover → merge → summary。
原始运行意外中断使用 [resume](RESUME-GUIDE.md)；明确修订协议的加时执行使用
[timeout-rerun](TIMEOUT-RERUN-GUIDE.md)。各入口的执行对象不同；失败判定及评分修复共用内核和账本。

## 前提与输入

- 原始运行保留 protocol、slot 身份、冻结 JobConfig、公开任务、原生 Trial 结果与评分证据。
- 本机具备对应 YAML、provider/bridge 环境、VGB runtime 和原冻结镜像。
- 恢复使用冻结 JobConfig；当前 YAML 用于校验和本机环境解析，不能直接替换历史条件。
- 正式路径为 run-artifacts/formal/<harness>-<provider>-repeat<N>/。本文 NEW_* 均为待替换的新路径。
- 2026-11-19：合并读取Trial旁的`operator-recovery-outcome-*.json`人工裁定。
  裁定须绑定Trial身份、任务及可迁移的评分证据哈希；已有官方评分（含0分）可按明确批准
  纳入有效代表，正常7200秒超时可按批准纳入协议零分。原始执行异常保留，
  协议零分不生成伪造的官方Verifier产物；此前这些裁定仅登记、未被合并器读取。

## 1. 审计并审查证据

    uv run --locked --python 3.12 hai audit '<run-id>' \
      --artifacts-dir run-artifacts/formal --output '<existing-review-dir>/audit.json'

--output 的父目录应已存在。省略该参数会写原 run 的 recovery-manifest.json；
重复 audit 前保全已有清单和批准记录。审计只生成建议，低置信度兜底分类不是根因结论。
核对原生结果、最终答案、阶段日志与评分产物；汇总为空时不能仅凭 audit 零失败认定完成。

| 证据结论 | 处理 |
| --- | --- |
| 镜像、鉴权、路由或持续传输等工程无效 | 确认原 slot、原因和替代预算后审批恢复 |
| 正常预算超时、错误答案、有效零分等能力观测 | 保留，不因分数低或希望成功而替代 |
| 评分器故障，已有执行输出 | 保全输出并单独修复评分；recover 不是仅重评入口 |
| OOM、SIGKILL、未知非零退出或证据冲突 | 保持待审，先定位原因，不自动转为工程失败 |

## 2. 清单与审批契约

[RecoveryManifest](../src/harbor_agent_infra/recovery/manifest.py) 是执行输入。
应基于 audit 的完整清单另存审核版，保留原始分类与证据，不手工从零拼装缺失身份的最小 JSON。

| 字段 | 用途 |
| --- | --- |
| run_name、run_category、metadata | 来源运行、类别、定位及批次/条件变更信息 |
| slots[].job_name / task_id / original_trial_id / original_run | 失败 slot 与原始 Trial 身份 |
| slots[].failure_classification | category（engineering/capability/pending_review）、phase、reason、evidence、confidence、review_required |
| slots[].substitution_count / max_substitutions | 已用与允许的工程替代次数 |
| metadata.approvals | 每项 recovery-approval.v2，绑定当前 Trial、源证据、动作和预算 |
| slots[].approved、approved_slot_ids | 旧清单只读兼容字段；不再单独授予执行资格 |

slot_id 为 job_name::task_id。category 使用小写 engineering、capability、pending_review。
RecoveryManifest.approve_slot() 只同步旧展示字段，不制造人工授权。新派发必须提交 metadata.approvals。
只有已绑定当前 Trial/证据哈希、可替代且未耗尽预算的 engineering 项可执行，
`max_substitutions` 必须为 2；清单加载、dry-run 和 Job 创建前均会校验。
每次实际失败替代也消耗预算；派生快照重新审计后不能清零次数或自动继承上一批批准。

正式实验拒绝 `--auto-approve-substitutable`。临时 run、合成 fixture 和 provider-free 回归可使用，
并写入 `approval_source=auto_test`；正式恢复逐项批准必须写入 `approval_source=human`。
仅评分修复使用 `hai score-repair TRIAL_RESULT --review REVIEW --runtime VGB_PYTHON`；先加 `--dry-run` 核对证据和剩余额度。

分类器只有 `engineering`、`capability`、`pending_review` 三类。未知错误、OOM、原因不明的
137/143 及 verifier/评分异常默认是 `pending_review`；只有人工审核后才能决定工程替代或评分修复。
正常 `AgentTimeoutError` 是 capability 观测，按协议计 0 分并可结案，不进入普通工程恢复待办。
同一 slot 的工程替代和评分修复均由统一 `attempt-ledger.v1` 记录；各自最多追加两次，耗尽后
写入 `protocol_zero`，该 slot 的最终有效 reward 固定为 0，不能采用原生 verifier 返回的非 0 值。
`scoring_source` 标明此 0 是协议裁定；原始 Trial、Verifier artifact 和 reward 留在 attempt evidence，
保持原样以供审计，不进入选定代表的 reward、汇总或验收分数。选定记录和代表 Job 的有效
`verifier_result.rewards`、VGB domain score 均为 0；disposition 记录原始 reward 与覆盖原因。
当前账本不提供“底层评分进程尚未结束时禁止下一次评分”的运行时门禁；该并发约束不属于本次改动。

### 评分与结案接口收敛（2026-11-22）

评分首次调用与两次修复仍使用 `attempt-ledger.v1`。所有读取入口通过 `ScoringState` 校验
Trial、task checksum、答案/评分条件哈希、每条 repair 的 Trial/ordinal/reservation 和评分 schema。
有效 completed 结果优先于耗尽判定；`reserved`/`interrupted` 待对账；只有两次经验证的 failed
且没有有效结果时才判协议零分。结论可从账本只读推导，`protocol-zero.json` 是可补写的证据投影。

每条 `recovery-approval.v2` 评分批准只授权一次追加调用，`budget_used` 必须等于当前已用次数。
第一次修复失败返回待审；第二次需要新批准 ID 及 `budget_used=1`。不再为同一个批准 ID 自动添加
后缀以连用两次。预约事务再次核对预期额度，目录复制不能刷新授权。

`effective-reward-disposition.v2` 统一投影协议零分与成功修复评分：`score_source` 为
`protocol_zero`、`score_repair` 或 `initial_scoring`；保存 `effective_reward`、原生 verifier result、
源证据摘要和评分账本来源。选定 Trial、代表 Job 和 Infra 汇总采用同一有效分数，原始证据保留。
`execution_status`/`run_lifecycle_status` 和 errors 仍描述原生执行；`protocol_completion_status`
及 group/run 完成状态依据有效 disposition，不能仅凭原生错误计数降为 partial。

`native-merge-plan.v2` 使用按 Trial ID 索引的 `attempt_adjudications`，取代会被后续批准覆盖的
slot 级单个裁定字段。每项包含原自动分类、人工裁定、证据 SHA 和批准信息；裁定只作用于绑定的
原始尝试或候选，不允许跳过未经裁定的较早待审候选。历史原件不回写。

### 中断尝试身份缺失的合并对账（2026-11-26）

首次工程恢复已经执行但未持久化 Trial UUID 时，不制造 UUID，不把第二次改称第一次。
合并输入可在 `metadata.interrupted_attempts` 登记 `interrupted-recovery.v1` 收据，绑定原槽位、
第二次 Trial UUID／结果 SHA-256、首次证据目录及其完整文件哈希。证据必须位于输入的
`interrupted-evidence/`，包含旧 Trial 配置、人工重派授权及两次工程额度账本；账本须为
第一次 interrupted、第二次 completed，且第二次结果哈希一致。配置只允许 Trial 名称／目录不同。
已有原生 result 或 checkpoint 的尝试必须走正常合并，不能借此略过有效结果或待审失败。

此入口只支持合并对账，不授权派发或刷新额度。合并代表仍为第二次原生 Trial，
`substitution_count=2`；首次无 UUID 的记录单列为 `interrupted_attempts`，会话、既有评分和
授权随快照归档。有效原始结果不得任意替换、连续额度及最多两次恢复的规则继续生效。
多批次归集须以互不重复的 Trial 来源构造合并输入；viewer 中的复制结果不作为额外尝试。
第二次工程授权的 `trial_id/result_path/result_sha256` 应绑定第一次失败的恢复 Trial，
`original_trial_id` 仍指向原始槽位锚点；更正需保留旧授权与修正收据。

### 审批和迁移接口（2026-11-16）

`metadata.approvals` 是逐 slot 的批准数组。每条使用以下字段：

```json
{
  "schema_version": "recovery-approval.v2",
  "approval_id": "<unique authorization ID>",
  "approval_source": "human",
  "authorization": "<explicit user authorization>",
  "reason": "<diagnosis>",
  "category": "engineering",
  "phase": "agent_execution",
  "action": "agent_replacement",
  "run_id": "<original run>",
  "slot_id": "<original Job>::<task>",
  "original_trial_id": "<original Trial UUID>",
  "trial_id": "<current failed Trial UUID>",
  "task_name": "<task>",
  "result_path": "<current native result.json>",
  "result_sha256": "<result file SHA-256>",
  "conditions_sha256": "<canonical config digest>",
  "budget_used": 0,
  "budget_limit": 2,
  "next_ordinal": 1
}
```

2026-11-24：对Codex非零退出后误评分的中断进度说明，人工恢复批准可绑定ATIF文本、原生结果与Verifier产物；仅接受与该文本完全一致的parse_error零分，拒绝正分、包含FINAL ANSWER的文本、过时哈希及正常超时。支持preinstalled Codex的import_path身份；原始评分和自动分类保留。此路径仅用于显式批准的工程替代，不更改最终答案识别或加时补跑默认规则。

`trial_binding()`（recovery/review.py）计算 Trial、结果和条件绑定；它只生成身份，
不授予批准。已有替代历史而共享账本尚未登记时，`history` 必须逐项提供原生失败结果的
`path` 和 `sha256`；运行不会仅凭 `substitution_count` 导入消耗。
无效服务代答的替换还需已有 `invalid_answer` 完整证据审核，不能直接替换有效低分结果。

`hai recovery-migrate OLD_MANIFEST` 输出只读预览；`--output NEW_FILE` 只允许新文件。
旧 `scoring` 和低置信度未知能力兜底变为 `pending_review`，旧批准不自动升级为新执行资格；
原文件保留。历史人工授权可作为审批依据，须重新绑定当前证据和预算。

控制状态默认位于 `~/.local/state/harbor-agent-infra/`，所有工作树和产物目录共用。
`HAI_CONTROL_STATE_DIR` 用于隔离测试/执行环境，生产运行须持续使用同一控制目录；
不得切换该目录以刷新预算。Trial 旁的 `attempt-ledger.json` 是评分证据副本，
删除副本或复制旧目录不会重置同一 Trial 的宿主机消费记录。
文件锁仅保护账本事务，不锁定底层评分进程的整个生命周期；该运行时门禁不在本次范围内。

## 3. 预览与执行

    uv run --locked --python 3.12 hai recover '<reviewed-manifest.json>' \
      --config 'configs/experiments/<subset>/<harness>/vgb-<model>.config.yaml' \
      --output-dir 'run-artifacts/formal/<run-id>-recovery-batch<N>' --dry-run

预览通过且范围获批后，移除 --dry-run 执行。正式预览必须带 --config；不带时只列出获批项，
不验证真实 JobConfig。恢复将每个获批 slot 材料化为一个单任务 Harbor Job，受冻结并发上限约束。
<subset> 必须与原始冻结 benchmark 一致；先核对原始 protocol 和任务 track，再选对应子集配置。
metadata.batch_concurrency 可显式降低该批次并发；不改变每 Trial 的 CPU、内存、时限或重试策略。

执行写 recovery-state.json、逐 Job 元数据及 recovery-result.json。目录必须全新；
崩溃或取消的旧批次需先从落盘证据对账，再审查下一批，不重复使用目录或已消费批准。
每个批准 slot 在宿主机共享控制目录登记当前替代序号；复制批准到其他目录或工作树、
并发派发同一序号会被拒绝。无法确认是否已启动时保留预约，等待人工对账。

模型、镜像、任务、资源和提示等条件变化不能靠修改 YAML 隐式进入旧 Job。
受支持的转换需在 metadata.condition_change 声明明确授权和完整身份；
Codex provider 转换格式见 [跨 provider 手册](CROSS-PROVIDER.md#冻结-job-的恢复条件)。

## 4. 核验并发布合并快照

    uv run --locked --python 3.12 hai merge \
      'run-artifacts/formal/<original-run>' \
      'run-artifacts/formal/<recovery-batch1>' 'run-artifacts/formal/<recovery-batch2>' \
      --output-dir 'run-artifacts/formal/<new-merged-snapshot>' --dry-run

传入完整所需恢复链，核对预览后移除 --dry-run 发布。只有一批时删除第二个恢复路径。
已授权的受支持条件变化还须显式 --allow-runtime-condition-change；该标志不是任意跳过校验的开关。
2026-11-08：除声明式Codex自定义Responses provider转换外，合并器新增受控OpenClaw
preinstalled到preinstalled镜像转换。需要显式授权/精确批准scope，哈希绑定目标运行锁和
materialized_snapshot，任务原始/目标目录checksum可复核，且除task.toml镜像身份外输入完全相同。
目标image/manifest须匹配绑定锁，包版本、模型、资源、时限、重试、网络和Agent其他设置不变；
每Job条件声明与批准清单一致。新快照使用入选Trial对应任务输入，并归档旧镜像任务输入。
未声明、缺哈希或超范围变化仍拒绝；不存在按历史condition ID直接放行的白名单。
其他harness预装迁移不因此获得支持，旧快照仍按其原始条件解释。


合并必须能核对每个获批 slot 的最终 outcome、原生 Trial、任务/配置身份及 VGB artifact/reward 一致性。
选择较早的有效代表，不按最高分选择；待审证据会阻止跳到后来的成功尝试。
预算耗尽且无有效代表时按账本生成 `protocol_zero` 代表，所选 Harbor reward 与 VGB domain score
均设为 0。代表 Job 另存 `effective-reward-disposition.json` 绑定原生非 0 reward；
原始失败和全部尝试证据保留，非 0 原始 verifier reward 不参与正式统计。
合并不执行 Agent、不自动重评，也不覆盖原始和恢复来源。

| 新快照产物 | 含义 |
| --- | --- |
| jobs/ | 每组一个整合 Harbor Job，每个原 slot 一个代表 Trial |
| evidence/attempts/ | 全部原生尝试证据，包括未选中项；不进入 Viewer Job 扫描 |
| per-record/、results.json、events/、manifests | 与代表视图一致的投影及统计 |
| merge-metadata.json | 选择理由、来源哈希、替代次数与全部尝试消耗 |

原 Trial UUID、评分和真实生命周期异常保留；正式样本总数不随恢复次数增加。

## 5. 汇总与继续审查

    uv run --locked --python 3.12 hai summary 'run-artifacts/formal/<selected-snapshot>'
    uv run --locked --python 3.12 hai analyze 'run-artifacts/formal/<selected-snapshot>'

summary 统计选定代表，analyze 用于恢复诊断。每个原始 run 只传一个选定快照；
代表累计时长与所有尝试耗时/成本不同，字段见 [CLI 参考](CLI-REFERENCE.md#最终-slot-累计运行时长)。
仍有恢复缺口时，对派生快照重新 audit、核对消耗并重新审查，不自动循环重跑。

显式能力零分可通过Trial旁的`operator-scoring-disposition.json`记录（schema
`capability-zero-disposition.v1`），适用于已审核的VgbVerifierError或OpenClawAgentIncompleteError，
必须绑定Trial/task、评分相关原生证据哈希、用户授权及数值0；不覆盖已有有效Verifier评分，
不改写原生异常或冒充VGB reward。合并只物化授权投影，既有baseline零分也先验证原记录/授权哈希，
随后在新快照记入applied_source_score_dispositions，避免路径迁移后重复应用旧记录哈希。

2026-11-16：同一disposition仅可将`ApiRateLimitError`计为最终capability zero，当且仅当
恢复Trial原生异常明确含retry-exhausted HTTP 429、recovery metadata与批准清单绑定同一原slot、
当前attempt为第2/2次、Trial与metadata/manifest哈希匹配、用户显式批准`further_reruns_allowed=false`。
该路径不改变HTTP 429的原生异常分类，不提供第三次重跑，也不适用于首次429或预算未耗尽情形。

## 常见阻塞

| 现象 | 检查顺序 |
| --- | --- |
| audit 返回零失败但原生 Trial 有异常 | 根 results/per-record 是否完整；先核对原生证据和投影 |
| dry-run 找不到冻结 Job 或任务 | manifest 来源目录、原 JobConfig、task_name 与原 Trial 身份是否一致 |
| recover 没有获批项或拒绝执行 | approved、可替代分类、已用次数以及条件声明 |
| merge 冲突或缺少 outcome | 批次是否结束、所有获批 slot 是否有最终结果、来源链是否完整 |
| 新 YAML 未生效或条件不匹配 | 冻结配置优先；使用受支持的显式条件变更，不能改旧快照绕过 |

实现入口：[auditor](../src/harbor_agent_infra/recovery/auditor.py)、
[executor](../src/harbor_agent_infra/recovery/executor.py)、
[native_plan](../src/harbor_agent_infra/recovery/native_plan.py)、
[native_snapshot](../src/harbor_agent_infra/recovery/native_snapshot.py)。
