# 失败恢复闭环缺口修复计划

日期：2026-11-17（Asia/Shanghai）

类型：plan（已审核规则的针对性闭环修复）

状态：用户已批准，主体补修已提交为 `084704a`；既有测试结果见
[实施验收记录](../acceptance/2026-11-17-acceptance-failure-recovery-gap-fixes.md)，后续流程待修项见
[2026-11-22 独立复审意见](../audit/2026-11-22-audit-failure-recovery-independent-review.md)。尚未合并。

## 1. 目标

针对上一轮审查确认的三项未闭合行为，分别补齐状态判定、审批裁定执行和正式轮结案投影：

1. 加时评分账本区分失败尝试与未结束预约，只对确认失败的两次修复计尽预算零分。
2. 人工将 `pending_review` 裁定为 `engineering` 后，普通 recovery/merge 使用经核验的有效
   裁定派发，不要求改写原始自动分类。
3. 正式轮正常 `AgentTimeoutError` 协议零分同时满足“slot 已关闭、统计 reward 为 0”，
   使 run lifecycle 汇总不再仅因这类已关闭观测标记为 partial；Trial 原始执行错误继续保留。

本计划继承 [已审核的失败恢复规则计划](2026-11-16-plan-failure-classification-recovery-rules.md)
和“最终有效 reward 必须为 0、原始 verifier reward 只作审计证据”的明确口径。

## 2. 范围

### 纳入

- `timeout-rerun` 对评分修复预约状态、失败状态、完成状态和中断状态的判定。
- `pending_review` 经人工核验为工程错误后的有效处置视图；原始自动分类只读保留。
- 正常 formal `AgentTimeoutError` 在 Trial 级、run 级和汇总级的协议结案状态。
- 对应的 provider-free 单元/契约测试，现行操作文档与验收记录。
- 本工作继续在 `codex/failure-classification-recovery-rules` 独立分支；通过验收后仍等待用户批准合并。

### 明确不纳入

- **已落盘旧 Trial 的评分修复迁移。**按用户确认，这些旧 Trial 不会再进入评分修复，故不迁移
  `resume-scoring.json` 缺失的 attempts 次数，也不新增旧记录对账入口。旧格式在没有新账本时仍按
  fail-closed 规则阻断，不推测已用次数；这条历史边界不影响新 Trial：其首次评分创建共享账本，后续
  修复沿用同一账本。
- 底层评分进程存活探测、评分进程互斥锁或超时后的进程树回收。
- 其他能力错误/拒答的自动零分政策；本次只修复正常 Agent 协议超时的结案。
- 历史正式 Trial 原生 `result.json`、Verifier artifact、原始 reward 或已发布快照的回写。
- 正式实验重跑、重新评分、Docker/provider 调用或修改运行中的 Trial。
- 扩展已有 `timeout-rerun-review.v1` 为新的通用审批格式；本次验证其工程批准与评分修复
  预算的有效状态，审批入口仍按已冻结 campaign 契约执行。

## 3. 修复一：评分预约不等于失败

### 当前行为

`timeout-rerun/outcomes.py::verdict` 使用评分账本条目总数判断次数耗尽。两个 `reserved`、
`interrupted` 或其它尚未核实为失败的条目也会被判为 `scoring_zero`；这与共享评分服务及
native merge 的待对账结果不同。

### 拟议状态表

| 账本状态 | 是否消费一次修复额度 | `timeout-rerun` 处置 |
| --- | --- | --- |
| 无条目 | 否 | 有有效终答时等待人工评分修复批准；没有有效终答则 `pending_review` |
| `reserved` | 预约占用；尚非失败 | `review`/reconciliation required；不计零分，不重复调用评分器 |
| `interrupted` | 是，消费额度；结果待对账 | `review`/reconciliation required；不计零分 |
| `failed` | 是，确认失败 | 还有额度且本次修复另获人工批准时 `scoring_pending`；两次均 `failed` 时 `scoring_zero` |
| `completed` 且身份/答案哈希/评分 schema 有效 | 是，完成修复 | 返回其有效 domain result；采用实际 reward，不计协议零分 |
| ledger 损坏、身份不符或状态不合法 | 不可推定 | 阻止 campaign 发布；人工核对，不自动修复为 exhausted |

