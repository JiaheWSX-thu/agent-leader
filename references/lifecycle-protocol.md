# 子 Agent 生命周期与上下文释放协议

## 1. 强制原则

将“完成后不再续用”与“已实际释放”严格分开。

- `closed`：调度层不再向该 Agent 发送任务；**不构成**资源释放证据。
- `destroyed`：运行时返回该 Agent 实例已终止或不存在的可验证结果。
- `context_freed`：运行时返回该 Agent 的会话上下文已清除的可验证结果。
- `cache_cleared`：运行时返回该 Agent 专属缓存或明确 cache key 已清除的可验证结果。

只有同时满足 `destroyed=true`、`context_freed=true`、`cache_cleared=true`，才允许在最终结果中写“子 Agent、上下文与缓存已真正释放”。任一项缺失时，禁止启动实际多 Agent 工作流；输出 `lifecycle_gate: blocked`，仅允许 `plan-only` 设计方案。

## 2. 启动前能力门

在 `coordinate` 模式启动任何实际子 Agent 前，验证运行时能对单个 `agent_id` 执行并返回以下三类操作：

```yaml
required_capabilities:
  - destroy_agent(agent_id) -> {destroyed: true, receipt_id: <id>}
  - free_context(agent_id) -> {context_freed: true, receipt_id: <id>}
  - clear_cache(agent_id | cache_key) -> {cache_cleared: true, receipt_id: <id>}
```

同时要求运行时可在清理后查询到该实例状态为 `destroyed`、`not_found` 或等价终态。

以下情况均视为能力门失败：

1. 仅能停止任务，但不能确认 Agent 实例被销毁；
2. 仅能结束会话，但不能确认上下文已清除；
3. 仅能宣称缓存过期，不能确认特定 Agent/cache key 已清除；
4. API 只提供文档描述，未返回本次调用的 receipt；
5. 任何清理接口缺失、调用失败或返回不完整。

## 3. 实际生命周期顺序

对每一个已启动 Agent 严格执行：

1. 启动 Agent，记录 `agent_id`、角色、输入摘要 hash、创建回执。
2. 收集唯一的结构化交接物；先验证 coverage、验收和敏感信息边界。
3. 将交接物持久化为唯一允许保留的下游输入。
4. 调用 `free_context(agent_id)`，保存 receipt。
5. 调用 `clear_cache(agent_id | cache_key)`，保存 receipt。
6. 调用 `destroy_agent(agent_id)`，保存 receipt。
7. 查询状态，确认终态为 `destroyed` / `not_found`。
8. 使用 `scripts/validate_lifecycle_receipt.py` 校验清理回执；只有通过后才能将节点状态置为 `released`。

任何步骤失败：

- 节点状态置为 `cleanup_failed`，不得写 `released`；
- 停止启动后续 Wave；
- 输出失败的操作、receipt、残留风险和人工处置路径；
- 不得把未清理的 Agent 转交给下一任务复用。

## 4. 回执协议

```yaml
lifecycle_receipt:
  agent_id: agent-123
  role: backend-implementation-engineer
  handoff_ref: handoffs/W2-backend.yaml
  destroy:
    destroyed: true
    receipt_id: destroy-r-001
  context:
    context_freed: true
    receipt_id: context-r-001
  cache:
    cache_cleared: true
    receipt_id: cache-r-001
  post_check:
    state: destroyed
    checked_at: 2026-07-24T00:00:00Z
  validation: passed
```

禁止用“Agent 返回了结果”“后台任务已结束”“调度层不再续用”替代上述回执。

## 5. 当前运行时的保守处理

若当前会话未暴露 destroy/context-free/cache-clear 的逐 Agent 可验证 API，必须输出：

```yaml
lifecycle_gate: blocked
reason: 当前运行时未提供逐 Agent destroy/context-free/cache-clear 的可验证回执
agents_started: 0
```

此时仍可输出完整 DAG、角色系统提示词、Synthetic 示例与预算，但不得启动任何实际子 Agent，不得宣称产生 Token 节省。
