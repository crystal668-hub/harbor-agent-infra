# 失败分类和恢复规则离线验收

日期：2026-11-16（Asia/Shanghai）
类型：acceptance
状态：保留本阶段独立工作树离线验证记录；后续 TDD 修复已于 2026-11-22 经用户授权合入本地 main，未应用到历史正式实验。

## 范围

依据[已审核计划](../plan/2026-11-16-plan-failure-classification-recovery-rules.md)，
覆盖三值失败分类、阶段判断、人工审核、派发预算、跨目录幂等、评分修复和协议零分。
开发位于 `codex/failure-classification-recovery-rules`，main 仅提交原有修复和审核计划。

## 验证

| 检查 | 结果 |
| --- | --- |
| 完整 provider-free 回归：`uv run --locked --python 3.12 pytest -q -m 'not integration'` | 961 passed，109 deselected；集成项未计入通过 |
| Ruff：`uv run --locked --python 3.12 ruff check src adapters tests` | 通过 |
| `git diff --check`、本次文档相对链接核对 | 通过 |

重点契约测试位于 `tests/test_failure_policy.py`，验证：

- scoring旧值迁移、OOM/未知退出待审、评分错误不自动工程替代。
- 正常AgentTimeoutError与两类耗尽零分、工程类别不被改称能力错误。
- 当前Trial证据变化使旧批准失效；正式身份迁入临时目录仍拒绝自动批准。
- 两个线程从不同目录提交同一原始slot/ordinal，仅一个消费成功。
- 同一Trial在复制目录不能刷新评分预算；首次评分加两次修复正确区分。
- 缺人工评分批准时不追加调用；账本损坏或中断预约不能自动转零分。
- 零分处置将选定代表和代表Job的 effective reward 设为0；原生Trial/artifact/reward原样保存在证据副本；再次调用不重复评分。
- 已有非0 verifier reward 的超时 Trial 在 native merge、timeout amendment 和 resume 投影中均以有效0进入选定 reward；原生结果/Verifier artifact保持原样，并在 disposition 保存原始 reward。
- score-repair dry-run不加载VGB、不写文件；迁移预览不保留执行批准、不改原件。

测试使用独立临时控制目录，未读写正在运行的正式实验控制账本。

## 未覆盖与合并门禁

- 最终验收未执行Docker集成、真实provider、真实VGB领域评分或正式实验重跑。
  开发早期曾执行已有合成Harbor生命周期测试；该结果不替代最终版本的Docker验收。
- 底层评分进程未结束时禁止再次评分的门禁，按用户要求明确不纳入。
- 旧冻结timeout campaign仍需实现哈希迁移，未把只读兼容当作可直接接续的验收。
- 本阶段用户尚未批准合并；后续已完成 TDD 修复与最终审核，于 2026-11-22 经用户授权合入本地 main。
