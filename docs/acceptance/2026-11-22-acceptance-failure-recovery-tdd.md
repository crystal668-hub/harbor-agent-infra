# 失败恢复流程 TDD 修复与整合验收

日期：2026-11-22（Asia/Shanghai）

类型：acceptance

状态：TDD 修复与验收通过；2026-11-22 经用户授权完成最终审核并合入本地 main，未推送远端。

## 1. 范围与提交

依据[独立复审报告](../audit/2026-11-22-audit-failure-recovery-independent-review.md)，完成 F1—F6、
逐次评分审批口径，以及最终复核追加的两条正常结案边界。用户授权必要的字段重构，继续排除
旧评分记录迁移与底层评分进程存活/生命周期互斥门禁。

| 提交 | 内容 |
| --- | --- |
| `f3a0aa0` | 统一账本状态、有效分数投影、候选裁定和协议结案；新增 TDD 回归 |
| `9046b67` | 将 main `4c7b98f` 整合到开发分支，处理文本冲突及人工处置校验的语义冲突 |
| `26dfc67c70a91c4b90b8340eee7d13fc9ee3c148` | 固定最终验收代码：再次合并沿用当前代表，工程耗尽零分保持结案 |

开发分支为 `codex/failure-classification-recovery-rules`，已先整合 main 基线
`4c7b98f1ffb200cbd73e9f47d6e270cc63419504`。2026-11-22 用户授权最终审核通过后执行合并，
本地 main 已 fast-forward 到已审查候选 `b2eea23555eddc477f54517fd3b0f41a03a6523a`；
随后只更新合并记录与索引。代码仍与验收提交 `26dfc67` 一致。

## 2. TDD 过程

先增加行为断言、观察失败，再修改实现；新增用例位于
[test_recovery_review_regressions.py](../../tests/test_recovery_review_regressions.py)。

| 阶段 | 实现修改前的实测失败 | 修复后的结果 |
| --- | --- | --- |
| 原 F1—F6 与逐次审批 | 20 个用例中 17 failed、3 passed | 20 passed |
| timeout 发布、原子预算校验和重复评分合并 | 扩展后 3 failed、22 passed | 25 passed |
| 移除 slot 级覆盖裁定，采用 merge-plan v2 | 两个正反顺序用例均失败于旧 schema | 新 schema 与按 Trial 裁定均通过 |
| 与 main 的 operator outcome 整合 | 扩展到终态/非终态后 5 failed、11 passed | 16 passed |
| 最终独立复核追加的两条结案边界 | 2 failed、25 deselected | 回归文件最终 27 passed |

失败日志保存在本机 `/tmp/failure-recovery-tdd-red.txt`、
`/tmp/failure-recovery-tdd-extension-red.txt`、`/tmp/failure-recovery-schema-red.txt`、
`/tmp/failure-recovery-merge-red.txt`、`/tmp/failure-recovery-final-boundaries-red.txt`。
临时文件可能被系统清理，本记录保存实测结果与对应测试入口。

## 3. 已验证行为

| 审查项 | 最终行为与验证 |
| --- | --- |
| F1：成功修复评分投影 | 0 和 0.75 修复结果进入 merge/resume/timeout 的有效代表；代表 Trial reward、Job metrics、reward_stats 和 domain 分数一致，原生结果字节保留 |
| F2：连续人工工程裁定 | 每条批准按 Trial ID/result SHA 绑定对应原始尝试或候选；正反输入顺序均能选择第二次有效结果，陈旧证据拒绝 |
| F3：正常超时结案 | formal、native merge、resume 依据协议 disposition 结案，原生 failed 和错误计数独立保留 |
| F4：失败账本与零分文件之间的中断 | 两次合法 failed 已落账即可由只读判定推导统一零分；不依赖 sidecar 是否已写出，也不在扫描中写文件 |
| F5：账本身份和 schema | task checksum、Trial ID、答案/条件哈希、domain task/track、ordinal 和 reservation 身份校验失败即阻断，不自动生成零分 |
| F6：成功结果优先 | 有效 initial completed 或 repair completed 优先于预算耗尽，后续 failed 不覆盖成功分数 |
| 逐次审批 | 一个批准 ID 只授权一次追加评分；首次修复失败待新批准；第二次要求当前 budget_used=1，事务预约再次核对预算 |
| 成功工程恢复再次合并 | 核验当前 final_attempt 的代表 Trial，避免以已退休的原始失败覆盖有效状态；代表身份、分数和结案保持一致 |
| 工程替代耗尽 | 两次工程失败后的有效 reward=0；保留 engineering 类别、异常及计数，首次与再次合并均可 completed |

## 4. 字段与接口收敛

- `ScoringState` 统一保存已核验的 identity、initial_scoring、repair attempts、有效 domain 和
  ledger SHA；各入口共用成功优先、待对账、耗尽判断。Verifier 条件按 Harbor 配置模型补全默认值
  后计算语义摘要，避免合法快照序列化改变字段表示而使绑定失效。
- `attempt-ledger.v1` 仍是新机制的持久记录格式；本次没有建立旧历史次数猜测或迁移分支。
- `effective-reward-disposition.v2` 同时支持成功修复评分和协议零分。记录有效分数、来源、原生
  verifier result、源证据摘要与账本证据；再次审计投影时核验并恢复原始证据视图，而非覆盖原件。
