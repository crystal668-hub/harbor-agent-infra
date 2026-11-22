# 失败恢复闭环缺口修复验收

日期：2026-11-17（Asia/Shanghai）

分支：`codex/failure-classification-recovery-rules`

状态：保留主体补修阶段的历史测试结果。2026-11-22 独立复审缺口随后已完成 TDD 修复，
最终验收及 2026-11-22 本地 main 合并记录见[修复与整合验收](2026-11-22-acceptance-failure-recovery-tdd.md)。

## 修复结果

- 评分账本现在提供状态摘要。timeout-rerun、统一评分修复和 CLI score-repair 将 `reserved` 与
  `interrupted` 视为待对账；只有两次明确 `failed` 才能结算为评分修复协议零分。成功完成的评分仍
  优先作为有效 domain result。
- `pending_review` 的原始自动分类保持不变。与当前 Trial、结果哈希、条件、预算和下一序号绑定的
  人工 `engineering` 裁定产生只读有效分类，供 manifest 派发、executor dry-run/派发及 native merge
  使用；审批与 merge provenance 同时保留自动分类和裁定分类。
- 正常 formal Agent timeout 的记录保留 Harbor `run_lifecycle_status=failed` 和真实错误计数，另存
  `protocol_completion_status=completed`、`score_source=protocol_zero` 和有效 reward 0。只有冻结
  slot 完整覆盖、每项有有效评分或协议零分、所有对应 Job 已终态且无 controller error 时，run 汇总
  才可标记 completed；缺 slot、待审或未返回 Job 仍保持 partial/running。

## 验证

- 扩大恢复、评分、resume、merge、正式 run 定向回归：266 passed，1 条上游 Starlette deprecation
  warning。
- 增加真实证据绑定审批契约后，相关最终定向回归：210 passed，1 条上游 Starlette deprecation
  warning。
- 完整锁定离线测试套件：`968 passed, 109 deselected`；上游 Starlette/Habor/Pydantic 共 36 条
  deprecation/user warnings，无失败。
- 全仓 Ruff 与 `git diff --check` 通过。

## 边界

- 已落盘旧 Trial 不会再进入评分修复，因此未迁移旧 `resume-scoring.json` 中缺失次数的历史记录，
  也未增加人工对账入口；若这类记录被误送入修复流程，现状是 fail-closed 阻断，不会猜测次数或
  自动计零。新 Trial 首次评分建立共享账本，后续修复从该账本续计，不经过旧记录导入分支。
- 未增加底层评分进程存活探测或跨进程生命周期互斥。
- 未启动正式实验、真实 provider、Docker 评分或私有 VGB 重评。
- 本阶段完成时变更保留在独立分支；后续已于 2026-11-22 经用户授权合入本地 main。
