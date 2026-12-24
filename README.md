# Jagadish-ai-launch-law-applicability-lab

By Aventure Cloud

## Which laws apply to this AI launch, and from when?

A fictional, offline teaching model: give it a launch profile (jurisdictions,
use cases, launch date, data flags) and it returns the applicable laws from a
small checked catalogue, each with its duties, whether it is **in force** or
**upcoming** at the launch date, and the evidence to prepare.

Checked effective dates used here: Colorado ADMT duties 2027-01-01,
California ADMT 2027-01-01, Illinois HB 3773 2026-01-01, Texas TRAIGA
2026-01-01, EU high-risk Annex III 2027-12-02. Existing laws (Title VII,
ECOA, FCRA, HIPAA, FTC Act, GDPR) are modelled as applying now.

All data is fictional (ExampleCo) and offline. Standard library only; no
keys, no live services.

## Run it

```bash
python3 scripts/demo.py
python3 scripts/eval_gate.py
uv run --with pytest python -m pytest -q
```

## Layout

- `ai_launch_law_applicability/core.py` — catalogue, profile, evaluation
- `tests/test_core.py` — the test suite
- `scripts/demo.py` — runnable demonstration
- `scripts/eval_gate.py` — evaluation gate (prints PASS only if checks hold)

## Honest limits

This is a teaching simulation over a deliberately small catalogue, not a
complete map of AI law and **not legal advice**. Real applicability depends
on facts, thresholds, exemptions, and guidance this model does not capture.
Dates can change; verify against primary sources and qualified counsel
before any real launch decision.
