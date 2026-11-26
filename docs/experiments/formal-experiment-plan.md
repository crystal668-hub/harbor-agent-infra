# 正式实验方案
**制定日期**：2026-10-14
**文档类型**：实验方案与协议（持续维护）
**配置核对日期**：2026-11-12（Asia/Shanghai）
**状态**：性质计算三轮正式2h矩阵及已批准加时视图已验收；开放生成repeat1已验收10组，Claude Code × Qwen旧2h轮已验收、保留19项超时协议零分。Claude Code × Qwen直接12h中断运行已按用户授权删除；Codex × Qwen直接12h已重新启动，Hermes与OpenClaw按序等待；其他状态及成绩见[结果台账](formal-experiment-results.md)（2026-11-26局部核对）。
**初稿 Git 基线**：74e2b2e；后续条件变更在对应章节注明，不将初稿基线视为当前部署。

维护规则：参数变化须在原章节记录日期、旧值/新值、证据及适用范围；历史运行仍使用其冻结条件。
2026-10-31 初次准备检查仅核对配置、包与现有结果，未启动实验；随后按用户授权启动repeat2前两个组合。
四镜像化学验证及迁移汇总重算为
2026-10-30 的验收范围，未重新评分。历史台账已迁至[结果记录](formal-experiment-results.md)，保留原有日期和冻结口径。

---

## 1. 实验目标

在固定环境与执行时限下，系统性测量 4 种 Agent harness 与 4 种模型组合在 VGB 化学任务上的表现，以 VGB 得分为主要评估指标。

### 1.1 测量对象
- **系统能力**: Agent harness、模型及其自身行为的综合表现
- **主指标**: VGB 官方评分（`vgb_score`）
- **次要指标**: 执行覆盖率、任务完成状态、工程可靠性、成本与耗时

### 1.2 实验原则
- 固定环境与执行时限下的系统能力观测；不要求各组合消耗相同的累计 tokens 或费用
- 正常任务失败、超时、低分均为有效观测，保留记录
- 2026-10-31 用户确认：正式轮达到Agent时限的slot正常收尾并计协议0分；
  后续独立超时补跑轮再对超时slot加时重跑，不阻塞正式轮结案。原始超时和评分来源保留，
  不将协议零分标为官方verifier评分；补跑轮的时限及清单单独冻结，不改变正式轮7200秒预算。
- 工程故障单独处理，允许在恢复条件后替代执行
- 每个 slot 至多一条主执行代表，优先原始有效结果

---

## 2. 实验矩阵

### 2.1 完整矩阵 (4×4 = 16 组合)

| Harness | GPT | Claude | Qwen | DeepSeek |
|---------|-----|--------|------|----------|
| OpenClaw 2026.6.34 | ✓ | ✓ | ✓ | ✓ |
| Hermes 0.21.6 | ✓ | ✓ | ✓ | ✓ |
| Codex 0.162.1 | ✓ | ✓ | ✓ | ✓ |
| Claude Code 2.1.296 | ✓ | ✓ | ✓ | ✓ |

**模型**:
- GPT: `gpt-6.1-sol`
- Claude: `claude-opus-5.5`
- Qwen: `qwen3.8-max`
- DeepSeek: `deepseek-v4-pro`

### 2.2 扩展性
实验设计支持后续新增 harness 或模型，保持相同的实验协议和配置参数。

---

## 3. 任务范围

### 3.1 性质计算（当前任务集）

2026-10-30 变更：VGB 0.10.0 → 1.0.0rc1；71 → 70 题（Advanced 20→19，Basic 51 不变）。
依据为锁定 RC wheel、发布 inventory 和完整 ID 迁移映射。旧 repeat1 的执行条件不回写。
旧 Advanced 004 IR-frequency 删除，后续16题按完整 ID 映射；新版004为旧005 crystal_density。

Advanced 当前任务 ID：
```
property_calculation_advanced_001_free_energy
property_calculation_advanced_002_crystal_phase
property_calculation_advanced_003_hbond_count
property_calculation_advanced_004_crystal_density
property_calculation_advanced_005_cocrystal_ratio
property_calculation_advanced_006_polymorph_free_energy_crossover
property_calculation_advanced_007_interaction_binding_energy
property_calculation_advanced_008_homo_lumo_gap
property_calculation_advanced_009_hbond_distances
property_calculation_advanced_010_accessible_pore_volume_ratio
property_calculation_advanced_011_carboxyl_hydrogen_distance
property_calculation_advanced_012_halogen_bond_energy
property_calculation_advanced_013_bay069_pka
property_calculation_advanced_014_formaldehyde_socme
property_calculation_advanced_015_anthracene_isc_rate
property_calculation_advanced_016_biacetyl_phosphorescence_rate
property_calculation_advanced_017_anthracene_ht_contribution
property_calculation_advanced_018_acetophenone_isc_rate
property_calculation_advanced_019_azulene_internal_conversion_rate
```
Basic 51题完整清单由锁定包生成到 `configs/experiments/property-calculation/`，不另维护手写列表。

### 3.2 开放生成（repeat1已验收10组）

2026-10-30 从预留阶段改为正式计划，使用同一 RC 包：
- `open_generation_rdkit`：10题（旧14题删除4题，9个保留ID改名）。
- `open_generation_xtb`：20题，任务ID不变。
- 16个 harness/model 组合、skills_off、3次独立重复；30×16×3 = **1440 slots，48个run**。
- 依次推进repeat1、repeat2、repeat3；每轮先按Claude Code → Codex → Hermes → OpenClaw完成各harness的DeepSeek → GPT → Claude，再执行Qwen。每个Job并发2；非Qwen Agent 7200秒，新Qwen Agent 43200秒；Verifier均180秒。
- 其余模型、high、64000单次响应参数、镜像、资源和重试条件沿用第5节。

配置位于 `configs/experiments/open-generation/`。已完成包接口、配置物化、四镜像化学探测和
xTB/CREST样例评分；CREST样例在原120秒上限下耗时118.478秒。此为单样例通过，不代表全题目或重复
稳定性验收。截至2026-10-30尚未进行provider端到端或正式实验；2026-11-22首组原始运行已验收，结果见[结果台账](formal-experiment-results.md)。

2026-11-01 按用户授权，将开放生成 Verifier 上限从 **120秒提高到180秒**，为上述接近原上限的
CREST评分留出余量；适用于RDKit及xTB两条track、全部16组合及repeat1/2/3。
配置生成逻辑及本机16份配置同步更新；性质计算仍为120秒，历史冻结配置、评分和样例耗时不回写。
本次验收限于配置、任务物化与矩阵dry-run，不包含180秒条件下的真实评分或全任务时限稳定性验证。
验收结果：31项相关测试通过，16份配置物化的480份任务定义均为Verifier 180秒、Agent 7200秒，
矩阵dry-run生成48个独立目标；本机证据位于 `run-artifacts/temporary/open-generation-timeout-20261101/`。
2026-11-13 归档路径整理：证据目录从 `run-artifacts/open-generation-timeout-20261101/` 移入 `temporary/`；目录内容及本节验收范围未改。

#### 2026-11-24下一批准备

