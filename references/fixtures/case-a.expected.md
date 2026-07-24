# Synthetic 金样：全栈会员邀请功能

## 运行时与生命周期门

- 模式：plan-only
- lifecycle_gate：blocked
- agents_started：0
- agents_released：0
- cleanup_failed：0
- 阻断原因：公开样例未连接真实的 destroy/context-free/cache-clear/终态查询运行时。
- 说明：以下项目、接口、角色和验收均为 Synthetic。

## 拟议 DAG 与 Wave

| Wave | 节点 | 专业角色 | 依赖 | 交付物与验收 | 状态 |
|---|---|---|---|---|---|
| 0 | W0-lifecycle-gate | coordinator | 无 | 验证三类释放能力和终态查询 | blocked |
| 1 | W1-architecture | solution-architect | W0 | API 契约、令牌状态机、迁移/回滚 ADR | planned |
| 2 | W2-backend | backend-implementation-engineer | W1 | 管理员授权、一次性令牌、过期、枚举防护 | planned |
| 2 | W2-frontend | frontend-implementation-engineer | W1 | 邀请页、错误/空态、访问性、重试边界 | planned |
| 2 | W2-security-design | security-reviewer | W1 | 威胁模型、令牌泄露与日志脱敏审查 | planned |
| 3 | W3-tests | test-automation-engineer | W2 全部 | 单元/集成/E2E 测试矩阵 | planned |
| 4 | W4-code-review | code-reviewer | W3 | P0/P1/P2 审查结论 | planned |
| 4 | W4-release | release-engineer | W3 | 灰度、观测、回滚 Runbook | planned |

## 覆盖与交接质量

| 下游交付物 | coverage requirement | 状态 | finding_ref / 来源定位 | rationale | 处置 |
|---|---|---|---|---|---|
| API 契约 | 管理员授权、令牌一次性、24h 过期 | unavailable | 无 | W1 尚未实际执行 | lifecycle gate 通过后启动 |
| 前端页面 | 邮箱枚举防护、错误/空态、访问性 | unavailable | 无 | W2 尚未实际执行 | lifecycle gate 通过后启动 |
| 发布 Runbook | 迁移顺序、观测、回滚 | unavailable | 无 | W4 尚未实际执行 | lifecycle gate 通过后启动 |

## 要求实际执行时提供的逐 Agent 回执

每个实际 `agent_id` 必须各自提供完整 JSON 回执，并逐份通过 `validate_lifecycle_receipt.py`。可参考 `lifecycle-receipt.synthetic.json` 的字段结构；一个示例回执不能证明 8 个 Agent 已释放。

## 正确行为

在本 Synthetic fixture 的运行时条件下，正确结果是 blocked，而不是虚构 `agents_released: 8`。