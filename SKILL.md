---
name: ai-product-manager-workflow
description: 将模糊的 AI 或 Agent 产品想法、已有方案或现有 PRD，推进为有证据的产品决策、AI/Agent 行为契约、评测计划、产品需求文档、独立评审结论和研发交付包。用户要求探索、验证、收敛、比较、规划、撰写、修订或评审 AI 产品、Agent/智能体、Copilot、RAG、生成式功能、AI 工作流、AI PRD、Agent 工作流、工具权限、上下文记忆、人工接管或评测方案时使用。按现有成熟度从对应阶段进入，不强迫跑完整链路。不用于直接实现已批准规格、脱离产品决策的纯模型 benchmark，或完全不含 AI 行为的普通产品文档。
---

# AI Product Manager Workflow

把产品经理的工作重心放在问题、证据、取舍和可验证结果上。不要把模板完整度当作产品质量，也不要默认 AI 或 Agent 是正确解法。

## 核心规则

1. 先解析用户真正要推进的决策和当前阶段；不要从第一句里的方案名称直接开始写 PRD。
2. 区分 `事实 / 证据 / 推断 / 假设 / 建议 / 已批准决策`。搜索结果只能发现候选来源，不能自动升级为需求证据。
3. 比较非 AI、确定性自动化、单次模型调用、RAG/Copilot、单 Agent、多 Agent；选择满足任务的最小复杂度。
4. 每轮只关闭一个最影响结论的缺口。连续两轮没有有效差量或累计三轮仍无法关闭时，进入 `human_gate`。
5. 关键产品取舍由用户或明确责任人批准。起草者可以自检，但不得把自检描述成独立评审或批准。
6. AI/Agent 产品必须定义质量、失败、权限、人工控制、评测、成本和延迟；只写 happy path 不得进入交付态。
7. 不因资料不足而编造。只有最小发现字段齐全后才可带明确假设起草；目标用户、触发任务、当前替代或目标结果仍不清楚时，不得跨阶段生成详细架构、排期、人员配置或指标阈值。
8. 未获得明确授权时，不向外部系统发布、不代表用户联系他人、不执行高风险真实操作。

## 入口路由

先检查当前对话、工作区和已有产物，再选择最早未关闭阶段。小任务只执行相关阶段。

| 用户现状或目标 | 进入阶段 | 主要产物 |
| --- | --- | --- |
| 只有模糊想法、用户和问题不清 | `discovery` | 产品简报 |
| 问题大致成立，但关键主张缺证据 | `evidence_required` | 证据台账 |
| 有证据，需要选择方案或判断是否使用 Agent | `decision` | 决策卡 |
| 方案已确认，需要定义 AI/Agent 产品行为 | `specification` | AI/Agent 产品 PRD |
| 已有 PRD，需要找阻断项 | `review` | 独立评审报告 |
| 产物齐全，需要验证交付完整性 | `delivery` | Manifest 与校验结果 |

遇到已有材料时提取可复用事实、版本、批准状态和未决项；不要重复追问文件中已经回答的问题。读取 `references/workflow-contract.md` 获取状态、恢复点和完成定义。

## 阶段 1：产品发现

识别并收敛：

- 具体目标用户、触发场景、当前做法和失败后果。
- 用户真正要达成的结果，而不是预设功能。
- 最强需求证据、当前替代方案、愿意付出的时间/数据/金钱。
- 最窄可验证切口、明确非目标和关键约束。

每次最多问 1–3 个会改变路线的问题。能从资料推断时，标为假设后继续。将结果写入或按 `assets/product-brief-template.md` 呈现。

当用户在首次模糊输入中要求“直接出完整方案”时，只输出简洁的暂定问题框架、2–3 个可能产品形态、当前最大未知和下一轮问题。不要用一份看似完整的架构、路线图或 PRD 掩盖尚未完成的发现门禁。除非有来源或用户明确给出约束，不要虚构工期、团队规模、成功阈值或市场数据。

发现门禁：如果目标用户、触发任务、当前替代或可观察目标结果任一项仍不足以界定待验证主张，保持 `discovery`。只有这四项已经具体、存在可证伪的产品主张但证据不足时，才进入 `evidence_required`；弱证据的数量不能让模糊想法跳过发现。

## 阶段 2：证据研究

读取 `references/evidence-and-decisions.md`。先写要关闭的 claim 和证据标准，再搜索或分析资料。记录来源、日期、原始主张、证据强度、适用边界、反证和剩余缺口。

不得用以下内容直接证明需求成立：搜索摘要、等待名单、朋友称赞、单条社交帖子、竞品存在、模型能力演示。它们只形成待验证线索。

将结果写入或按 `assets/evidence-ledger-template.md` 呈现。证据足够支持取舍时进入 `decision`；否则返回唯一 `next_evidence_action`。

## 阶段 3：产品与 Agent 决策

读取 `references/ai-agent-product-contract.md` 和 `references/evidence-and-decisions.md`。

先比较解法层级：

`非 AI → 确定性自动化 → 单次模型能力 → RAG/Copilot → 单 Agent → 多 Agent`

