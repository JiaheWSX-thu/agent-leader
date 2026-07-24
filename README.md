# agent-leader

`agent-leader` automatically orchestrates complex tasks and full-stack tasks through task-defined specialist agents, dependency-aware Waves, structured handoffs, and verified lifecycle release gates.

## Automatic activation

Use this skill automatically when a request:

- spans two or more independent professional workstreams, such as frontend, backend, data, security, testing, review, migration, or release;
- is a full-stack feature, cross-service change, high-risk pull request, migration, or release-sensitive task;
- requires independent specialist outputs that must be merged into one final delivery.

Do not use it for a small single-file change, a simple question, or work with no independent downstream deliverable.

An explicit invocation is also supported:

```text
Use agent-leader: <goal and known constraints>
```

## Required input

| Input group | Required details |
|---|---|
| Goal | Business objective, success definition, and final deliverables. |
| Scope | Approved repositories, modules, interfaces, documents, or prior handoffs. |
| Constraints | Technology, compatibility, security, performance, compliance, no-change areas, and deadlines. |
| Acceptance | Functional, test, review, and release conditions. |
| Risks | Known failure modes, concurrency, data, authorization, dependency, or external-system risks. |
| Authorization | Whether the orchestrator may create tasks, write files, call external systems, or start real agents. |
| Lifecycle capability | Whether per-agent destruction, context cleanup, cache cleanup, and post-check APIs are available. |

Missing information is reported as `Pending confirmation`; it is never invented.

## Operating procedure

### 1. Analyze the task

Extract the goal, scope, deliverables, constraints, risks, and success definition. Identify whether separate professional workstreams have independent inputs, verifiable outputs, and downstream consumers. If not, keep a single execution path.

### 2. Build the task procedure

Before creating an agent, the leader produces:

1. a task map;
2. a deliverable map;
3. a dependency and parallelism map;
4. a role map;
5. a lifecycle map;
6. a quality and coverage map.

Each node has an input, output, dependency list, acceptance criteria, budget, coverage requirements, and failure rule.

### 3. Generate task-defined specialist roles

Roles are not limited to a catalog. The leader derives a `role_spec` from the node's deliverable, expertise, risk type, allowed tools, and acceptance criteria.

```yaml
role_spec:
  title: Reservation consistency engineer
  mission: Design idempotent state transitions and compensation paths
  expertise: [transactions, retries, observability]
  allowed_tools: [approved backend paths, tests, released handoffs]
  forbidden_actions: [do not change unapproved client behavior]
  required_outputs: [invariants, risk paths, coverage map]
  acceptance: [duplicate and out-of-order events are handled]
```

Every specialist prompt begins with:

```text
You are a <specialist role>.
```

It also includes mission, standards, forbidden actions, minimal tool boundary, handoff requirements, lifecycle requirements, dynamic node, dynamic deliverables, and dynamic acceptance criteria.

### 4. Verify the lifecycle gate

Real agents may start only if the runtime can provide a per-agent receipt for all of the following:

```text
free_context → context_freed: true
clear_cache → cache_cleared: true
destroy_agent → destroyed: true
post-check → destroyed or not_found
receipt validation → passed
```

Otherwise the only valid result is:

```yaml
lifecycle_gate: blocked
agents_started: 0
execution: plan-only
```

A completed task, a closed chat, or a finished background job is not proof that an agent, context, or cache was released.

### 5. Assign, execute, hand off, release, and continue

For every Wave:

1. Start only nodes without data dependencies in parallel.
2. Give each specialist only its minimal approved input.
3. Validate the structured handoff and coverage map.
4. Persist the handoff.
5. Run `free_context → clear_cache → destroy_agent → post-check → receipt validation`.
6. Mark the node `released` only after all receipts pass.
7. Allow downstream nodes to consume released handoffs only.

A cleanup failure sets `cleanup_failed`, stops later Waves, and prevents any release or cost-saving claim.

### 6. Assemble the final delivery

The leader composes the final architecture, implementation plan, tests, reviews, rollout, rollback, risks, and next actions from released handoffs only.

## Output contract

Every orchestration result contains:

```markdown
# agent-leader execution result

## 1. Task analysis
## 2. Task procedure and DAG
## 3. Dynamic role specifications and prompt summaries
## 4. Handoff and coverage quality
## 5. Lifecycle release receipts
## 6. Final delivery
## 7. Cost, quality, risks, blockers, and next steps
```

Every empty field is written as `N/A` or `unavailable`; no section is silently omitted.

## Positive example 1 — Full-stack invitation capability

### Input

```text
Add a team invitation capability.
Deliverables: API contract, database migration, frontend invitation flow,
backend implementation plan, test matrix, security review, and rollout/rollback runbook.
Constraints: one-time token, 24-hour expiration, admin-only issuing,
and no email enumeration.
Execution: coordinate only when per-agent lifecycle receipts are available.
```

