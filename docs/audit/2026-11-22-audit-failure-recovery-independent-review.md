# 失败分类与重跑规则独立复审

日期：2026-11-22（Asia/Shanghai）

类型：audit（提交核对、独立子代理审查与合并准备）

状态：本报告保留对 `084704a` 的历史审查意见；待修项随后已按 TDD 修复，最终代码为 `26dfc67`，
详见[修复与验收记录](../acceptance/2026-11-22-acceptance-failure-recovery-tdd.md)。后续已于同日经用户授权合入本地 main。

## 1. 审查版本与范围

- 审查分支：`codex/failure-classification-recovery-rules`。
- 审查代码提交：`084704a2d0643c972948b3ceb09bad5427e2ba8d`。
- 对照主分支：`4c7b98f1ffb200cbd73e9f47d6e270cc63419504`。
- 共同基线：`5dd4701c01df7c6004b5c8042c33d24e154f8061`。
- 独立审核子代理：`independent_failure_rules_review`；只读审查完整提交后的代码与两份计划。
- 依据：[失败恢复规则计划](../plan/2026-11-16-plan-failure-classification-recovery-rules.md)、
  [闭环补修计划](../plan/2026-11-17-plan-failure-recovery-gap-fixes.md)。

用户已排除的旧评分记录迁移和底层评分进程存活/互斥门禁不作为本次缺陷。
所有行为复现使用临时合成 Trial 和隔离的 `HAI_CONTROL_STATE_DIR`，未运行 Docker、provider、
真实 VGB 评分，未修改正式产物。主分支内容与指针保持原状。

## 2. 提交记录核对

最初五个功能提交 `7ad8035`、`2aaedfd`、`095839e`、`44a5a5b`、`097e669` 已存在。
三项主体补修此前位于未提交修改中，计划和验收文件此前未跟踪。本轮完成：

| 提交 | 内容 |
| --- | --- |
| `2183818` | RC1 环境默认值、模板和手册；与 main 已有 `220fac9` 补丁等价 |
| `084704a` | 三项主体补修的代码、测试、计划、验收记录与索引，共 15 个文件 |

提交前完整工作树与上一轮审查快照 `0936915705194c96206fc69062927e67cc8da48e` 内容相同。
本轮提交过程中仅清理两份新增 Markdown 的行尾空格；产品代码和测试与上一轮审查快照一致。
因此，未提交是合并会遗漏改动的问题，但并不是上一轮复现只读取旧 HEAD 的原因。
独立审核开始和结束时工作树均干净。失败恢复功能提交没有进入 main。

## 3. 已解决的主体行为

| 计划事项 | 独立确认结果 |
| --- | --- |
| 评分预约不等于失败 | `reserved`、`interrupted` 已进入待对账；不再仅凭两条记录自动归零 |
| 初始待审的人工工程裁定 | 绑定证据、阶段、动作和预算的裁定可通过派发校验；原自动分类保留 |
| 正式轮正常 Agent timeout 结案 | 已增加协议完成字段；formal 汇总可接受已关闭超时；有效 reward 投影为 0 |
| 两类预算和自动批准门禁 | 两次追加上限、工程 claim 原子占用、正式禁自动批准及临时 FakeAgent 限制均有实现 |

不应再将上述基本行为笼统列为“尚未实现”。以下缺口涉及后续投影、连续候选或异常持久状态。

## 4. 正常工作流的审改意见

### F1 / P1：成功修复评分未进入有效代表 reward

触发：新 Trial 因 `VgbVerifierError` 结束，原生 `verifier_result=None`；经人工批准后，
`score_output()` 成功评分为 `0.75`，随后执行 native merge 或 resume synchronize。

独立复现：

```text
assessment = valid
domain score = 0.75
merged representative verifier_result = None
Harbor Job reward_stats = {}
Harbor Job mean = 0.0
resume synchronize = ValueError: Native reward differs from scoring artifact
```

[consolidated_job.py](../../src/harbor_agent_infra/recovery/consolidated_job.py) 的有效 reward 投影
仅处理 `protocol_zero`；[resume/projection.py](../../src/harbor_agent_infra/resume/projection.py)
仍要求非协议零分与原生 reward 一致。保留原始失败证据本身正确，但投影视图没有采用已验证的修复评分。

建议：统一投影协议零分和经验证的修复评分，代表 Trial、代表 JobStats、resume 和 summary 使用
同一有效分数；原生 Trial 及原 reward 留在证据中。增加“修复成功 → merge / resume → summary”
测试，同时覆盖 0 和非 0 成功评分，不能靠回写原始 Trial 消除不一致。

### F2 / P2：第二轮工程批准未作用到对应的第一轮候选

触发：原始 unknown → 人工工程裁定 → 第一次替代仍 unknown → 对第一次替代作绑定的人工工程裁定
并批准第二次替代 → 第二次替代得到有效评分。

两份 manifest 的派发校验均通过，但 native merge 输出：

```text
conflicts = []
action = review
selected = None
candidate_validities = [review, valid]
substitution_count = 2
```

[native_plan.py](../../src/harbor_agent_infra/recovery/native_plan.py) 的 `_add_recovery()`
保存 slot 级裁定，`_select()` 据此修改原始 Trial 的有效类别，却没有改变被批准替换的第一条
candidate。已有 `replacement_adjudications` 是另一条路径，不应要求用户再手动重复授权。

建议：按批准的 `trial_id` 和 result SHA，将有效裁定应用到对应原始尝试或候选；保留原自动分类。
补充连续两次人工裁定的完整 merge 测试，同时验证未经裁定的早期候选仍阻止跳选。

