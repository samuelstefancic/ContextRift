from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("context_metrics", ROOT / "scripts" / "context_metrics.py")
assert SPEC and SPEC.loader
METRICS = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = METRICS
SPEC.loader.exec_module(METRICS)


class SizeTests(unittest.TestCase):
    def test_estimate_rounds_up(self) -> None:
        size = METRICS.measure_text("abcde", 4.0)
        self.assertEqual(size.characters, 5)
        self.assertEqual(size.estimated_tokens, 2)

    def test_invalid_ratio_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            METRICS.measure_text("text", 0)


class TraceTests(unittest.TestCase):
    def test_tokens_per_successful_task_counts_failed_run_cost(self) -> None:
        rows = [
            {"success": True, "input_tokens": 100, "output_tokens": 20, "reasoning_tokens": 10},
            {"success": False, "input_tokens": 50, "output_tokens": 10, "reasoning_tokens": 5, "retries": 1},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")
            result = METRICS.trace_metrics(path)
        self.assertEqual(result["successful_runs"], 1)
        self.assertEqual(result["tokens_per_successful_task"], 195)
        self.assertEqual(result["retries"], 1)

    def test_empty_trace_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trace.jsonl"
            path.write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                METRICS.trace_metrics(path)


if __name__ == "__main__":
    unittest.main()
