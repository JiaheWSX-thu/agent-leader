# 任务复杂度判定、流程设计与释放门

## 1. 执行模式

### plan-only（默认）

适用于未授权执行、生命周期能力未验证、或仅需方案设计的任务。

- 输出任务分析、流程、动态角色 SOP、DAG、预算、风险与能力缺口；
- 不启动 Agent、不创建共享任务、不写入用户文件；
- `agents_started: 0`、`agents_released: 0`。

### coordinate（显式授权后）

进入前必须同时满足：

1. 用户明确授权执行；
2. 存在独立专业分支且每个分支有可验证交付物；
3. 已检查当前任务状态，避免与已有工作冲突；
4. destroy/context-free/cache-clear/终态查询可以对逐 Agent 实际调用并返回回执；
5. 每个节点的 role_spec、输入、输出、依赖、验收、预算、handoff 和清理顺序已写入任务流程。

任一条件缺失时：

```yaml
lifecycle_gate: blocked
agents_started: 0
agents_released: 0
reason: <授权、能力、依赖、验收或清理回执缺失>
```

## 2. 任务复杂度判定

不要使用标签化等级名。按以下四个问题分析任务：

| 判断维度 | 单路径任务 | 需要编排的复杂任务 |
|---|---|---|
| 专业能力 | 一种能力可完成 | 至少两种不同专业能力不可互相替代 |
| 产物结构 | 一个直接交付物 | 多个独立产物需要最终汇总 |
| 依赖与风险 | 无显著依赖或风险 | 存在跨服务、迁移、安全、测试、发布、数据或并发依赖 |
| 上下文 | 输入短且无需复用 | 原始材料需由上游提炼后供多个下游复用 |

仅当复杂任务同时具备独立分支、下游消费者和生命周期释放能力时，才启动真实多 Agent。否则输出单路径方案或 `plan-only` 编排。

## 3. Leader 的任务流程设计

在创建 Agent 前，leader 必须按顺序形成：

1. **任务地图**：目标、范围、约束、风险、成功定义；
2. **交付物地图**：最终产物拆为可独立验收的中间产物；
3. **依赖地图**：中间产物之间的数据依赖、并行条件和阻断条件；
4. **角色地图**：为每个中间产物生成 role_spec 和系统提示词；
5. **生命周期地图**：创建、handoff、释放、终态查询和失败处理；
6. **质量地图**：coverage requirements、测试/审查门和最终验收。

## 4. 节点结构

```yaml
node_id: W2-consistency-design
role_spec:
  title: 一致性工程师
  mission: 设计幂等、补偿与原子状态变更
input_refs:
  - handoffs/W1-domain-model.yaml
output: handoffs/W2-consistency-design.yaml
depends_on: [W1-domain-model]
parallelizable: true
acceptance:
  - 重复、乱序和失败重试有明确路径
  - 下游测试可基于交接复现关键场景
coverage_requirements:
  - 状态不变量完整
  - 幂等和补偿路径完整
budget:
  max_turns: <number or unavailable>
  max_tool_calls: <number or unavailable>
lifecycle:
  required: [free_context, clear_cache, destroy_agent, post_check]
status: planned
```

## 5. Wave 执行规则

1. leader 只对没有数据依赖的节点创建同一 Wave；
2. 节点完成后先验证 handoff、coverage 和验收；
3. 再执行 `free_context → clear_cache → destroy_agent → post_check → validator`；
4. 验证成功后节点状态为 `released`；
5. 下游只能消费 `released` 上游 handoff；
6. 任一节点 `cleanup_failed`，停止后续 Wave，保留失败证据和人工处置路径。

## 6. 生命周期状态机

| 状态 | 必要证据 | 允许动作 |
|---|---|---|
| planned | 节点流程与 role_spec | 等待分配 |
| started | 创建回执 + agent_id | 执行节点 |
| completed | handoff 已通过节点验收 | 发起清理 |
| cleanup_failed | 任一清理调用失败或回执缺失 | 阻断后续 Wave |
| released | context/cache/destroy 回执、终态查询、脚本验证 | 下游消费 handoff |
| blocked | 生命周期门不通过 | 只输出 plan-only |

`closed` 不是释放成功状态。