- `native-merge-plan.v2` 使用 `attempt_adjudications[trial_id]`，删除 slot 级的单个原始/裁定分类
  覆盖字段；每条裁定内保留原自动分类和有效人工分类。历史原有裁定入口保留，新审批无需重复填写它。
- `record_is_closed()` 统一协议完成判断。`run_lifecycle_status` 与 errors 继续描述实际执行，
  `protocol_completion_status` 和 group/run 状态描述实验观测是否已结算。
- 工程耗尽的零分副本绑定 `budget.kind=engineering / used=2 / limit=2`，允许在再次合并时验证
  已关闭处置；未裁定 review 仍阻止选取后续候选。

接口和操作口径同步于[恢复手册](../RECOVERY-SYSTEM-GUIDE.md)、[resume 手册](../RESUME-GUIDE.md)、
[加时手册](../TIMEOUT-RERUN-GUIDE.md)和[CLI 参考](../CLI-REFERENCE.md)。

## 5. 最终验收

以下结果针对代码提交 `26dfc67`。随后只更新验收和索引文档。

| 检查 | 结果 |
| --- | --- |
| `uv run --locked --python 3.12 pytest -q -m 'not integration'` | **1058 passed、109 deselected**，36 条上游 warnings，41.73 秒 |
| `RUN_HAI_RESUME=1 uv run --locked --python 3.12 pytest -q -m integration tests/test_resume_docker_integration.py` | **2 passed**，3 条 Harbor 弃用警告，19.03 秒 |
| `uv run --locked --python 3.12 ruff check src adapters integrations tests scripts` | 通过 |
| diff 格式及本次文档相对链接 | 通过 |
| 最终独立子代理定向复核 | **27 passed**；两条最终结案边界关闭，限定范围内无剩余阻塞 |

Docker 使用已在本地的锁定 OpenClaw 执行镜像（镜像 ID
`sha256:37133f8397480ee5b47c4e9c186a349e0b8ffd670dacd18afc30ca921bfe029e`），执行 FakeAgent 和
合成评分器，覆盖取消后有答案/无答案的 resume。开始前无活动实验容器，结束后无遗留运行容器。
没有调用真实 provider 或 VGB 私有领域评分，没有启动正式实验、改写历史 Trial 或已发布快照。

完整离线数量包含 main 新增测试，不能将相对旧版的全部增量归为本轮新增。109 个 integration
用例在离线命令中被排除；其中只单独执行上述 2 项，其余没有计为通过。

独立复核输出为 `/tmp/hai-final-directed-review-output.jsonl`、
`/tmp/hai-final-directed-pytest.txt`；主代理最终日志为 `/tmp/failure-recovery-final-full.txt`、
`/tmp/failure-recovery-final-docker.txt`。首次独立复核新发现的两个问题已纳入 TDD 修复，不以此前
通过的 1056 项结果替代最终 1058 项验收。

## 6. 保留边界

- 不迁移或重新修复已落盘旧评分记录；用户已确认实验全部使用新版本。
- 不实施底层评分进程存活探测、跨进程生命周期互斥或进程树回收。
- 评分批准现在明确逐次消费；历史“一次批准两次调用”的测试预期已同步修改，不保留隐含兼容行为。
- 已合入本地 main，未 push、未启动新实验；没有重跑、重评或改写历史正式产物。


## 7. 最终合并前审核与合并后验证

2026-11-22 用户明确授权“最终合并前审核，没问题后执行合并”。审核确认：

- main 基线仍为 `4c7b98f`，候选为 `b2eea23`，两个工作树均干净；main 已是候选的祖先。
- 候选的生产代码、测试与依赖相对已验收 `26dfc67` 无差异，关键契约复测 **60 passed**。
- Ruff 与差异格式检查通过；受控文档链接有效，独立工作树之外的 9 个实验证据链接在主仓库
  `run-artifacts` 中核实存在。未检测到活动项目实验执行器或运行中的 Docker 容器。
- 在主工作区执行 `git merge --ff-only`，main 从 `4c7b98f` 前进到 `b2eea23`，树内容与审核候选一致。

主工作区第一次完整回归为 1037 passed、21 failed。失败集中在 Hermes 合成测试夹具：它将包含
空格的外接卷 Python 路径直接写入 shebang，导致假 CLI 无法启动；这些文件在本次功能合并中原本
没有变化。新增含空格解释器路径回归先得到 **1 failed**，随后以正确引用路径的 shell 启动器修复
夹具，相关测试 **37 passed**。修复提交为 `266272d`，只修改测试夹具和回归，生产代码没有改变。

在主工作区重新执行完整离线回归得到 **1059 passed、109 deselected、36 条上游 warnings**
（51.34 秒）。新增数量为上述 1 项路径回归；生产代码仍与 `26dfc67` 一致。Ruff、差异格式、
变更文档链接及 CLI 启动检查均通过，主工作区已提供 `score-repair`、`recovery-migrate` 及三值分类。

合并后日志：`/tmp/failure-recovery-postmerge-full-final.txt`；路径回归 red/green 日志：
`/tmp/failure-recovery-path-fixture-red.txt`、`/tmp/failure-recovery-path-fixture-green.txt`。
原开发分支及工作树保留并同步到最终 main；未推送远端，未启动正式实验，未改写历史产物。