首次正式评分单独记在 `initial_scoring`，不消耗两次 repair 额度。两次 repair 必须都存在、
身份属于同一 Trial 且状态为 `failed`，才允许结案为协议零分。取消、进程崩溃或只有预约记录
不能单独满足“预算耗尽”。不新增对底层进程存活状态的侦测。

### 接口和实现范围

- 在 `recovery/ledger.py` 提供只读的评分账本状态摘要，返回 `initial_scoring`、repair 记录、
  failed/reserved/interrupted/completed 计数、绑定身份和 exhausted 判定；所有入口复用该摘要。
- `timeout-rerun/outcomes.py::verdict` 不再用 `len(attempts) >= 2` 直接归零。
- `timeout-rerun/execution.py::repair_score`、`timeout-rerun/merge.py` 使用同一 exhausted 判定；
  只有 completed 修复能成为有效 domain result。
- `timeout-scoring-repair.json` 作为兼容投影/导出保留，不再作为独立额度来源。

### 验收

- 两个 `reserved` 不归零；任意 `reserved` 与 `failed` 混合不归零；`interrupted` 不归零。
- 两个经核实的 `failed` 修复关闭为有效 reward 0，并绑定账本哈希、Trial 和 reason。
- 任一 `completed` 修复采用实际 reward，包括 0，不被后续 failed 记录覆盖。
- native merge、timeout scan、timeout merge 对相同评分账本返回相同 action、closed 状态、score 和 score source。
- ledger 损坏或身份漂移时发布失败，不生成 `protocol_zero`。

## 4. 修复二：人工工程裁定解除 pending-review 派发阻塞

### 当前行为

`RecoveryManifest.validate_for_dispatch` 直接检查自动分类必须为 engineering；
`recovery/claims.py` 与 native merge 也直接读取原始 slot 分类。因此即使审批记录已绑定证据，
并明确给出人工裁定 `category=engineering`、`action=agent_replacement`，原始 `pending_review`
仍会在派发或 merge 时被拒绝。

### 目标模型

- `failure_classification` 保留最初自动判定及其证据/置信度，不因人工裁定改写。
- `metadata.approvals` 保存人工裁定：批准 ID、源 Trial、当前失败 Trial/result SHA、执行条件 SHA、
  原始分类、裁定分类、phase、action、已用次数、下一序号、授权文本及人工身份。
- 验证通过后生成只用于本次动作的 `effective_classification=engineering`，不回写原 slot。
- 有效审批必须满足 `action=agent_replacement`、人工裁定类别为 engineering、阶段非 scoring、
  原生 Trial 身份和当前证据哈希一致、`budget_used` 等于共享账本已确认次数、
  `next_ordinal=budget_used+1` 且小于等于 2。
- `pending_review` 在没有该裁定时不能派发。被人工裁定为 capability/score-only 的决定不能进入 Agent executor。
- 原结果已有可信官方评分或有效能力观测时仍拒绝择优替换；只有已有契约认可的、证据齐全的
  `invalid_answer` 审核例外可以将错误服务代答转为工程处理。

### 接入点

- `recovery/claims.py` 暴露 `effective_classification(manifest, slot)`，集中验证并返回只读裁定视图。
- `RecoveryManifest.validate_for_dispatch`、`RecoveryExecutor.prepare_job_config` 和 dispatch
  共用该结果。
- `native_plan._add_recovery` 校验审批中的有效工程裁定，而不是要求改写 manifest 中的自动分类。
- `native_plan._select` 仅按经验证的裁定将被审核为工程错误的候选纳入排序；不依赖分数高低，
  仍执行原始有效答案保护及“较早待审候选阻止跳选”的规则。
- recovery metadata、merge provenance 和审计报告同时保存 `original_classification` 与
  `adjudicated_classification`，让后续 audit 能解释为什么批准了 Agent 替代。

### 验收

- 原始分类为 `pending_review`、证据绑定的人工 engineering 裁定可以 dry-run 和派发。
- 陈旧 Trial/哈希、错误条件、scoring phase、capability 裁定、错误预算/序号均在创建 Job 前拒绝。
- 有效原生答案/评分不会因工程批准被替换；invalid-answer 例外必须完整绑定答案和产物哈希。
- 原始 manifest 自动分类仍是 `pending_review`；新合并快照保留自动分类和人工裁定来源。
- 第二个输出目录或并行执行者不能重复消费同一裁定。