### F3 / P2：后续 merge 将已关闭的正常超时重新标为 partial

触发：单 slot 的正常 `AgentTimeoutError` 已协议结案，源 manifest 为 completed，执行 native merge。

独立复现：domain 仍为 `closed=true / protocol_zero`、有效 reward 仍为 0，但输出变为
`status=partial / partial_run=true / group.status=failed`。

[native_snapshot.py](../../src/harbor_agent_infra/recovery/native_snapshot.py) 仍以原生错误计数
决定完成状态。resume 的 group summary 同样在
[projection.py](../../src/harbor_agent_infra/resume/projection.py) 中按 `n_errored_trials`
标记 failed；主代理复现了 run completed、group failed 的矛盾状态。

建议：错误计数继续反映真实执行错误，group/run 结案单独依据所有 slot 的有效 disposition；
formal、native merge、resume 共用该语义。补充成功、已关闭超时、待审和缺失 slot 的组合测试。

## 5. 崩溃与完整性边界

### F4 / P2：两次失败落账后、零分结案文件写入前崩溃

[scoring.py](../../src/harbor_agent_infra/recovery/scoring.py) 先导出两次 failed 的账本，再写
`protocol-zero.json`。在两步间中断，会留下合法完整的失败账本但没有结案文件。

相同状态下，timeout verdict 为 `scoring_zero`，native assessment 为 `(scoring_pending, None)`。
重新执行 score repair 可以补写零分，但只读入口本身不一致。

建议：统一验证后从账本推导处置，零分文件可幂等补写；只读判定不应因 sidecar 尚未生成而改变语义。
这不涉及被排除的底层进程探测门禁。

### F5 / P3：账本完整性校验不完整

[ledger.py](../../src/harbor_agent_infra/recovery/ledger.py) 未全面核验 task checksum、每条修复
的 Trial 身份、reservation/ordinal 唯一性以及 domain task/track。合成漂移和误复制场景中：

- 更改 Trial task checksum 后，旧修复评分仍被接受。
- entry 指向另一 Trial、domain 指向另一 task 时，修复分数仍被接受。
- 两条 failed entry 属于其他 Trial，仍可导致当前 Trial 被判 `scoring_zero`。

这些复现依赖文件漂移、误复制或损坏，未证明正常单调用流程会自行生成这种数据，故不与 F1—F3
同级。建议在成功复用和耗尽判定前执行统一完整性校验；证据不足时阻断，不推测分数或次数。

### F6 / P3：initial completed 与 failed repairs 的异常组合

合成有效 `initial_scoring=completed / score=0.75` 加两条 failed repairs：timeout 接受 0.75，
`score_output()` 却先判耗尽并持久化协议零分。正常流程应在首次评分成功后停止，故这是异常组合状态。

建议：所有有效 completed 结果在耗尽前处理，或将这种组合明确判为需对账；不能跨入口一边接受、一边归零。

## 6. 计划与实现口径

补修计划状态表写明“还有额度且本次修复另获人工批准”；实现仅在循环外验证一次 `budget_used=0`
的批准，随后使用 `approval_id:0`、`approval_id:1` 连续执行两次修复。
[test_failure_policy.py](../../tests/test_failure_policy.py) 已明确预期一次批准执行两次。

这是原有实现、测试与计划之间的语义冲突，不是本轮提交新引入的回归，也没有突破两次总额度。
按已审计划默认应逐次批准：第一次失败后返回待审，第二次要求 `budget_used=1` 的有效新批准。
若选择一次授权两次，应先明确审批中额度范围并同步计划，而不能通过给 approval ID 加后缀隐含扩权。

子代理还提示 timeout 的既有拒答零分规则。主代理复核用户原澄清针对 Agent 与 verifier 超时的区分，
补修计划又明确不扩展其他能力错误/拒答政策，因此本轮不将既有加时拒答政策列为新增阻塞项。

## 7. 与 main 的合并兼容性

- 主代理与子代理均执行只读 `git merge-tree`，未实际 merge、rebase 或更改 main。
- 文本冲突：`docs/README.md`、`tests/test_resume.py`。
- 自动合并的 `recovery/native_plan.py` 中，main 新增 operator-timeout 分支使用 `execution`，
  但开发分支已删除原定义；合成文件第 230 行 Ruff 检出两处 F821。
- 上一轮隔离合并预览的相关测试为 47 passed、2 failed，失败均为该 NameError；本轮对已提交
  HEAD 再预演确认仍存在。它是合并后问题，不是当前分支运行时错误。

修正 F1—F4 和审批口径后，再整合最新 main，保留其人工结果处置、时间统计和路径修复，
解决两处文本冲突及变量定义问题，并对整合后的完整提交重新验收。

## 8. 验证与证据

| 验证 | 结果 |
| --- | --- |
| 主代理完整离线回归 | 968 passed，109 deselected，36 条上游警告 |
| 主代理 Ruff、差异与文档链接检查 | 通过 |
| 独立子代理六个相关测试文件 | 250 passed，1 条依赖弃用警告 |
| 独立合成契约复现 | 确认 F1—F6；既有测试未覆盖上述组合 |
| 工作树状态 | 审查代码提交后及子代理结束时均干净 |
| 审查时的 main 与正式实验 | 当时未合并、未运行实验、未改正式产物；后续合并见最终验收记录 |

独立复现脚本：`/tmp/hai-independent-review.py`；输出：
`/tmp/hai-independent-review-output.jsonl`；定向测试日志：`/tmp/hai-independent-review-pytest.txt`。
临时文件可能被系统清理，本报告已保存触发条件与关键结果。

本次只完成既有修改的提交和审查意见整理，未将新发现直接改写为已修复。
