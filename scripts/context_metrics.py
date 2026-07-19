#!/usr/bin/env python3
"""Report observable ContextRift context metrics without provider dependencies."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


DEFAULT_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Size:
    characters: int
    bytes: int
    words: int
    estimated_tokens: int


def measure_text(text: str, chars_per_token: float) -> Size:
    if chars_per_token <= 0:
        raise ValueError("chars_per_token must be positive")
    return Size(
        characters=len(text),
        bytes=len(text.encode("utf-8")),
        words=len(text.split()),
        estimated_tokens=math.ceil(len(text) / chars_per_token),
    )


def skill_metadata(skill_md: Path) -> str:
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return ""
    values: list[str] = []
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        if key.strip() in {"name", "description"}:
            values.append(value.strip().strip("\"'"))
    return "\n".join(values)


def combine_text(paths: Iterable[Path]) -> str:
    return "\n".join(path.read_text(encoding="utf-8") for path in paths if path.is_file())


def repository_metrics(root: Path, chars_per_token: float) -> dict[str, object]:
    root = root.resolve()
    skill_files = sorted(path for path in root.rglob("SKILL.md") if ".git" not in path.parts)
    root_agents = root / "AGENTS.md"
    catalog = "\n".join(skill_metadata(path) for path in skill_files)
    startup = combine_text([root_agents]) + ("\n" + catalog if catalog else "")

    categories: dict[str, list[Path]] = {
        "canonical_docs": [root / "RIFT.md", *sorted((root / "docs").glob("*.md"))],
        "templates": sorted(path for path in (root / "templates").rglob("*") if path.is_file()),
        "evals": sorted(path for path in (root / "evals").rglob("*") if path.is_file()),
    }
    result: dict[str, object] = {
        "measurement": {
            "exact": ["characters", "bytes", "words"],
            "estimated": ["tokens"],
            "chars_per_token": chars_per_token,
            "warning": "Use provider telemetry for budget-critical token counts.",
        },
        "startup_context": measure_text(startup, chars_per_token).__dict__,
        "skill_catalog": {
            "count": len(skill_files),
            **measure_text(catalog, chars_per_token).__dict__,
        },
        "skills": {
            path.parent.name: measure_text(path.read_text(encoding="utf-8"), chars_per_token).__dict__
            for path in skill_files
        },
    }
    for name, paths in categories.items():
        result[name] = {
            "file_count": len(paths),
            **measure_text(combine_text(paths), chars_per_token).__dict__,
        }
    return result


def trace_metrics(path: Path) -> dict[str, object]:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not rows:
        raise ValueError("trace file is empty")
    successes = sum(1 for row in rows if row.get("success") is True)
    total_tokens = sum(
        int(row.get(key, 0) or 0)
        for row in rows
        for key in ("input_tokens", "output_tokens", "reasoning_tokens")
    )
    return {
        "runs": len(rows),
        "successful_runs": successes,
        "total_observed_tokens": total_tokens,
        "tokens_per_successful_task": (total_tokens / successes) if successes else None,
        "cache_read_tokens": sum(int(row.get("cache_read_tokens", 0) or 0) for row in rows),
        "retries": sum(int(row.get("retries", 0) or 0) for row in rows),
    }


def render_text(metrics: dict[str, object]) -> str:
    startup = metrics["startup_context"]
    catalog = metrics["skill_catalog"]
    lines = [
        "ContextRift context metrics",
        f"- startup estimate: {startup['estimated_tokens']} tokens ({startup['characters']} chars)",  # type: ignore[index]
        f"- skill catalog: {catalog['count']} skill(s), {catalog['estimated_tokens']} estimated tokens",  # type: ignore[index]
    ]
    for name in ("canonical_docs", "templates", "evals"):
        value = metrics[name]
        lines.append(f"- {name}: {value['file_count']} file(s), {value['estimated_tokens']} estimated tokens")  # type: ignore[index]
    if "trace" in metrics:
        trace = metrics["trace"]
        per_success = trace["tokens_per_successful_task"]  # type: ignore[index]
        rendered = "n/a" if per_success is None else f"{per_success:.1f}"
        lines.append(f"- tokens per successful task: {rendered}")
    lines.append("Token estimates are directional; use provider telemetry for release claims.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--chars-per-token", type=float)
    parser.add_argument("--trace", type=Path, help="optional JSONL run telemetry")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)

    budget_path = args.root / ".context" / "budgets.json"
    budget = json.loads(budget_path.read_text(encoding="utf-8"))
    ratio = args.chars_per_token or float(budget["default_chars_per_token_estimate"])
    metrics = repository_metrics(args.root, ratio)
    if args.trace:
        metrics["trace"] = trace_metrics(args.trace)
    print(json.dumps(metrics, indent=2, sort_keys=True) if args.format == "json" else render_text(metrics))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