## 5. 修复三：正式 Agent timeout 零分关闭 run

### 当前行为

`RunEventSink.project` 已将 Agent timeout 记录投影为协议零分，但保留了 failed lifecycle。
`run_paired_jobs.write_outputs` 仍直接以 `GroupRunResult.status` 和 Harbor `n_errors` 将整轮标为
`partial`。因此同一正常超时已经评分为 0、audit 也能跳过，却会让正式 run 汇总仍显示未结案。

### 拟议状态和统计口径

每条记录保存两组独立事实：

| 字段 | protocol timeout 后的值 | 说明 |
| --- | --- | --- |
| `execution_status` / `run_lifecycle_status` | failed | Harbor 原生执行确实发生超时，不掩盖原始生命周期 |
| `protocol_completion_status` | completed | 冻结预算耗尽是有效且已处理的实验观测 |
| `effective_reward` / `vgb_domain_result.scores.score` | 0.0 | 选定统计口径的 reward 必须为 0 |
| `score_source` | `protocol_zero` | 标明来自协议判定，不声称原 verifier 自然算出 0 |
| `effective-reward-disposition.json` | 记录原始 verifier reward、Trial/result SHA 和零分理由 | 原生结果只作审计证据，不进入有效代表统计 |

run 的容器/执行错误计数继续反映真实 Harbor 错误；验收关闭状态改由统一 slot dispositions
计算。仅当组内每个预定 slot 均有有效评分或已批准的终态 disposition、没有 `pending_review`、
没有缺失 slot、没有未结算 run-controller error，且每个 group 的 Harbor Job 已终态返回时，
正式结果可标记 `status=completed`、`partial_run=false`。一个已处理的 `AgentTimeoutError`
保留在 errors/failure summary，但本身不阻止 formal completion。

有非 timeout 的未分类错误、verifier 待审、取消、活动/未返回 Job 或产物不完整时，run 继续为
`partial`/`cancelled`/`running`，不能因为某些其他 slot 的 timeout 已计零而关闭。

### 接入点

- Trial record 加入显式 disposition/status 字段；不靠单一 `failure_mode` 字符串推断关闭状态。
- `RunEventSink.project` 使用统一 resolver 写入 timeout protocol disposition 和 effective reward，
  同时将原生 Trial/result/artifact 留在 raw evidence。
- `run_paired_jobs.write_outputs` 按完整 slot 覆盖和有效 dispositions 计算验收状态；Harbor
  原始 `n_errors` 仍单独输出，不作为唯一关闭条件。
- `hai audit` 将已关闭的协议零分记入“已处理零分”和“原生执行错误”两项统计；不再重复产生
  pending recovery slot。`hai summary` 只使用 effective reward=0。
- `resume.synchronize` 和两个 merge 投影应用同一 effective reward projection：选定代表及代表 Job
  的 reward 为 0，原生非 0 reward 只保存在不可变尝试证据及 disposition provenance。

### 验收

- 单个正常 Agent timeout 可完成完整正式矩阵结案，样本分母完整，reward 为 0，原生 error 仍可见。
- 同组 timeout 与有效成功混合时可结案；timeout 与未分类/verifier pending 混合时不能结案。
- timeout 后若原生 verifier 评出非零值，选定代表/Harbor 汇总/summary reward 仍为 0；原始 Trial 和
  verifier artifact 保留原非零值并由 SHA 绑定到 disposition。
- group 未完成、Job 没有终态、重复或遗漏 slot、controller error 时不报告 completed。
- 将同一记录送入 audit、resume projection、native merge 和 timeout merge，effective reward 和
  score source 一致。

## 6. 测试和执行边界

先新增上述三组 provider-free 单元/契约测试，再执行相关恢复、resume、merge、timeout 和正式 run
测试。最终完整离线回归使用锁定 Python/uv 环境；Docker gate 仅使用本地锁定镜像、FakeAgent 和
合成评分器。此计划不启动 formal run、模型调用、真实 provider 或私有 VGB 重评。

用户批准此修复计划后，才在当前独立分支实施；完成测试和审查报告后再单独请求合并批准。
