
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from datetime import date
from ai_launch_law_applicability.core import LaunchProfile, evaluate

profile = LaunchProfile(
    name="ExampleCo fictional hiring assistant",
    jurisdictions=("IL", "CO", "EU"),
    use_cases=("hiring", "automated_decision", "high_risk_annex_iii"),
    launch_date=date(2026, 6, 1), uses_personal_data=True,
    uses_consumer_reports=True, makes_consumer_claims=True)
r = evaluate(profile)
print(r["profile"], "| launch", r["launch_date"], "|", r["summary"])
for a in r["applicable"]:
    print(f"- {a.name} [{a.jurisdiction}] effective {a.effective_date} status={a.status}")
    print("  duties:", "; ".join(a.duties))
    print("  evidence:", ", ".join(a.evidence_needed))
print("Next deadline:", r["next_deadline"])
print("Evidence checklist:", ", ".join(r["evidence_checklist"]))
print(r["disclaimer"])