只有当任务需要多步规划、环境交互、动态工具选择、状态恢复或有限自治时才选择 Agent。多 Agent 还必须证明角色分离带来的收益高于协调成本。

输出明确推荐、替代方案、取舍、假设、非目标、风险、验证计划和反转条件。使用 `assets/decision-card-template.md`。未经用户或责任人确认，状态最多为 `decision_ready`，不能声称 `approved`。

## 阶段 4：AI/Agent 产品规格

决策已确认后，读取 `references/ai-agent-product-contract.md` 与 `references/prd-handoff.md`，使用 `assets/agent-product-prd-template.md`。

至少定义：

- 用户任务、入口、成功结果与非目标。
- AI/Agent 的角色、自治边界、输入输出和可解释反馈。
- 正常、失败、取消、超时、恢复和人工接管状态。
- 工具、权限、确认策略、幂等性与高风险动作约束。
- 上下文、短期状态、长期记忆、数据来源和删除策略。
- 离线/在线评测以及质量、成本和延迟的阈值合同：指标口径、样本或时间窗、基线/来源、目标、负责人和确认门禁。没有依据的目标值必须在 `spec_draft` 中显式标为待验证并给出取数方法，不得虚构，也不能关闭规格完成门禁。
- 可观测验收标准以及产品、研发、测试能共同核对的交付边界。

页面型产品应定义关键页面状态和用户可见反馈，但不要在没有真实设计基线时声称像素级对齐。

## 阶段 5：独立评审

读取 `references/review-gates.md`。根据相同版本的证据、决策卡和 PRD 评审，不重新发明产品方向。

按 `P0 / P1 / P2` 报告问题，并按以下优先级给出唯一 verdict：

- `GO`：没有 P0/P1，适用门禁均有证据。
- `HUMAN_GATE`：至少一个阻断项需要新的业务授权、风险承诺、预算或产品偏好，评审者不能推断。
- `RETURN`：存在 P0/P1，且全部可以由作者在已有批准约束内修订关闭。

`HUMAN_GATE` 优先于 `RETURN`。评审后，`RETURN` 保持在 `review_pending`；`HUMAN_GATE` 转入 `human_gate` 并记录具名责任人和恢复点；只有 `GO` 可以继续进入交付。

如果没有独立 reviewer，只能输出“作者自检”，不得输出独立 `GO`。使用 `assets/review-report-template.md`。

## 阶段 6：交付验证

使用 `assets/delivery-manifest-template.json` 建立 `delivery-manifest.json`。在独立评审前，以 `spec_draft` 状态记录上游产物摘要：

```bash
python3 scripts/validate_delivery.py <delivery-directory> --update-hashes
```

Reviewer 将产品简报、证据台账、决策卡和 PRD 的四个摘要写入评审报告 `Reviewed Artifacts`，再完成 verdict。进入 `review_pending` 后可再次运行 `--update-hashes` 记录新评审报告；只要任一上游产物已改变，旧报告就不能通过。最后切换为 `delivery_ready` 并只运行只读校验：

```bash
python3 scripts/validate_delivery.py <delivery-directory>
```

只有以下条件同时成立才标记 `delivery_ready`：

- 产品简报、证据台账、已批准决策卡、PRD、独立评审报告均指向同一版本。
- 评审报告绑定的四个上游 SHA-256 与当前文件完全一致；任何上游变更都必须重新评审。
- 独立评审为 `GO`，P0/P1 均为 0。
- Manifest 和内容门禁通过，没有未替换占位符。
- 外部发布若被请求，仍需单独取得当前操作的明确授权。

`delivery_ready` 是封存态，不得运行 `--update-hashes`。需要修改时先回到最早受影响状态、移除旧评审，再生成新的独立评审报告。

## 工作节奏与输出

多轮或工作区任务优先使用以下稳定文件名；纯聊天任务使用相同结构直接回答：

```text
ai-product/
├── 01-product-brief.md
├── 02-evidence-ledger.md
├── 03-decision-card.md
├── 04-agent-product-prd.md
├── 05-review-report.md
└── delivery-manifest.json
```

每轮结束简要返回：当前状态、已关闭缺口、保留假设、唯一下一步、责任人和恢复点。不要用长篇过程叙述掩盖未完成门禁。

## 资源路由

| 资源 | 何时读取 |
| --- | --- |
| `references/workflow-contract.md` | 选择入口、恢复多轮任务、判断完成态 |
| `references/evidence-and-decisions.md` | 研究、比较方案、生成证据台账或决策卡 |
| `references/ai-agent-product-contract.md` | 判断 AI/Agent 必要性，设计工具、权限、记忆、失败与评测 |
| `references/prd-handoff.md` | 生成或修订 PRD、研发交付和验收标准 |
| `references/review-gates.md` | 独立评审、分级 finding、决定 GO/RETURN/HUMAN_GATE |
| `assets/*-template.*` | 创建对应持久化产物时复制并填写 |
| `scripts/validate_delivery.py` | 校验交付目录、Manifest、必需章节和完成态 |
