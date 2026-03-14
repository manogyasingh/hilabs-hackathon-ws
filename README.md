# Clinical AI Pipeline Evaluation

Deterministic evaluation framework for the HiLabs hackathon clinical entity extraction dataset.

## Repo Layout

- `test.py`: required entry point for single-chart evaluation
- `aggregator.py`: chart-level metric aggregation
- `evaluators/`: rule-based evaluators for grounding, type, assertion, temporality, subject, dates, and completeness
- `scripts/run_all.py`: regenerates all chart outputs in `output/`
- `report_generator.py`: rebuilds `report.md` from generated outputs and source charts
- `tests/`: regression tests for metric behavior and aggregation logic

## Requirements

- Python 3.11+ recommended
- No third-party runtime dependencies

## Usage

Evaluate one chart:

```bash
python test.py test_data/<chart>/<chart>.json output/<chart>.json
```

Regenerate all outputs:

```bash
python scripts/run_all.py
```

Rebuild the summary report:

```bash
python report_generator.py
```

Run regression tests:

```bash
python -m unittest discover -s tests -p 'test_*.py'
```

## Reproducibility

Recommended verification sequence:

```bash
python -m unittest discover -s tests -p 'test_*.py'
python scripts/run_all.py
python report_generator.py
```

The generated deliverables are:

- `output/*.json`
- `report.md`

## Notes

- `output/` is intentionally checked in because it is part of the hackathon submission.
- Python cache artifacts such as `__pycache__/` and `*.pyc` should remain untracked.