### Correct procedure

```text
Phase 1  Invitation domain architect
         Output: state machine, API contract, migration and rollback plan.

Phase 2  Invitation consistency engineer      ┐
Phase 2  Invitation interaction engineer      ├─ run in parallel after Phase 1 is released
Phase 2  Invitation threat-model engineer     ┘

Phase 3  Invitation test engineer
         Input: three released Phase 2 handoffs.

Phase 4  High-risk change reviewer            ┐
Phase 4  Progressive delivery engineer        ├─ run in parallel after Phase 3 is released
                                               ┘
```

### Expected effect

- Frontend, backend, and security share an approved contract but do not inherit each other's reasoning history.
- The test node receives only three released handoffs, not repeated raw requirements or previous chats.
- Every node must produce context, cache, destroy, and post-check receipts before its output becomes reusable.
- The final delivery includes API and migration guidance, interaction behavior, tests, security findings, review findings, and rollout/rollback steps.

### Negative example

```text
Create frontend, backend, test, security, and release agents at once. Give every
agent the entire requirement, repository, and chat history. Merge their answers at the end.
```

Why it fails: there is no dependency gate, context is duplicated, role acceptance is unclear, and there is no verified lifecycle release evidence.

## Positive example 2 — Payment webhook review

### Input

```text
Review a payment webhook change.
Deliverables: correctness review, security review, test-gap report, release risk,
and a minimal remediation list.
Constraints: signature verification, idempotency, replay resistance, amount and
currency validation, and the frontend cannot treat the callback as the only source of truth.
Execution: coordinate only when per-agent lifecycle receipts are available.
```

### Correct procedure

```text
Phase 1  Payment-flow mapping engineer
         Output: callback, order-state, and frontend-state boundary map.

Phase 2  Payment correctness reviewer         ┐
Phase 2  Payment security reviewer            ├─ run in parallel after Phase 1 is released
Phase 2  Payment test-gap reviewer            ┘

Phase 3  Release-risk engineer
         Input: three released Phase 2 handoffs.
         Output: monitoring, rollback, alert, and go/no-go checklist.
```

### Expected effect

- Correctness, security, and testing use different evidence standards.
- Release risk is evaluated only after all three review handoffs are released.
- Duplicate callbacks, out-of-order callbacks, signature validation, replay resistance, log redaction, and client refresh behavior have explicit ownership.

### Negative example

```text
Ask one general reviewer to inspect the entire change and decide whether it is safe to ship.
```

Why it fails: signature, replay, state-machine, client truth, test gaps, and rollout risk are different risk classes. One generic conclusion cannot prove that each was covered.

## Complex workflow demonstration

The bundled mock runtime runs multiple fictitious tasks of different complexity. The number of specialist roles is **task-derived, never hard-coded**: each task is decomposed independently, producing its own wave count, dependency DAG, and role set. For example, the bundled tasks derive 5, 6, and 7 roles respectively.

```bash
python scripts/run_synthetic_complex_task.py synthetic-complex-task-report.json
python scripts/validate_lifecycle_receipt.py --batch synthetic-complex-task-report.json
```

The demonstration validates mock orchestration control logic only. It does not claim host-platform model-agent destruction, context release, cache clearing, billing, or token savings.

## Installation

| Environment | Install location | Notes |
|---|---|---|
| WorkBuddy / CodeBuddy user scope | `~/.workbuddy/skills/agent-leader/` | Install for the current user. |
| WorkBuddy / CodeBuddy project scope | `.workbuddy/skills/agent-leader/` | Commit when the team should share the workflow. |
| Claude Code | `.claude/skills/agent-leader/` or the user skill directory configured by the installation | Keep the directory intact. |
| Codex | `.codex/skills/agent-leader/` or the user skill directory configured by the installation | Keep the directory intact. |
| Trae | Project skill or rules directory supported by the current Trae version | Copy the complete directory and reference `SKILL.md`. |
| Qoder | Project agent-skill or rules directory supported by the current Qoder version | Copy the complete directory and reference `SKILL.md`. |
| Cursor | `.cursor/skills/agent-leader/` or a project rules directory | Keep references and scripts next to `SKILL.md`. |

If a platform uses a different skill directory, install the complete `agent-leader` directory there without adding an extra nested folder.

## Repository layout

```text
agent-leader/
├── SKILL.md
├── README.md
├── LICENSE
├── .gitignore
├── references/
│   ├── lifecycle-protocol.md
│   ├── role-contracts.md
│   ├── handoff-schema.md
│   ├── workflow-and-modes.md
│   ├── budget-and-observability.md
│   ├── mock-tests.md
│   ├── quality-gate.md
│   └── fixtures/
└── scripts/
    ├── validate_lifecycle_receipt.py
    └── run_synthetic_complex_task.py
```

## License

See [LICENSE](LICENSE).