旧状态为Claude Code后续队列执行中；现已全部结束，4组共120/120计分，其中Qwen尚待人工验收，不能把“无待恢复项”视作验收批准。依据为[结果台账](formal-experiment-results.md#22-repeat-1)及原始结果，历史冻结条件不变。

按2026-11-24用户修订，旧顺序Codex × DeepSeek → Qwen → GPT → Claude改为优先DeepSeek → GPT → Claude；随后Hermes、OpenClaw各按同一三模型顺序完成repeat1，再进入延期的Qwen组。Claude Code三模型已完成，不重复派发。下一批Codex三组各30题，仅skills_off，共90个slot；组间串行，每Job并发2，Agent 7200秒、Verifier 180秒，4 CPU／6144 MiB、固定镜像、high与64000单次响应上限不变。

矩阵入口新增`--models`、`--harnesses`筛选；开放生成默认先派发所有harness的三模型，再派发Qwen，筛选不改变优先顺序。性质计算默认顺序不变。下一批预览：

```bash
bash scripts/experiments/run_formal_experiments.sh --subset open-generation \
  --repeats 1 --harnesses codex --models deepseek gpt claude --dry-run
```

直接执行完整矩阵会遇到已存在的Claude Code目录并停止，不会自动跳过或覆盖；后续执行需显式筛选尚未启动的组合。2026-11-25用户修订接续规则：本机授权队列在前组全部预定Trial终态、结果落盘后继续，单个Trial错误、未评分或audit待审不作为中断条件；统一入口仍按原有非零退出规则运行，勿将两者混同。

2026-11-24 11:40（上海）用户指定本批先执行Codex × GPT → Claude，DeepSeek等待后续安排。此为当前批次对上述默认三模型顺序的显式覆盖；串行队列已启动GPT，Claude仅排队，DeepSeek／Qwen不在本批。两组各30题、skills_off、repeat1、Agent 7200秒、Verifier 180秒、并发2。启动化学预检已通过，实际Trial状态见[本机队列](../../run-artifacts/temporary/open-generation-codex-gpt-claude-20261124/status.json)。队列仅在前组正常退出、30个唯一slot均有结果且计分、audit无待处理项后接续；任何异常停止待审。配置哈希与用户授权摘要保存在同目录launch-authorization.json，不自动验收或派发其他组合。

2026-11-24 20:56（上海）用户进一步指定Hermes-Claude → Codex-DeepSeek → Hermes-DeepSeek → Hermes-GPT，此次序覆盖本批默认顺序及此前DeepSeek延期安排。四组串行、各30题、仅skills_off、repeat1，Agent 7200秒、Verifier 180秒、每Job并发2、原固定镜像与模型条件不变。Hermes-Claude已启动两个Trial容器，后三组仅排队；化学预检passed。配置和runtime-lock哈希在接续前重检，前组30个唯一slot计分完整且audit无待处理项后才继续，异常停止待审。授权与实时状态见[本机队列](../../run-artifacts/temporary/open-generation-hermes-codex-four-20261124/status.json)；本次不含Qwen，不自动补跑或验收。

#### 2026-11-25五组接续与Trial错误策略修订

用户明确指定Hermes-DeepSeek → Hermes-GPT → OpenClaw-Claude → OpenClaw-DeepSeek → OpenClaw-GPT；本批接替此前已停止的四组队列，其旧状态及停止证据保留。旧规则要求前组30/30计分、Job成功且audit无待审；新规则只要求30个预定slot均有终态原生Trial且Job结束证据落盘，错误Trial、未评分项、Job因Trial错误而failed／非零退出、audit待审均登记后继续，不自动补跑、改分或验收。审计命令异常也保留日志供复核，不因其建议中断接续。配置／runtime-lock变更、正式目录冲突、启动预检失败或缺少全量终态证据仍停止，避免覆盖或重叠派发。

五组各30题，共150个slot，仅skills_off、repeat1、Agent 7200秒、Verifier 180秒、每Job并发2，组间串行，无Qwen。启动前矩阵配置校验、Hermes／OpenClaw固定镜像及宿主化学预检均passed；无provider调用的模拟中，五组均以exit 1结束、各1项错误、29项计分且audit待审，仍按指定次序全部接续通过。2026-11-25 12:39（上海）Hermes-DeepSeek已创建Job、冻结30个slot并启动两个Trial容器，后四组尚未创建正式目录。

[授权与配置哈希](../../run-artifacts/temporary/open-generation-hermes-openclaw-five-20261125/launch-authorization.json)、[模拟核验](../../run-artifacts/temporary/open-generation-hermes-openclaw-five-20261125/continuation-smoke-check.json)、[实时队列](../../run-artifacts/temporary/open-generation-hermes-openclaw-five-20261125/status.json)。队列状态finished只表示五组均已结束，不表示无错误、已评分完整或已验收；各组review_required及审计清单保留待后续处理。

#### 2026-11-24 Qwen直接12h协议

依据为用户当日调整，适用于开放生成全部harness后续尚未启动的Qwen原始轮：Agent预算由7200改为43200秒，从头单次运行12h，不再先跑2h、再对超时项另开12h补跑。四份被Git忽略的本机`vgb-qwen.config.yaml`已同步修改，Verifier仍180秒，其余冻结条件不变。性质计算及已冻结的运行、恢复／加时清单不受此变更影响。

Claude Code × Qwen repeat1已经在旧7200秒协议下结束，继续作为2h历史观察；2026-11-26已验收；不把它改标为直接12h，也不自动重跑。该harness的新协议从下一次尚未启动的repeat生效；其他三个harness从尚未启动的repeat1生效。统计必须披露预算与协议来源，不把旧2h超时并入“12h未完成”，也不把新12h结果冒充统一2h基线。

新Qwen运行结束后，按原生Trial的`agent_execution.started_at`至`finished_at`的Agent阶段时长分类（不使用含setup／Verifier的Trial生命周期，也不使用token或日志推测）：

| 类别 | 判定 |
| --- | --- |
| 2h以内完成 | 正常完成且Agent时长≤7200秒；恰好2h归此类 |
| 超过2h但不超过12h | 正常完成且7200秒<Agent时长≤43200秒；恰好12h归此类 |
| 超过12h未完成 | 达到43200秒预算仍未完成、原生异常为AgentTimeoutError；计时可能含终止开销，不要求实测严格大于43200秒 |

工程／评分故障、取消、仍运行及缺少有效原生时钟的记录单列待审，不强塞入以上三类。正常完成但得分0仍按时长归完成类；12h预算超时按协议计零并保留原生错误。三类按harness、repeat、RDKit／xTB分别报告数量、分数与token覆盖；2h完成率以全体预定slot为分母，并披露异常与缺失。现有均分／token／Trial生命周期均时口径保留，Agent时长仅用于新增分类。后续统计须实现此分类，当前`hai summary`尚未输出这三个分箱。

修订前的[本机准备产物](../../run-artifacts/temporary/open-generation-next-batch-20261124/)保留为历史预检证据，其四组commands.txt顺序及Qwen 2h物化结果已过时，不可直接用于新批次。修订后四组共120份物化任务已逐一核对Agent 43200秒、Verifier 180秒，全部通过；32份本机配置核对确认仅开放生成四份Qwen预算变动。预览和核验证据见[本次准备产物](../../run-artifacts/temporary/open-generation-direct12h-20261124/)；未启动正式实验或执行新评分。

2026-11-26按用户指示，四组Qwen直接12h原始轮顺序固定为Claude Code → Codex → Hermes → OpenClaw，均为开放生成repeat1、skills_off、Agent 43200秒、Verifier 180秒、并发2。Claude Code × Qwen旧7200秒run保留为历史观察；新轮使用`open-generation-direct12h`独立协议命名空间，不覆盖原run，也不并入2h基线。等当前OpenClaw × DeepSeek获批工程恢复批次结束后才派发；之后组间串行，完整运行记录见本机[授权与队列](../../run-artifacts/temporary/open-generation-qwen-direct12h-repeat1-20261126/status.json)。本队列仅因配置漂移、目录冲突或缺少前组30项终态原生证据停止；Trial错误和非零退出登记后仍继续下一组，不自动恢复、合并或验收。

2026-11-26 15:32（上海）用户调整为仅派发 Codex → Hermes → OpenClaw 三组直接12h轮；旧四组队列退役，Claude Code × Qwen中断运行已按用户授权删除，旧2h结果保留。三组均为repeat1、skills_off、Agent 43200秒、Verifier 180秒、并发2；tmux会话 `hai-qwen-direct12h-20261126` 执行串行队列。Codex预检通过、30个唯一slot已冻结并启动两个Trial；Hermes及OpenClaw尚未派发。每组配置、运行锁和CLI哈希在派发前复核；前组30个原生Trial终态及Job结束证据齐全后接续，Trial错误登记待审，不自动恢复或验收。状态与批准见[本机队列](../../run-artifacts/temporary/open-generation-qwen-three-tmux-20261126/status.json)。此前四组队列描述保留为历史安排。 2026-11-26 15:46（上海）用户要求撤回当前执行：两项Codex Trial因本地协议桥不可达而中断，容器已回收，Job未由Harbor收尾；其他两组未派发。协议桥以独立tmux会话 `hai-native-bridge-20261126` 重启，宿主和锁定Codex镜像内的health均返回ok；health不验证上游模型，未自动恢复实验。 2026-11-26 15:49（上海）按用户授权删除该次失败启动目录及专属日志／中断备份，随后在tmux会话 `hai-qwen-direct12h-20261126` 重新启动相同三组队列。Codex已冻结30项并启动两个Trial，日志出现模型推理及工具调用；Hermes／OpenClaw尚未派发。

---

## 4. 重复次数与样本规模

### 4.1 独立重复
每个 "harness × model × task" 组合独立重复 **3 次**。

### 4.2 性质计算样本规模

2026-10-30 旧71题×16×3=3408 slots 更新为 **70题×16×3=3360 slots**。
repeat1 两套迁移视图各1120条；后续repeat2/3为RC原生运行，共2240 slots、32个run。
迁移视图是旧版执行结果的身份投影，不宣称重新执行了RC实验。
比较统一7200秒条件时用2小时基线；含12小时补跑的合并版作为当前正式展示，单独标注条件。

### 4.3 Slot 身份
每个 slot 由以下要素唯一确定：
- Experiment ID
- Execution condition (harness, model, 推理设置, 镜像, 资源配置等)
- Benchmark版本 + 子集 + Track + Task ID（新协议）；旧冻结身份保持原样
- Group (固定为 `skills_off`)
- Repeat index (0, 1, 2)

---

## 5. 统一配置参数

以下参数继续适用于RC新运行；旧版16组原始运行保持冻结条件。已获批恢复条件和第 14 节的加时 campaign 分别冻结，不回写原始协议。

> 2026-10-31 核对：本机 `configs/experiments/property-calculation/` 的 16 份正式 YAML
> 已由旧 71 题改为 RC 70 题（依据 2026-10-30 升级及锁定包清单）；仍为 skills_off、
> preinstalled、high、64000、4 CPU / 6144 MB、7200/120 秒、并发 2、n_attempts=1、
> max_retries=0，模型组合未改变。旧 repeat1 冻结配置不回写。

### 5.1 推理与输出参数

| 参数 | 值 | 说明 |
|------|-----|------|
| 思考强度 | `high` | OpenClaw: `thinking: high`<br>Hermes: `reasoning: high`<br>Codex/Claude Code: `reasoning_effort: high` |
| 单 turn 最大输出请求参数 | `64000` tokens | `experiment.agent.max_output_tokens: 64000` |

64,000 是 agent 单 turn（单次模型响应）的输出约束，通常不会触及；不是整个任务的累计 token 预算。
比较目标是固定时间下的系统能力，保留当前设置。参数传递与网关实际强制执行能力的区别见
[模型验证记录](model-matrix.md)，不将该参数视为已验证的严格总预算。

### 5.2 资源与超时配置

> 2026-10-27 协议修订：下表 7200 秒仍适用于原始正式运行；仅获批 Repeat1 超时候选获得
> 独立 43200 秒机会，见第 14 节。该历史修订不改变repeat2/3；2026-11-24开放生成新Qwen原始轮的直接12h协议独立见第3.2节。

| 参数 | 值 | 说明 |
|------|-----|------|
| CPU | 4 cores | `resources.profiles.*.cpus: 4` |
| 内存 | 6144 MB | `resources.profiles.*.memory_mb: 6144` |
| Agent 超时 | 默认7200秒；2026-11-24起开放生成新Qwen原始轮43200秒 | `task.agent_timeout_sec`；直接12h及统计边界见第3.2节 |
| Verifier 超时 | 性质计算120秒；开放生成180秒 | `task.verifier_timeout_sec`；2026-11-01开放生成修订见第3.2节 |
| 并发 Trials | 2 | `resources.capacity.max_concurrent_trials: 2` |

### 5.3 重试与恢复配置

| 参数 | 值 | 说明 |
|------|-----|------|
| 初始尝试次数 | 1 | `experiment.retry.n_attempts: 1` |
| Harbor 内部重试 | 0 | `experiment.retry.max_retries: 0` |
| 主执行替代上限 | 2 | 工程无效时，人工审查后最多替代 2 次 |
| 评分替代上限 | 2 | 评分工程故障时，最多重评 2 次 |

### 5.4 环境与镜像

| 组件 | 版本/配置 | 说明 |
|------|----------|------|
| 正式运行锁 | `runtime-lock.json` | 主工作区根目录；正式配置使用绝对路径 |
| 安装模式 | `preinstalled` | 缺失或错版直接失败，不回退安装 |
| 执行镜像平台 | `linux/arm64` | 四个 harness 各使用独立派生镜像 |
| 共同基础镜像 | `hai-base-env` | 仅为父镜像，不作为正式 Trial 的执行镜像 |
| Python (Agent) | 3.11 | 预装在镜像中 |
| Python (VGB) | 3.12 | 宿主隔离 runtime |
| RDKit | 2026.03.2 | Agent 与 Verifier 共享锁 |
| xTB | 6.7.1 | Agent 与 Verifier 共享锁 |
| CREST | 2.12 | Agent 与 Verifier 共享锁 |
| Harbor | 0.23.0 | Commit: `1e5c5c6db929a10a140d05e606882c671ae20729` |
| VGB | 1.0.0rc1 | 2026-10-30由0.10.0升级；历史repeat1仍为旧版执行 |
| OpenClaw | 2026.6.34 | 锁定 npm 包，包含 adaptive thinking 修复 |
| Hermes | 0.21.6 | Commit: `818c13be1dc4fd28987e1e881a9408224afd4535` |
| Codex | 0.162.1 | 通过本地 protocol bridge 配置输出上限 |
| Claude Code | 2.1.296 | Native CLI |

> 2026-10-29 文档纠正：旧表仍列 OpenClaw 的已退役 083e6590… 镜像；现按 runtime-lock.json
> 和四份 OpenClaw 正式配置改为 d744a347…（完整 digest 见下表）。该镜像对应 2026-10-21
> 两项修复验收，不是本轮新构建。2026-10-26 运行锁统一命名不改变已完成运行的条件；
> 旧恢复批次的镜像变化仍按各自 condition-change 记录解释。退役事实见
> [镜像运维记录](../PREINSTALLED-HARNESS.md#镜像退役与运行锁清理)。

> 2026-11-08 更新：OpenClaw包版本保持`2026.6.34`，将三个官方压缩修复精确回移并完成
> 候选镜像验收后，当前运行锁和`hai-openclaw-latest`切换至`70cdb8c…`。旧`d744a347…`
> 仅保留为历史条件证据，本地镜像已定向删除；本次变化不回写已完成实验的冻结身份。

> 2026-11-08 后续更新：length 压缩后空终答续写修复通过隔离候选验收后，当前运行锁和
> `hai-openclaw-latest` 切换至 `f6b6151…`。包版本、模型、7200秒总时限、64000单响应输出
> 上限、context window 与压缩阈值未变；未启动真实 provider 验证或正式恢复，历史运行身份不回写。

> 2026-11-11 更新：cron续跑与定向唤醒修复通过隔离验收并部署后，当前运行锁和
> `hai-openclaw-latest` 切换至 `sha256:37133f8397480ee5b47c4e9c186a349e0b8ffd670dacd18afc30ca921bfe029e`。
> OpenClaw包版本、模型、Agent预算、输出上限和资源参数不变；本变更适用于后续新运行，
> 不回写repeat1/2的冻结镜像。验收见[cron续跑修复报告](../acceptance/2026-11-11-acceptance-openclaw-cron-continuation.md)。

当前锁配置的正式 Trial 按 harness 选择下列不可变执行镜像；
镜像名中的 `latest` 不参与版本选择，实际身份由 digest 固定，`pull_policy: never`。

| Harness | 执行镜像 | Digest |
| --- | --- | --- |
| OpenClaw | `hai-openclaw-latest` | `sha256:37133f8397480ee5b47c4e9c186a349e0b8ffd670dacd18afc30ca921bfe029e` |
| Hermes | `hai-hermes-latest` | `sha256:6a5985d929602fee0905c2548afab5058192dc812e4538e3b8b57d93042444bb` |
| Codex | `hai-codex-latest` | `sha256:ae908ae8e55477ef999c5c4f1a18fe017146f057ab813c8646a2d606ac8ac41e` |
| Claude Code | `hai-claude-code-latest` | `sha256:07f303f4664efbdac808c03fc97fe18dd5c1cd1d04d73605092e9d07f0f7fe16` |

四个镜像仍以 `hai-base-env@sha256:f40ae2b67be7805ff7e59f47f5f9b20d8a9569c64b93c51930ef03082517f936`
为共同父层。正式配置的 `experiment.benchmark.package_lock` 必须指向主工作区
`runtime-lock.json` 的绝对路径，`experiment.agent.installation_mode` 必须为
`preinstalled`，`experiment.image` 必须与锁定的 harness 执行镜像完全一致。
正式矩阵启动器和带 `--formal-repeat` 的直接运行在派发前校验这些条件；
不符合则拒绝启动，不回退到历史运行时安装条件。本文未重新确认 Registry 发布状态；跨主机运行前需核对镜像可用性与
Registry digest。历史 run 及补跑仍保留其原冻结环境身份，不跨环境自动替代。
验收依据见[预装镜像验收报告](../acceptance/2026-10-16-acceptance-preinstalled-harness.md)。

### 5.4.1 Codex 压缩与路由条件

> 2026-10-22 配置变化（2026-10-29 静态复核）：Codex Qwen/DeepSeek 本地正式模板分别选择
> qwen-responses / deepseek-responses，使用自定义 Responses provider 和文本摘要压缩。
> 两者不启用 compact_prompt，不覆盖上下文窗口或自动压缩阈值；仍使用 high 和 64000 cap bridge。
> 历史 Job 不随 YAML 自动更新；恢复必须声明获批条件变化。接口及证据要求见
> [跨 provider 手册](../CROSS-PROVIDER.md#冻结-job-的恢复条件)。

### 5.5 技能配置
- **Group**: 仅运行 `skills_off`
- **Skills enabled**: `false`
- **Skill allowlist**: `null`
- 本地正式配置的 `experiment.groups` 仅声明 `skills_off`，不保留 `skills_on`；执行入口仍显式选择 `--group skills_off`

不运行配对的 `skills_on` 组，除非后续明确需要比较。

### 5.6 网络配置
- **Agent network mode**: `public`
- **Agent allowed hosts**: `[]` (允许所有)
- **Verifier network mode**: `public`
- **Verifier allowed hosts**: `[]` (允许所有)

---

## 6. 失败处理与恢复策略

### 6.1 失败分类原则

当前操作采用 [恢复手册](../RECOVERY-SYSTEM-GUIDE.md)；[原迁移计划](../plan/2026-10-12-plan-failure-recovery-migration.md) 仅作设计沿革。2026-11-16规则修订在本实现启用后，分类器使用 `engineering`、`capability`、`pending_review` 三值；评分异常不再单独成为 scoring 类。

| 失败类型 | 有效性判定 | 恢复策略 |
|---------|-----------|---------|
| **工程无效** | | |
| 镜像拉取/安装/挂载失败 | 无效 | 修复后补跑对应 slot |
| Provider 鉴权/额度/路由错误 | 无效 | 恢复条件后替代执行 |
| 持续传输故障确实剥夺机会 | 无效 | 有证据后替代执行 |
| **能力观测（保留）** | | |
| 固定预算正常耗尽 | 有效 | 保留，不加时/加资源 |
| 正常拒答、错误计算、错误工具参数 | 有效 | 保留为任务失败 |
| 未完成任务却提前结束 | 有效 | 保留，记录截止时答案 |
| 答案格式错误、缺 FINAL ANSWER 标记 | 结合契约判定 | 通常为有效任务失败 |
| VGB 正常判 0 分或低分 | 有效 | 保留，分数不是恢复条件 |
| **待人工审核** | | |
| VGB runtime/调用工程故障、`VgbVerifierError`、评分超时 | 待审 | 人工确认后仅重评，不重新执行 Agent |
| 领域拒绝（候选答案导致） | 有效任务结果 | 保留 |
| 137/SIGTERM/OOM、未知错误或证据冲突 | 待审 | 区分预算/主机干扰/操作取消 |
| 无结果但可能仍在运行 | 待审/阻塞 | 核对进程，禁止并发替代 |

### 6.2 恢复流程

采用**人工审查后恢复**模式：

1. **执行初始批次**: 关闭 Harbor 内部重试 (`max_retries: 0`)
2. **保全现场**: 执行完成后，在任何删除或恢复前保全证据
3. **自动分类**: 运行 `audit` 命令，生成判定与恢复计划
4. **人工审查**: 检查恢复计划的准确性和合理性
5. **执行恢复**: 运行 `recover` 命令，提交获准的补跑
6. **合并与复审**: 用 `hai merge --dry-run` 审查代表选择，再用 `hai merge` 发布新快照；如有缺口，在派生快照上重新 audit，核对累计预算后再审查下一批
7. **正式统计**: 运行 `hai summary` 汇总选定快照；命令名称与参数统一以[当前 CLI 参考](../CLI-REFERENCE.md)为准

### 6.3 替代预算

| 层次 | 预算 | 说明 |
|------|------|------|
| 请求级 retry | 由 harness/SDK 控制 | 计入 Agent 时限，部分不可观测 |
| 主执行替代 | 原始 + 最多 2 次 | 仅工程无效可替代 |
| 评分替代 | 原始 + 最多 2 次 | 仅评分工程故障可替代 |

替代预算用尽后按统一账本写入 `protocol_zero`，计协议零分并允许 slot 结案；原始异常、
全部尝试和评分来源继续保留，不表述为官方 verifier 成功评分。正常 `AgentTimeoutError`
同样按协议零分结案，不阻塞正式轮验收。

> 2026-11-04 单批例外：Codex × DeepSeek repeat2 的batch2以并发1启动后，
> 上游仍持续HTTP 429；用户明确要求撤回整批失败结果且不增加恢复次数。
> 原始产物保全于[撤回审核](../audit/2026-11-04-audit-codex-deepseek-batch2-withdrawal.md)，
> 本批不进入正式恢复选择，四个候选各维持已用1/2次。此裁定仅适用于本次被撤回的batch2，
> 不改动其他批次实际失败替代计次规则或历史结果。

### 6.4 熔断与暂停规则（人工）

- Provider 系统性鉴权/额度/路由错误 → 暂停该路由新批次
- 同路由连续 3 次同类未恢复传输故障 → 人工排查
- 主机容量不足或确认 OOM → 暂停新批次，保全数据并恢复容量
- 恢复前提: 根因处理、剩余额度、活跃任务核对、条件审查、独立 smoke

---

## 7. 数据产物与目录组织

### 7.1 输出目录结构

> 2026-10-29 实现口径核对：下列原始设计中的 attempts.jsonl、decisions.jsonl、assessments/、
> analysis/ 是实验追溯要求，不能据此宣称 CLI 自动生成这些文件。当前正式审计输入为
> recovery-manifest.json；恢复结果由 recovery-state.json/recovery-result.json 及原生 Trial 保留，
> 合并选择和全部尝试由 merge-metadata.json/evidence/attempts/ 记录。应按实际产物建立追溯关系，
> 不为匹配旧示意目录生成空壳文件。完整实现目录见 [架构手册](../ARCHITECTURE.md#结果与身份)。

**目录命名规则**

1. 正式实验产物放在 `run-artifacts/formal/`，临时测试放在 `run-artifacts/temporary/`。
2. 原始运行目录为 `<harness>-<provider>-repeat<N>`。`harness` 使用 adapter 名；GPT、Claude、DeepSeek、Qwen 的 `provider` 分别写作 `openai`、`anthropic`、`deepseek`、`qwen`。`N` 从 1 起、不补零。
3. 补跑目录为 `<原始运行名>-recovery-batch<M>`，合并快照目录为 `<原始运行名>-merged`。补跑不增加 repeat 序号，合并快照不附加 batch 号。

2026-11-02 本地产物约定：原先分散于顶层 `reports/`、`outputs/` 的离线分析和报告工作包，
统一使用 `run-artifacts/analysis/<topic>-<date>/`；候选构建与工程验证使用 `run-artifacts/temporary/<topic>/`。
依据为已批准的目录合并，适用于新产物及本次迁移的历史专题；正式运行、补跑目录、冻结条件和评分不变。
具体归属与兼容入口见[架构手册](../ARCHITECTURE.md#本地产物目录)。

目录名须事先确定，未经用户明确批准不得更改。经用户事先批准的部分冻结条件变更可沿用原目录名，并留存批准及变更记录。

产物目录结构：

```
run-artifacts/
  formal/
    <harness>-<provider>-repeat<N>/    # 原始执行
      jobs/
        <job-id>/                      # Harbor 原生 Job
          <trial-id>/                  # Harbor 原生 Trial
            result.json
            trajectory/
            logs/
            artifacts/
      protocol.json                    # 冻结协议
      slots.jsonl                      # 预定 slot 矩阵
      attempts.jsonl                   # 执行台账
      decisions.jsonl                  # 判定记录
      evidence/<attempt_id>/           # 证据归档（按需）
      assessments/<assessment_id>/     # 评分记录
      analysis/<snapshot_id>/          # 分析快照
      chemistry-preflight.json         # 化学环境预检
      runtime-manifest.json            # 运行清单
      results.json                     # 兼容聚合结果
      per-record/                      # 按组/任务/repeat 的结果
    
    <harness>-<provider>-repeat<N>-recovery-batch<M>/ # 补跑执行
      (同上结构，关联原 run)
    <harness>-<provider>-repeat<N>-merged/ # 合并快照
      (同上结构，记录选样来源)
  
  temporary/
    <test-run-id>/                     # smoke、调试、诊断
```

### 7.2 关键产物说明

| 产物 | 内容 | 用途 |
|------|------|------|
| `protocol.json` | 冻结条件、规则与哈希 | 确保补跑使用相同条件 |
| `slots.jsonl` | 完整预定 slot 矩阵 | 每个run派发前冻结；当前性质计算70条、开放生成30条；旧71条保持原样 |
| `attempts.jsonl` | Slot、ordinal、Harbor ID、证据索引 | 追溯每次执行 |
| `decisions.jsonl` | 分层状态、reason、证据、规则版本 | 判定依据与修订历史 |
| `recovery-manifest.json` | 精确 slot/attempt 清单、条件、预算 | 审查后执行补跑 |
| `assessments/` | 评分版本、输入哈希、VGB 结果 | 独立评分历史 |
| `analysis/` | 选样 map、指标、成本、来源 | 可重建的最终报告 |
| Harbor 原生 | Trial result, trajectory, logs | 官方 Viewer 读取 |

---

## 8. 配置模板管理

### 8.1 模板位置

每个 harness 目录下有 4 个模型的模板：
```
configs/experiments/
  property-calculation/<harness>/vgb-<model>.config.yaml
  open-generation/<harness>/vgb-<model>.config.yaml
```

2026-11-12：旧顶层兼容配置已清理；新任务只使用与 benchmark 子集匹配的配置路径。

### 8.2 关键配置字段

关键配置字段（本机配置已物化）：

```yaml
run:
  vgb_python: .vgb-runtime-1.0.0rc1/bin/python

experiment:
  experiment_id: <experiment-id>-<harness>-<model>
  benchmark:
    cases:
    - track: property_calculation_advanced
      task_ids: [由当前包生成的19个任务ID]
    - track: property_calculation_basic
      task_ids: [所有 51 个任务]
  
  retry:
    n_attempts: 1
    max_retries: 0
```

正式运行输出由 CLI 的 `--formal-root run-artifacts/formal` 与规范 run-name 决定，
不使用模板中 `run.output_dir` 的路径。矩阵日志统一位于 `logs/formal-experiments/`。
性质计算 run-name 保持 `<harness>-<provider>-repeat<N>`；开放生成加入
`open-generation` 子集标识，防止与性质计算 repeat1 同名。

### 8.3 环境变量（.env）

```bash
# VGB Runtime
VGB_PYTHON=.vgb-runtime-1.0.0rc1/bin/python
OPENCLAW_SKILLS_ROOT=<skills-root-path>

# Provider Credentials (不写入 YAML)
OPENAI_API_KEY=<key>
OPENAI_BASE_URL=<url>
ANTHROPIC_API_KEY=<key>
ANTHROPIC_BASE_URL=<url>
# Qwen/DeepSeek 同理

# Codex Bridge (仅 Codex harness 需要)
CODEX_GPT_BASE_URL=/openai/v1
CODEX_CLAUDE_BASE_URL=/anthropic/v1
CODEX_QWEN_BASE_URL=/qwen/v1
CODEX_DEEPSEEK_BASE_URL=/deepseek/v1
```

---

## 9. 执行流程

### 9.1 准备阶段

1. **环境准备**:
   ```bash
   # Python 与依赖
   uv python install 3.12.13
   uv venv --python 3.12.13 .venv
   uv sync --frozen --dev
   
   # VGB Runtime
   uv run --locked --python 3.12 python -m scripts.setup.provision_vgb_runtime \
     --lock runtime-lock.json \
     --wheel /path/to/verifier_grounded_benchmark-1.0.0rc1-py3-none-any.whl \
     --runtime-dir .vgb-runtime-1.0.0rc1 \
     --chemistry-prefix /path/to/vgb-crest
   
   # 四个预装执行镜像已构建并验收；正式准备不重建基础镜像
   ```

2. **验证环境**:
   ```bash
   uv run --locked --python 3.12 hai doctor
   uv run --locked --python 3.12 pytest -m 'not integration'
   VGB_PYTHON=.vgb-runtime-1.0.0rc1/bin/python uv run --locked --python 3.12 pytest \
     tests/test_vgb_integration.py \
     tests/test_chemistry_integration.py
   ```

3. **准备配置并验证预装锁**:
   2026-11-22 操作入口更新：旧配置更新脚本已按用户批准退役；按
   [配置接口](../CONFIGURATION.md)直接维护 `configs/experiments/<subset>/<harness>/`
   中的本地配置，显式绑定主工作区预装锁、四个执行镜像及完整任务清单。
   仅更新新运行的准备方式，不改写历史冻结条件或结果。

   ```bash
   bash scripts/experiments/run_formal_experiments.sh --subset open-generation --dry-run
   ```
   矩阵预检必须通过。

### 9.2 执行阶段

按 repeat1 → repeat2 → repeat3 推进；每轮执行全部 16 个 harness × model 组合。
推荐使用统一入口预览或执行：

```bash
bash scripts/experiments/run_formal_experiments.sh --subset open-generation --dry-run
bash scripts/experiments/run_formal_experiments_interactive.sh --subset open-generation
```

单个原始 run 示例（provider 使用 `openai`/`anthropic`/`qwen`/`deepseek`）：

```bash
# 示例: OpenClaw + GPT，开放生成repeat1（执行命令，本轮未运行）
uv run --locked --python 3.12 hai run \
  --config configs/experiments/open-generation/openclaw/vgb-gpt.config.yaml \
  --formal-root run-artifacts/formal \
  --group skills_off --formal-provider openai --formal-repeat 1
```

上述配置必须引用主工作区的预装锁及 OpenClaw 执行镜像。历史旧锁只用于核对历史产物，
不能作为后续正式 run 的启动配置。

统一入口要求显式 --subset；开放生成默认repeat1/2/3，性质计算默认repeat2/3，可用 --repeats显式选择。
2026-10-31 按用户要求，所有正式实验共用 `run-artifacts/formal/<run-name>/` 和
`logs/formal-experiments/<run-name>.log`，不按 VGB 包版本路由。性质计算 repeat2
沿用 repeat1 的名称格式，仅替换 repeat 编号；开放生成名称带子集标识以避免碰撞。
旧值为版本/子集分层目录；历史运行目录和结果不移动。
已有目标直接报错，须检查后显式恢复；不隐式跳过。

### 9.3 监控与验收

1. **实时监控**: 通过 Harbor Viewer 查看执行状态
   ```bash
   uv run --locked hai view
   # 访问 http://127.0.0.1:8080
   ```

2. **中间检查**: 定期检查失败率和资源使用

3. **完成后验收**: 确认所有 Job 结束，无卡住的 Trial

### 9.4 恢复阶段

以下为命令模板，替换引号中的占位值后使用。`audit` 接受 run 名称，
`recover` 接受清单文件位置参数；实际执行必须提供 `--config`。

```bash
# 1. 生成恢复清单；已有批准清单先保全
uv run --locked --python 3.12 hai audit '<run-id>' \
  --artifacts-dir run-artifacts/formal

# 2. 人工审查
# 检查 recovery-manifest.json、原生证据和累计替代预算

# 3. 校验获准补跑；审查通过后移除 --dry-run 执行
uv run --locked --python 3.12 hai recover \
  'run-artifacts/formal/<run-id>/recovery-manifest.json' \
  --config 'configs/experiments/<subset>/<harness>/vgb-<model>.config.yaml' \
  --output-dir 'run-artifacts/formal/<repair-run-id>' --dry-run

# 4. 补跑终态可核对后，进入下面的合并与正式统计
```

### 9.5 合并与正式统计

```bash
# 先预览选择；审查通过后移除 --dry-run，发布新的独立快照
uv run --locked --python 3.12 hai merge \
  'run-artifacts/formal/<run-id>' \
  'run-artifacts/formal/<repair-run-id>' \
  --output-dir 'run-artifacts/formal/<merged-run-id>' --dry-run

# 发布后统计；无需恢复时直接传原始 run
uv run --locked --python 3.12 hai summary \
  'run-artifacts/formal/<merged-run-id>'
```

当前没有 `hai aggregate` 子命令。若仍有恢复缺口，在派生快照上重新 audit，
核对累计预算并重新审查；不自动循环，也不同时统计同一 run 的原始和 merged 视图。

---

## 10. 交付清单

### 10.1 必须交付的产物

> 2026-10-29 口径澄清：以下是实验归档交付要求，不是现行 CLI 自动产物清单。
> 追溯信息可来自第 7.1 节列明的原生产物和审查记录；没有落盘的计划性文件不计作已交付。

1. **实验协议**:
   - `protocol.json` (48 个原始 run，每个一份)
   - 本文档及其冻结版本

2. **执行记录**:
   - `slots.jsonl`（按所选子集冻结：性质计算70条/组，开放生成30条/组）
   - `attempts.jsonl` (所有执行记录，包括原始和替代)
   - Harbor 原生 Trial 产物 (result, trajectory, logs)

3. **判定与恢复**:
   - `decisions.jsonl` (所有判定记录及修订)
   - `recovery-manifest.json` (所有审核后的恢复清单)
   - 审查记录 (人工审查结果)

4. **评分记录**:
   - `assessments/` (所有评分，包括原始和重评)
   - VGB 原始响应 (成功与错误)

5. **最终分析**:
   - `analysis/<snapshot-id>/` (最终聚合报告)
   - 逐 slot 选样表
   - VGB 分数汇总 (按 track, harness, model)
   - 执行覆盖率
   - 工程可靠性统计
   - 成本与耗时汇总

6. **环境身份**:
   - `runtime-manifest.json` (镜像 digest, VGB 版本, 化学锁等)
   - `chemistry-preflight.json` (Agent 与 Verifier 环境)

### 10.2 报告要求

最终分析报告必须包含：

1. **主结果**: 当前RC任务集 basic（51题）与 advanced（19题）必须分别统计和报告，按 harness、model、repeat区分；旧0.10.0历史轮次按原20+51任务集单独标注
   - 两个 track 分别给出样本数、已评分数、缺失原因和 VGB 得分；不以混合均分替代两个 track 的主结果
   - `hai summary` 提供 `track` 和 `run_track` 分项，原有 `summary` 仅为兼容的整体辅助统计
   - 均值、中位数、标准差
   - 分数分布（如适用）
   - 标注覆盖率和缺失原因

2. **覆盖率**:
   - 有效执行覆盖率 = 有有效代表执行的 slots / 全部预定 slots
   - 评分覆盖率 = 已评分 slots / 有有效执行的 slots
   - 按失败原因的分布

3. **工程可靠性**:
   - 工程无效 attempts 数量
   - 受影响 slots 数量
   - 恢复成功率 (替代后获得有效结果 / 原始工程无效)
   - 按路由/主机的故障分布

4. **成本与耗时**:
   - 入选执行的成本
   - 全部尝试的实际总成本（包括失败、替代、重试）
   - Token 使用统计
   - Wall time 分布

5. **审计完整性**:
   - Slot 唯一性检查
   - 证据完整性检查
   - Lineage 完整度
   - 未映射或未启动清单

### 10.3 可重建性

所有主指标必须能够从交付的产物重建，包括：
- 从 `attempts.jsonl` 和 `decisions.jsonl` 重建选样逻辑
- 从 `assessments/` 重建评分历史
- 从 Harbor 原生产物重建 usage 和 timing
- 从 `evidence/` 验证判定依据

---

## 11. 风险与缓解

### 11.1 已知风险

| 风险 | 影响 | 缓解措施 | 状态 |
|------|------|---------|------|
| Provider 配额耗尽 | 阻塞执行 | 预留配额；分批执行；监控使用 | 需评估 |
| 主机资源不足 | OOM, 执行缓慢 | 串行执行；监控资源；预留空间 | 可控 |
| 网络不稳定 | 传输故障增多 | 按恢复计划替代；记录故障模式 | 已规划 |
| 长时间执行任务 | 超时增多 | 7200s 应足够；保留超时结果 | 可接受 |
| VGB 评分故障 | 缺失分数 | 独立重评；保留原答案 | 已规划 |
| 磁盘空间不足 | 无法保存产物 | 预留 500GB+；监控使用 | 需检查 |

### 11.2 应急预案

1. **Provider 故障**: 暂停该路由，等待恢复后补跑
2. **主机故障**: 保全已有数据，恢复环境后继续
3. **配置错误**: 如发现配置偏离，隔离该批次，重新执行
4. **长时间无响应**: 检查进程，必要时取消并补跑

---

## 12. 成功标准

### 12.1 最低标准
- 每个 slot 至少有一条有效执行记录或明确的失败原因
- 有效执行覆盖率 ≥ 90%
- 评分覆盖率（基于有效执行）≥ 95%
- 所有判定有证据支持
- 最终分析可从产物重建

### 12.2 理想标准
- 有效执行覆盖率 ≥ 95%
- 评分覆盖率 ≥ 98%
- 工程无效替代成功率 ≥ 90%
- 无协议偏离的执行
- 完整的成本和 usage 记录

---

## 13. 初始时间线估算（历史计划）

以下为启动前估算；实际各轮进度和用时见[结果台账](formal-experiment-results.md)。

**预估考虑因素**:
- 单个 task 平均执行时间: 当时尚无实测值
- 并发度: 2 trials per job
- 串行/并行策略: 原始 run 按 repeat 轮次串行，每个 Job 内并发 2（2026-10-29 文档同步）
- 恢复轮次: 预计 1-2 轮
- 人工审查时间: 每轮 0.5-1 天

---

> 正式执行进度、分轨得分、token与用时及历史来源统一见[结果台账](formal-experiment-results.md)。

## 14. Repeat1 加时补跑修订（2026-10-27）

用户确认对当前正式代表在 7200 秒 Agent 上限未完成的 slot 从头补跑，单次上限 43200 秒，
使用当前运行锁的不可变预装环境；工程故障经审核额外最多替代两次，评分只在原输出上最多重评两次。
正常完成采用实际 VGB 分数（包括 0），再次超时或预算耗尽仍未完成则计 0，保留具体失败原因。
修订快照单独发布，保留原始和旧 merged；repeat2/3 不变。

2026-10-27 初始冻结快照去重后共 1136 个 slot、44 个候选；下表保留初始范围，不代表后续冻结后的执行范围：

| Harness | GPT | Claude | Qwen | DeepSeek | 合计 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Claude Code | 1 | 1 | 11 | 3 | 16 |
| Hermes | 0 | 1 | 9 | 1 | 11 |
| Codex | 0 | 1 | 7 | 3 | 11 |
| OpenClaw | 0 | 0 | 5 | 1 | 6 |
| 合计 | 1 | 3 | 32 | 8 | 44 |

来源选择为 A、D、E、G、H、I、J、K、L、M、N、O、P、Q、R、S。历史来源表中的 G 曾仅描述
advanced；当前 G 的实际 merged 已包含 71 个代表（9 个 advanced、2 个 basic 超时），因此不再
重复加入来源 C 的 51 个 basic。当前 P 实际为 3 个 Agent 超时，包含 Advanced 004 和 Basic 029/030。
其他历史验收说明保留为当时记录；本次冻结清单以原生结果和当前入选身份为准。

43 个候选有约 7200 秒原生执行计时；Claude Code × Qwen Advanced 020 使用已有孤儿容器证据重建的
超时裁定。未命中的 1092 个 slot 保持原代表和分数。Claude Code × Claude Advanced 014 在[历史结果来源](formal-experiment-results.md#15-结果来源与后续更新)
已批准计拒答零分，但历史投影仍未评分；修订汇总携带该既有裁定，不改动原记录、不将其纳入补跑。

加时结果在验收发布前保留原正式选择；发布时采用独立的 formal-selected-snapshots.json；
必须注明“原 2h 尝试 + 超时 slot 的 12h 重跑”，并披露环境变化、历史尝试与实际新增消耗。
执行入口及审核格式见 [加时补跑指南](../TIMEOUT-RERUN-GUIDE.md)。

### 14.1 2026-10-28 范围修订（2026-10-29 核对）

当前 campaign 保留原 44 候选 manifest，并通过 6 项 scope-amendment 和 2 项 terminal-deferral
冻结全部 8 个 Advanced 004；有效补跑范围为 36 个，正式矩阵仍为 1136 个，1100 个原代表保留。
六项未启动冻结：Claude Code × Qwen、Codex × Claude/DeepSeek/Qwen、Hermes × Claude、OpenClaw × DeepSeek。
两项终态退休：Claude Code × OpenAI 的异常退出尝试，以及 Claude Code × Anthropic 的 12h 超时观察。

证据为 run-artifacts/timeout-rerun/repeat1-12h-20261027 下的 manifest.json、scope-amendment.json、
terminal-deferrals.json；后者逐项绑定授权、Trial 身份与结果哈希。冻结不自动解除，不将冻结尝试
替换为正式代表，其错误、日志和实际消耗仍保留。上述为 2026-10-29 范围记录。

加时执行终态、发布结果与RC迁移入口见[结果台账](formal-experiment-results.md#16-rc任务集迁移与当前正式结果2026-10-30)。

2026-11-08工程能力更新：`timeout-rerun`已由repeat1专属实现抽象为按repeat及预算冻结的通用模块，
支持repeat2／repeat3并保持skills_off、额外工程替代和评分修复各最多两次。此变更不修改以上
repeat1历史冻结条件，不自动批准或启动任何新campaign；repeat2／repeat3加时轮仍按各自
批次另行冻结和派发。接口与验证见[加时手册](../TIMEOUT-RERUN-GUIDE.md)及
[工程验收](../acceptance/2026-11-08-acceptance-generic-timeout-rerun.md)。

---

## 15. 附录

### 15.1 参考文档
- [失败恢复迁移计划](../plan/2026-10-12-plan-failure-recovery-migration.md)
- [模型矩阵](model-matrix.md)
- [配置文档](../CONFIGURATION.md)
- [化学环境](chemistry.md)
- [架构文档](../ARCHITECTURE.md)

### 15.2 变更历史
- 2026-11-22：将原第14节结果台账迁至[正式实验结果](formal-experiment-results.md)，本方案保留Repeat1加时协议修订；开放生成首组验收及分轨指标见[验收记录](../acceptance/2026-11-22-acceptance-open-generation-repeat1-claude-code-deepseek.md)。原始Trial、历史冻结条件与评分证据不改写。
- 2026-10-29：实验文档归入 experiments/；静态核对 16 份正式配置与运行锁，纠正第 5.4 节旧镜像；第 5.4.1 节补齐 Codex provider 条件，第 14.1 节同步 2026-10-28 的 8 项冻结。没有改写运行、配置或得分。
- 2026-10-14: 初始版本，待审核
- 2026-10-15: 用户确认固定时间能力比较、单 turn 64,000 输出约束、分 track 报告、按 repeat 轮次执行、当前补跑后再切换预装镜像；修正为 48 个原始 run / 3,408 slots，并收敛本地单组配置
- 2026-10-16: 新增实验进度与分 track 得分台账，覆盖 48 个子实验，并记录已核对的 Claude Code × DeepSeek repeat1 合并快照结果
- 2026-10-17: 核对 Claude Code repeat1 四个模型组合均已结束；更新 Qwen 分环境结果、GPT 全量网络失败和 Claude 分 track 评分，并标记其余 44 个子实验未启动
- 2026-10-17: 根据用户授权，将 Qwen advanced 的 7 个工程失败转为显式预装新条件恢复；重建旧目录根汇总并将其范围收敛为 advanced 20 题，归档旧 71 题范围和 51 个未执行 basic 任务文件
- 2026-10-18: 按用户决定不再恢复 Claude 的安全拒答与超时；将 Claude Advanced 的安全限制拒答和超时均按可评分 0 纳入最终均分，更新 Qwen/Claude repeat1 两个 track 的最终台账与来源快照
- 2026-10-18: 审核 Claude Code × GPT repeat1；71 个 slots 全部终态，Advanced 超时按 0 纳入，更新 GPT 两个 track 的最终台账
- 2026-10-20: 同步 Hermes × Claude repeat1 最终结果；人工批准为 7 个缺失 slot 补充合成占位锚点并使用真实 recovery 评分，71/71 计分，两个不可重跑终态错误按 0 计入，新增来源 H
- 2026-10-20: 审计 Codex × GPT 与 Hermes × GPT repeat1；两组均 71/71 全部评分、无失败 slot，更新分轨均分并标记已验收
- 2026-10-20: 按人工审核合并 OpenClaw × Claude repeat1 两批恢复，6 项恢复结果入选，保留 Advanced 004、014 零分；合并后 71/71 计分且 audit 无失败 slot，同步分轨均分并标记已验收
- 2026-10-21: 用户验收 Hermes × DeepSeek repeat1；按人工裁定将 Advanced 008、Basic 030 保留为执行错误并计 0，将 Basic 025 计入官方 VGB 得分并从最终错误统计中关闭；更新为 71/71 已评分、2 项保留错误及分轨均分。
- 2026-10-22: 正式合并 OpenClaw × GPT repeat1 的 recovery batch1/2，15 项恢复结果入选；保留 Advanced 004 零分，Advanced 019 提取原文送 verifier 重评为零分并清除误报。合并后 71/71 计分、audit 无失败项，更新分轨均分、来源 M 及总进度 10/48。
- 2026-10-22: 用户人工验收 Hermes × Qwen repeat1 当前 71/71 计分结果；同步 Advanced 均分 0.490075、Basic 均分 0.797267，保留 9 项协议超时零分与全部 13 条执行异常，新增来源 N，总进度更新为 11/48。
- 2026-10-22: 正式合并 Codex × Claude repeat1 recovery batch1，44 项恢复结果入选；Advanced 014 按人工能力失败裁决计零，Advanced 004 保留超时零分及错误。同步 Advanced 0.678834、Basic 0.886834、来源 O 和总进度 12/48。
- 2026-10-23: 正式合并 Codex × DeepSeek repeat1 recovery batch1/2，24 项恢复结果入选；Advanced 020 保留已验证答案与评分，Advanced 002 按恢复预算耗尽裁定计零，Basic 029/030 按协议超时规则计零。71/71 计分，Advanced 0.274817、Basic 0.697675，保留 3 项执行错误；新增来源 P，总进度 13/48。
- 2026-10-23: 正式合并 OpenClaw × DeepSeek repeat1 recovery batch1，5 个 API 429 恢复结果入选；Advanced 004 按协议超时规则计零并保留原始错误。71/71 计分，Advanced 0.347104、Basic 0.611643，保留 1 项执行错误；新增来源 Q，总进度 14/48。
- 2026-10-26: 汇总并同步 Codex × Qwen 与 OpenClaw × Qwen repeat1 merged 快照。两组均 71/71 可评分；Codex Advanced/Basic 均分 0.554299/0.886497，OpenClaw Advanced/Basic 均分 0.380477/0.900612。OpenClaw Advanced 004 在两次补跑额度耗尽后按用户指示计 0；更新新增来源 R、S，最终验收进度 16/48。
- 2026-10-16: 核对并更新正式执行镜像为四个预装镜像，后续正式 run 固定使用主工作区 `runtime-lock.json`

### 15.3 审批

下列未勾选项是原设计时的总体检查表，不撤销后续逐批授权，也不表示未来批次自动获批；
实际派发、恢复和条件变更必须依据对应记录。
- [x] 本轮实验设计调整确认（2026-10-15，见变更历史）
- [ ] 资源与预算审批
- [ ] 风险评估审批
- [ ] 最终执行批准

---

**结束**
