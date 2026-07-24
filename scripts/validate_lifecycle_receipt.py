#!/usr/bin/env python3
"""Validate one lifecycle receipt or a synthetic simulation report offline."""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from pathlib import Path


ISO_TIMESTAMP = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$"


def fail(message: str) -> None:
    raise ValueError(message)


def require_mapping(value: object, name: str) -> dict:
    if not isinstance(value, dict):
        fail(f"{name} must be an object")
    return value


def require_true_receipt(value: object, flag: str) -> None:
    data = require_mapping(value, flag)
    if data.get(flag) is not True:
        fail(f"{flag} must be true")
    if not isinstance(data.get("receipt_id"), str) or not data["receipt_id"].strip():
        fail(f"{flag}.receipt_id is required")


def validate_receipt(receipt: object) -> str:
    data = require_mapping(receipt, "receipt")
    for key in ("agent_id", "role", "handoff_ref"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            fail(f"{key} is required")

    require_true_receipt(data.get("destroy"), "destroyed")
    require_true_receipt(data.get("context"), "context_freed")
    require_true_receipt(data.get("cache"), "cache_cleared")

    post_check = require_mapping(data.get("post_check"), "post_check")
    if post_check.get("state") not in {"destroyed", "not_found"}:
        fail("post_check.state must be destroyed or not_found")
    checked_at = post_check.get("checked_at")
    if not isinstance(checked_at, str) or not checked_at.strip():
        fail("post_check.checked_at is required")
    if not re.fullmatch(ISO_TIMESTAMP, checked_at):
        fail("post_check.checked_at must be a timezone-aware ISO 8601 timestamp")
    try:
        parsed = datetime.fromisoformat(checked_at.replace("Z", "+00:00"))
    except ValueError:
        fail("post_check.checked_at must be ISO 8601")
    if parsed.tzinfo is None:
        fail("post_check.checked_at must include a timezone")
    if data.get("validation") != "passed":
        fail("validation must be passed")
    return str(data["agent_id"])


def load_json(path: str) -> object:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"file not found: {path}")
    except json.JSONDecodeError as exc:
        fail(f"invalid JSON: {exc.msg}")


def main() -> None:
    if len(sys.argv) == 2:
        try:
            agent_id = validate_receipt(load_json(sys.argv[1]))
        except ValueError as exc:
            print(f"INVALID: {exc}")
            raise SystemExit(1)
        print(f"VALID: lifecycle receipt for {agent_id}")
        return

    if len(sys.argv) == 3 and sys.argv[1] == "--batch":
        try:
            report = require_mapping(load_json(sys.argv[2]), "report")
            tasks = report.get("tasks")
            if isinstance(tasks, list) and tasks:
                # Multi-task report: collect receipts across all tasks
                all_receipts = []
                for task in tasks:
                    task_data = require_mapping(task, "task")
                    task_handoffs = require_mapping(task_data.get("handoffs"), "handoffs")
                    for item in task_handoffs.values():
                        if isinstance(item, dict):
                            all_receipts.append(item.get("receipt"))
                if not all_receipts:
                    fail("report contains no lifecycle receipts")
                agent_ids = [validate_receipt(r) for r in all_receipts]
                expected_total = report.get("total_agents_released")
                if expected_total is not None and expected_total != len(agent_ids):
                    fail("total_agents_released does not match validated receipt count")
                if report.get("remaining_runtime_agents") != 0:
                    fail("remaining_runtime_agents must be 0")
                print(f"VALID: {len(agent_ids)} lifecycle receipts across "
                      f"{len(tasks)} synthetic tasks")
            else:
                # Legacy single-task report
                handoffs = require_mapping(report.get("handoffs"), "handoffs")
                receipts = [item.get("receipt") for item in handoffs.values()
                            if isinstance(item, dict)]
                if not receipts:
                    fail("report contains no lifecycle receipts")
                agent_ids = [validate_receipt(r) for r in receipts]
                expected = report.get("agents_released")
                if expected != len(agent_ids):
                    fail("agents_released does not match validated receipt count")
                if report.get("remaining_runtime_agents") != 0:
                    fail("remaining_runtime_agents must be 0")
                print(f"VALID: {len(agent_ids)} lifecycle receipts in synthetic report")
        except ValueError as exc:
            print(f"INVALID: {exc}")
            raise SystemExit(1)
        return

    print("INVALID: usage: validate_lifecycle_receipt.py <receipt.json> | --batch <report.json>")
    raise SystemExit(1)


if __name__ == "__main__":
    main()
