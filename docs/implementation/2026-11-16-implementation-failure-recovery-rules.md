# 失败分类和恢复控制实施记录

日期：2026-11-16（Asia/Shanghai）
类型：implementation
状态：保留初期独立工作树实施记录；后续修复验收已完成，2026-11-22 经用户授权合入本地 main，未推送远端。

## 基线与现有改动处理

开发基线已同步 main 的 `5dd4701`。主工作区原有未提交内容分开核验并提交：

- `6ffd510`：既有的恢复耗尽 HTTP 429 人工零分及合并投影修复，相关测试 132 项通过。
- `5dd4701`：用户已审核的本次计划与文档索引。

新规则仅在 `codex/failure-classification-recovery-rules` 开发，没有合并到 main。
当时 Hermes × Anthropic repeat3 在原工作区运行；开发没有修改其配置、产物、容器或控制器。
原有 HTTP 429 人工历史裁定保留，新的工程耗尽协议零分保留 engineering 根因。

## 模块与接口

| 范围 | 变化 |
| --- | --- |
| failure_types / classifier / decision | 三值分类，阶段优先，未知/OOM/verifier待审；统一正常超时与预算处置 |
| manifest / review / claims | 新人工审批数组、原生证据与预算绑定；加载和派发前上限固定2 |
| ledger / control_state | 宿主机共享控制状态，事务文件锁和原子写，避免复制目录刷新同一批准或评分预算 |
| resolution / scoring | 协议零分将选定代表和代表Job的有效 reward 固定为0；原生非0 verifier reward仅保存在原始证据；首次评分和两次修复分别记录 |
| audit / native merge / resume / timeout-rerun | 接入同一判定、处置与评分证据；待审项不会自动重评或重跑Agent |
| CLI | 新增 score-repair 和 recovery-migrate；正式实验拒绝自动批准 |
| VgbVerifier | 记录实际评分调用证据，未改变模型/领域评分函数 |

新审批字段和运行命令以 [恢复手册](../RECOVERY-SYSTEM-GUIDE.md) 与
[CLI参考](../CLI-REFERENCE.md) 为准。旧 scoring 读取为 pending_review；历史原件不回写。

## 运行边界

- 正式实验需要逐项人工批准；临时自动批准仅能派发 FakeAgent，无真实provider调用。
- 权威控制目录默认 `~/.local/state/harbor-agent-infra/`，测试通过环境变量隔离。
- 账本锁保护短事务，不检测或锁定底层评分进程的整个生命周期；该门禁不在本次范围。
- 崩溃或中断的预约保留待对账，证据损坏不自动转为零分。
- 加时计划实现哈希现在覆盖 recovery 和 contracts；旧冻结计划继续受显式实现迁移门禁约束。
- 不对历史实验批量应用新规则、不重跑、不重评；score-repair不自动改写已发布汇总。

实施依据：[审核计划](../plan/2026-11-16-plan-failure-classification-recovery-rules.md)。
验证边界：[离线验收](../acceptance/2026-11-16-acceptance-failure-recovery-rules.md)。
