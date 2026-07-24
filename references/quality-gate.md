# agent-leader 质量门

在首次使用、重大修改和打包前，按本清单结合 `awesome-skill-check` 执行全面审核。

## 六要素

| 要素 | 必须证据 |
|---|---|
| 触发名 | `agent-leader` 的 description 与固定触发句式，同时明确适用和不适用范围。 |
| 输入要求 | 必填/可选/形式/授权边界/缺失处理齐全。 |
| 指令本体 | 自动触发、任务复杂度分析、任务 SOP、DAG/Wave、动态专业角色 Prompt、交接、真实释放、预算、coverage requirements 和降级均有可执行步骤。 |
| 输出格式 | 固定章节、DAG 表、生命周期回执、预算、风险、coverage_map 和自检；空项有“无/unavailable”兜底。 |
| 示例 | 至少三个公开 Synthetic 复杂场景，覆盖前后端设计、代码审核、发布/回滚和生命周期失败反例。 |
| 校验规则 | 输出前检查授权、依赖、角色边界、事实来源、状态真实性、能力表述和预算。 |

## 六项质量特性

| 特性 | 通过条件 |
|---|---|
| 专 | 只做受控专项任务编排，不取代领域执行。 |
| 界 | 输入、模式、授权、能力和降级边界明确。 |
| 验 | DAG、交接、状态、预算和 mock 都有字段级验收。 |
| 复 | 文档、汇报、数据分析等办公任务可套用同一协议。 |
| 享 | 角色契约、术语和模板自包含，无作者私有隐含前提。 |
| 迭 | 规则分层于 SKILL.md 与 references，可局部修订与回归。 |

## 关键红线

1. 不把固定案例的 Token 降幅、模型价格或工具性能写成收益承诺。
2. `closed` 绝不等于释放；只有 destroy/context-free/cache-clear 回执、终态查询与脚本验证全部通过才可写 `released`。
3. 未授权不得切换 `coordinate` 或写入共享任务。
4. 生命周期门不通过时，真实 `agents_started` 必须为 0；不得用“后台任务结束”替代 destroy/context-free/cache-clear。
5. 不因成本压缩而删掉关键证据、计算口径、测试/审阅或用户约束。
6. 不把原始大内容反复交接；需要精确事实时以路径和定位回查原文。
7. 不为压缩摘要而丢失下游必须回答的主题；每条 coverage requirement 必须映射为 covered、partial 或 unavailable，后两者必须进入风险、待确认或返工范围。
8. 所有公开样例只能使用 Synthetic 内容；真实文档、代码、数据、项目名、内部地址、Token 和业务结论不得写进 Skill、fixtures 或 README。
9. 每份交接必须包含 work_item_id、agent_id、role、status、objective、input_refs、coverage_map、quality_check、observed_metrics、lifecycle_receipt、next_node_ready 与 next_node_notes；样例缺任一字段视为 P0。

## 审核顺序

1. 静态核对前端元数据、资源存在性、正文引用与六要素。
2. 运行 Case A/B/C 的公开 Synthetic mock，检查专业角色、DAG、覆盖表、生命周期阻断和失败夹具。
3. 运行 `scripts/validate_lifecycle_receipt.py`：完整 Synthetic 回执必须通过；缺 destroy/context-free/cache-clear 任一项的回执必须失败。
4. 检查公开资源中不存在真实文件路径、真实项目/组织/数据、内部地址或 Token。
5. 使用 awesome-skill-check 进行场景 1 全面审核，记录 P0/P1/P2 和可执行修法。
6. 按 P0 → P1 → P2 修订后重跑全部 mock。
7. 复审至结论至少“合格”，再打包。
