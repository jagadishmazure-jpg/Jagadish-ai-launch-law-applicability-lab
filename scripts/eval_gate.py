
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from datetime import date
from ai_launch_law_applicability.core import LaunchProfile, evaluate

checks = []
def check(name, cond): checks.append((name, bool(cond)))

r = evaluate(LaunchProfile("ExampleCo", ("IL","CO","EU"),
    ("hiring","automated_decision","high_risk_annex_iii"), date(2026,6,1),
    uses_personal_data=True))
by = {a.law_id: a for a in r["applicable"]}
check("IL HB3773 in force in mid-2026", by["il-hb3773"].status == "in_force")
check("CO ADMT upcoming until 2027-01-01", by["co-admt"].status == "upcoming" and str(by["co-admt"].effective_date) == "2027-01-01")
check("EU Annex III upcoming until 2027-12-02", str(by["eu-annex-iii"].effective_date) == "2027-12-02")
check("Title VII and GDPR already in force", by["title-vii"].status == by["gdpr"].status == "in_force")
check("next deadline is earliest upcoming", r["next_deadline"] == "2027-01-01")
check("every law carries duties and evidence", all(a.duties and a.evidence_needed for a in r["applicable"]))
for name, ok in checks: print(("PASS" if ok else "FAIL"), name)
print("PASS" if all(ok for _, ok in checks) else "FAIL")
sys.exit(0 if all(ok for _, ok in checks) else 1)
