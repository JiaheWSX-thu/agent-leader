# Synthetic 金样：支付回调 PR 代码审核

## 运行时与生命周期门

- 模式：plan-only
- lifecycle_gate：blocked
- agents_started：0
- agents_released：0
- cleanup_failed：0
- 阻断原因：公开样例不具备逐 Agent destroy/context-free/cache-clear/终态查询回执。
- 所有服务、PR、接口、角色和验收均为 Synthetic。

## 拟议 DAG 与 Wave

| Wave | 节点 | 专业角色 | 依赖 | 交付物与验收 | 状态 |
|---|---|---|---|---|---|
| 0 | W0-lifecycle-gate | coordinator | 无 | 验证释放能力 | blocked |
| 1 | W1-code-map | solution-architect | W0 | 回调、订单、前端状态边界图 | planned |
| 2 | W2-correctness-review | code-reviewer | W1 | 幂等、乱序、金额/币种、状态机审查 | planned |
| 2 | W2-security-review | security-reviewer | W1 | 签名、重放、日志脱敏、授权边界 | planned |
| 2 | W2-test-gap | test-automation-engineer | W1 | 重复/乱序/验签失败/刷新测试 | planned |
| 3 | W3-release-risk | release-engineer | W2 全部 | 监控、回滚、告警和 Go/No-Go | planned |

## 覆盖与交接质量

| 下游交付物 | coverage requirement | 状态 | finding_ref / 来源定位 | rationale | 处置 |
|---|---|---|---|---|---|
| 正确性审查 | 回调幂等、乱序、金额币种校验 | unavailable | 无 | 审查节点未实际启动 | lifecycle gate 通过后启动 |
| 安全审查 | 验签、重放保护、日志脱敏 | unavailable | 无 | 审查节点未实际启动 | lifecycle gate 通过后启动 |
| 发布风险 | 告警、回滚、前端状态真相边界 | unavailable | 无 | 发布节点未实际启动 | lifecycle gate 通过后启动 |

## 专业 Prompt 断言

- `code-reviewer` Prompt 必须以“你是一个资深代码审查工程师”开始。
- `security-reviewer` Prompt 必须以“你是一个应用安全审查工程师”开始。
- `test-automation-engineer` Prompt 必须以“你是一个资深测试自动化工程师”开始。

任一角色缺少专业角色开头、最小工具、交接或释放要求，案例判失败。