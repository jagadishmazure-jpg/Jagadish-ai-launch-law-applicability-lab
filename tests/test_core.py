
from datetime import date
import pytest
from ai_launch_law_applicability.core import LaunchProfile, evaluate

def prof(**kw):
    base=dict(name="ExampleCo fictional launch", jurisdictions=("IL",),
              use_cases=("hiring",), launch_date=date(2026,6,1),
              uses_personal_data=True)
    base.update(kw); return LaunchProfile(**base)
def ids(r): return {a.law_id for a in r["applicable"]}
def by_id(r,i): return next(a for a in r["applicable"] if a.law_id==i)

def test_illinois_hiring_in_force_after_2026():
    r=evaluate(prof()); assert "il-hb3773" in ids(r)
    assert by_id(r,"il-hb3773").status=="in_force"
def test_illinois_upcoming_before_2026():
    r=evaluate(prof(launch_date=date(2025,6,1)))
    a=by_id(r,"il-hb3773"); assert a.status=="upcoming" and a.days_until_effective>0
def test_title_vii_applies_now_to_hiring():
    assert by_id(evaluate(prof()),"title-vii").status=="in_force"
def test_colorado_admt_upcoming_in_2026():
    r=evaluate(prof(jurisdictions=("CO",),use_cases=("automated_decision",)))
    a=by_id(r,"co-admt"); assert a.effective_date==date(2027,1,1) and a.status=="upcoming"
def test_colorado_admt_in_force_2027():
    r=evaluate(prof(jurisdictions=("CO",),use_cases=("automated_decision",),launch_date=date(2027,1,1)))
    assert by_id(r,"co-admt").status=="in_force"
def test_california_admt_date():
    r=evaluate(prof(jurisdictions=("CA",),use_cases=("automated_decision",)))
    assert by_id(r,"ca-admt").effective_date==date(2027,1,1)
def test_texas_traiga_in_force_2026():
    r=evaluate(prof(jurisdictions=("TX",),use_cases=("general_assistant",)))
    a=by_id(r,"tx-traiga"); assert a.effective_date==date(2026,1,1) and a.status=="in_force"
def test_eu_annex_iii_date_and_upcoming():
    r=evaluate(prof(jurisdictions=("EU",),use_cases=("high_risk_annex_iii",)))
    a=by_id(r,"eu-annex-iii"); assert a.effective_date==date(2027,12,2) and a.status=="upcoming"
def test_gdpr_now_for_eu_personal_data():
    r=evaluate(prof(jurisdictions=("EU",),use_cases=("general_assistant",)))
    assert by_id(r,"gdpr").status=="in_force"
def test_no_gdpr_without_personal_data():
    r=evaluate(prof(jurisdictions=("EU",),use_cases=("general_assistant",),uses_personal_data=False))
    assert "gdpr" not in ids(r)
def test_ecoa_for_credit():
    r=evaluate(prof(jurisdictions=("US",),use_cases=("credit",)))
    assert "ecoa" in ids(r)
def test_fcra_only_with_consumer_reports():
    assert "fcra" not in ids(evaluate(prof()))
    assert "fcra" in ids(evaluate(prof(uses_consumer_reports=True)))
def test_hipaa_for_phi():
    assert "hipaa" in ids(evaluate(prof(uses_phi=True)))
def test_ftc_for_consumer_claims():
    assert "ftc-act" in ids(evaluate(prof(makes_consumer_claims=True)))
def test_no_state_law_outside_jurisdiction():
    r=evaluate(prof(jurisdictions=("TX",),use_cases=("hiring",)))
    assert "il-hb3773" not in ids(r) and "co-admt" not in ids(r)
def test_evidence_checklist_deduplicated_sorted():
    r=evaluate(prof(jurisdictions=("IL","TX"),use_cases=("hiring",)))
    assert r["evidence_checklist"]==sorted(set(r["evidence_checklist"]))
    assert "candidate notice" in r["evidence_checklist"]
def test_next_deadline_is_earliest_upcoming():
    r=evaluate(prof(jurisdictions=("CO","EU"),use_cases=("automated_decision","high_risk_annex_iii")))
    assert r["next_deadline"]=="2027-01-01"
def test_summary_counts():
    r=evaluate(prof()); assert r["summary"].startswith("2 in force")
def test_duties_and_evidence_present():
    for a in evaluate(prof())["applicable"]:
        assert a.duties and a.evidence_needed and a.trigger
def test_unknown_jurisdiction_rejected():
    with pytest.raises(ValueError): prof(jurisdictions=("ZZ",))
def test_unknown_use_case_rejected():
    with pytest.raises(ValueError): prof(use_cases=("teleport",))
def test_empty_name_rejected():
    with pytest.raises(ValueError): prof(name="  ")
