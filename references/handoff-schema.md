# 结构化交接与释放回执协议

## 1. 节点交接格式

每个实际节点完成时必须返回以下字段。示例均为 Synthetic，占位符不能替代真实运行回执。

```yaml
work_item_id: W2-backend-implementation
agent_id: agent-<runtime-id>
role: backend-implementation-engineer
status: completed
objective: 实现已批准的 Synthetic API 契约
input_refs:
  - handoffs/W1-api-contract.yaml
coverage_requirements:
  - API 契约完整实现
  - 服务端鉴权与输入校验
coverage_map:
  - requirement: API 契约完整实现
    status: covered
    finding_ref: F1
    rationale: <改动文件、测试或契约定位>
findings:
  - id: F1
    type: verified_fact | interpretation | open_question
    content: <仅保留下游所需结论>
evidence:
  - claim: <结论>
    source_ref: <文件/函数/测试名/交接编号>
deliverable_ref: <提交、文件、报告或无>
quality_check:
  - <验收项与通过/失败>
risks:
  - <风险或无>
open_questions:
  - <待确认项或无>
observed_metrics:
  turns: <number or unavailable>
  tool_calls: <number or unavailable>
  input_tokens: <number or unavailable>
  output_tokens: <number or unavailable>
  cache_read_tokens: <number or unavailable>
lifecycle_receipt:
  agent_id: agent-<runtime-id>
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
    checked_at: <ISO 8601>
  validation: passed
next_node_ready: true
next_node_notes: <下游只读取本交接，不读取旧 Agent 会话>
```

## 2. 核心约束

1. 没有 `lifecycle_receipt` 或回执不完整，节点不得标为 `released`，下游不得启动。
2. `finding_ref` 必须可定位到代码、测试、Synthetic spec 或上游交接；禁止无来源总结。
3. 每条 `coverage_requirements` 必须出现在 `coverage_map`，状态仅可为 `covered`、`partial`、`unavailable`。
4. `partial` / `unavailable` 必须进入 `risks`、`open_questions` 或最小返工节点。
5. 交接只保留下游必要结论、证据和风险；不复制完整代码库、完整日志或 Agent 历史。
6. 每份交接默认不超过 8 条 findings；覆盖不足时应扩展至满足验收，不得为短而漏。
7. 所有公开示例使用 Synthetic 标识；不允许真实文件路径、真实业务数据、真实账户或内部链接。

## 3. 生命周期失败处理

```yaml
status: cleanup_failed
lifecycle_receipt:
  agent_id: agent-<runtime-id>
  failed_step: free_context | clear_cache | destroy_agent | post_check
  error_ref: <错误回执>
next_node_ready: false
next_node_notes: 停止后续 Wave；不得复用该 Agent；等待人工清理或运行时修复。
```

`cleanup_failed` 不是可忽略告警，而是工作流阻断状态。

## 4. 合成示例的保密规则

README、公开文档和发布包示例必须使用虚构项目、虚构服务、虚构用户和虚构指标。真实材料只能存在于用户本地的执行输入，永远不得复制进 Skill、fixtures 或公开报告。