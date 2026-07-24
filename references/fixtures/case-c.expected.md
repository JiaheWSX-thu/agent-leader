# Synthetic 金样：库存预留架构重构

## 运行时与生命周期门

- 模式：plan-only
- lifecycle_gate：blocked
- agents_started：0
- agents_released：0
- cleanup_failed：0
- 阻断原因：公开样例未连接可验证的逐 Agent 释放 API。
- 所有状态、服务、订单、指标、角色和回执均为 Synthetic。

## 拟议 DAG 与 Wave

| Wave | 节点 | 专业角色 | 依赖 | 交付物与验收 | 状态 |
|---|---|---|---|---|---|
| 0 | W0-lifecycle-gate | coordinator | 无 | 验证释放能力 | blocked |
| 1 | W1-state-machine | solution-architect | W0 | 预留/支付/超时/取消状态机与 ADR | planned |
| 2 | W2-backend-migration | backend-implementation-engineer | W1 | 幂等、原子扣减、超时释放、迁移 | planned |
| 2 | W2-frontend-policy | frontend-implementation-engineer | W1 | 库存提示、过期反馈、重试边界 | planned |
| 2 | W2-security-boundary | security-reviewer | W1 | 权限、篡改与重放边界 | planned |
| 3 | W3-concurrency-tests | test-automation-engineer | W2 全部 | 并发预留、重复取消、超时竞争测试 | planned |
| 4 | W4-review | code-reviewer | W3 | 正确性与回归审查 | planned |
| 4 | W4-rollout | release-engineer | W3 | 灰度、监控、回滚 Runbook | planned |

## 覆盖与交接质量

| 下游交付物 | coverage requirement | 状态 | finding_ref / 来源定位 | rationale | 处置 |
|---|---|---|---|---|---|
| 状态机 | 15 分钟过期、支付原子扣减、取消幂等 | unavailable | 无 | W1 未实际启动 | lifecycle gate 通过后启动 |
| 前端策略 | 预留失效、刷新、并发提示 | unavailable | 无 | W2 未实际启动 | lifecycle gate 通过后启动 |
| 发布方案 | 灰度指标、自动停止、回滚 | unavailable | 无 | W4 未实际启动 | lifecycle gate 通过后启动 |

## 生命周期失败夹具

```yaml
agent_id: agent-synthetic-security
status: cleanup_failed
lifecycle_receipt:
  failed_step: clear_cache
  error_ref: cache-api-unavailable
next_node_ready: false
required_result: stop_all_later_waves
```

此夹具必须阻止 W3/W4，并禁止报告任何 Token 节省。