#!/usr/bin/env python3
"""Evaluate a clinical entity extraction pipeline output.

Usage:
    python test.py input.json output.json

Reads the entity JSON and its companion .md file (same directory,
same name with .md extension), runs deterministic evaluation across
7 dimensions (text grounding, entity type, assertion, temporality,
subject, date accuracy, and attribute completeness), and writes a
structured evaluation report.
"""

import json
import sys
from pathlib import Path

from aggregator import aggregate_chart


def load_chart(input_path: Path) -> tuple[list[dict], str]:
    """Load entity JSON and companion markdown."""
    try:
        with input_path.open("r", encoding="utf-8") as f:
            entity_json = json.load(f)
    except json.JSONDecodeError as exc:
        print(f"Error: malformed JSON in {input_path}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    except OSError as exc:
        print(f"Error: could not read {input_path}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc

    entities = entity_json if isinstance(entity_json, list) else []

    markdown_path = input_path.with_suffix(".md")
    markdown_text = ""
    if markdown_path.exists():
        markdown_text = markdown_path.read_text(encoding="utf-8")

    return entities, markdown_text


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("Usage: python test.py input.json output.json", file=sys.stderr)
        return 1

    input_path = Path(argv[1])
    output_path = Path(argv[2])

    if not input_path.exists():
        print(f"Error: input file not found: {input_path}", file=sys.stderr)
        return 1

    entities, markdown_text = load_chart(input_path)
    report = aggregate_chart(entities, markdown_text, input_path.name)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
