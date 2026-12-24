
"""Effective-date-aware law applicability mapping for a fictional AI launch.

Teaching model only. It maps a supplied fictional launch profile to a small,
checked catalogue of laws and duties. It is not legal advice and does not
decide whether any real law applies to any real product.
"""
from dataclasses import dataclass, field
from datetime import date

KNOWN_JURISDICTIONS = {"CO", "CA", "IL", "TX", "EU", "US"}
KNOWN_USE_CASES = {
    "hiring", "credit", "healthcare", "consumer_marketing",
    "automated_decision", "high_risk_annex_iii", "general_assistant",
}

@dataclass(frozen=True)
class LaunchProfile:
    name: str
    jurisdictions: tuple
    use_cases: tuple
    launch_date: date
    uses_personal_data: bool = False
    uses_phi: bool = False
    uses_consumer_reports: bool = False
    makes_consumer_claims: bool = False

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("name must not be empty")
        unknown_j = set(self.jurisdictions) - KNOWN_JURISDICTIONS
        if unknown_j:
            raise ValueError(f"unknown jurisdictions: {sorted(unknown_j)}")
        unknown_u = set(self.use_cases) - KNOWN_USE_CASES
        if unknown_u:
            raise ValueError(f"unknown use cases: {sorted(unknown_u)}")
        if not self.jurisdictions or not self.use_cases:
            raise ValueError("jurisdictions and use_cases must not be empty")

@dataclass(frozen=True)
class LawRule:
    law_id: str
    name: str
    jurisdiction: str
    effective_date: date  # duties apply from this date in this teaching model
    duties: tuple
    evidence_needed: tuple
    trigger: str

@dataclass(frozen=True)
class ApplicableLaw:
    law_id: str
    name: str
    jurisdiction: str
    effective_date: date
    status: str  # "in_force" or "upcoming" relative to launch_date
    days_until_effective: int  # 0 when already in force at launch
    duties: tuple
    evidence_needed: tuple
    trigger: str

# Checked effective dates supplied for this lab. Existing laws below are
# modelled as already in force (effective_date far in the past sentinel is
# avoided: status logic uses these dates, so a launch today sees in_force).
CATALOGUE = (
    LawRule("co-admt", "Colorado automated decision-making (ADMT) duties", "CO",
            date(2027, 1, 1),
            ("Assess automated decisions for consequential effects",
             "Give consumers notice and a route to question outcomes"),
            ("ADMT inventory", "impact assessment", "consumer notice draft"),
            "Colorado launch with automated decisions"),
    LawRule("ca-admt", "California automated decision-making (ADMT) duties", "CA",
            date(2027, 1, 1),
            ("Assess automated decision-making technology use",
             "Provide access and opt-out information where required"),
            ("ADMT inventory", "risk assessment", "consumer notice draft"),
            "California launch with automated decisions"),
    LawRule("il-hb3773", "Illinois HB 3773 (AI in employment)", "IL",
            date(2026, 1, 1),
            ("Notify applicants/employees when AI is used in employment decisions",
             "Do not use AI in a way that discriminates on protected classes"),
            ("candidate notice", "bias testing summary", "decision log"),
            "Illinois launch touching hiring or employment"),
    LawRule("tx-traiga", "Texas TRAIGA (responsible AI governance)", "TX",
            date(2026, 1, 1),
            ("Govern AI systems against prohibited and high-risk uses",
             "Keep accountability for AI-assisted decisions"),
            ("AI system inventory", "use-case risk register", "owner assignment"),
            "Texas AI launch"),
    LawRule("eu-annex-iii", "EU high-risk AI duties (Annex III)", "EU",
            date(2027, 12, 2),
            ("Risk management and data governance for high-risk systems",
             "Human oversight, logging, and conformity documentation"),
            ("technical documentation", "risk register", "oversight plan", "logs design"),
            "EU launch of a high-risk Annex III system"),
    LawRule("title-vii", "Title VII (employment discrimination)", "US",
            date(1965, 7, 2),
            ("Do not discriminate in hiring or employment decisions",
             "Validate selection tools and monitor adverse impact"),
            ("adverse-impact analysis", "validation study", "decision log"),
            "Employment decisions in the US"),
    LawRule("ecoa", "ECOA (equal credit opportunity)", "US",
            date(1975, 10, 28),
            ("Do not discriminate in credit decisions",
             "Give specific, accurate adverse-action reasons"),
            ("adverse-action reason mapping", "fair-lending testing"),
            "Credit decisions in the US"),
    LawRule("fcra", "FCRA (consumer reports)", "US",
            date(1971, 4, 25),
            ("Use consumer reports only for a permissible purpose",
             "Follow disclosure, authorisation, and adverse-action steps"),
            ("permissible-purpose record", "disclosure form", "adverse-action template"),
            "Use of consumer reports"),
    LawRule("hipaa", "HIPAA (protected health information)", "US",
            date(2003, 4, 14),
            ("Safeguard protected health information",
             "Use the minimum necessary and bind vendors with a BAA"),
            ("BAA", "access-control record", "minimum-necessary review"),
            "Use of protected health information"),
    LawRule("ftc-act", "FTC Act (unfair or deceptive practices)", "US",
            date(1914, 9, 26),
            ("Make only truthful, substantiated product claims",
             "Do not mislead users about what the AI does"),
            ("claim substantiation file", "product copy review"),
            "Consumer-facing claims in the US"),
    LawRule("gdpr", "GDPR (personal data)", "EU",
            date(2018, 5, 25),
            ("Have a lawful basis and honour data-subject rights",
             "Apply purpose limitation, minimisation, and security"),
            ("record of processing", "lawful-basis note", "privacy notice"),
            "EU personal-data processing"),
)

def _matches(rule, p):
    j, u = set(p.jurisdictions), set(p.use_cases)
    return {
        "co-admt": "CO" in j and "automated_decision" in u,
        "ca-admt": "CA" in j and "automated_decision" in u,
        "il-hb3773": "IL" in j and "hiring" in u,
        "tx-traiga": "TX" in j,
        "eu-annex-iii": "EU" in j and "high_risk_annex_iii" in u,
        "title-vii": bool(j & {"US","CO","CA","IL","TX"}) and "hiring" in u,
        "ecoa": bool(j & {"US","CO","CA","IL","TX"}) and "credit" in u,
        "fcra": p.uses_consumer_reports,
        "hipaa": p.uses_phi or "healthcare" in u,
        "ftc-act": bool(j & {"US","CO","CA","IL","TX"}) and (p.makes_consumer_claims or "consumer_marketing" in u),
        "gdpr": "EU" in j and p.uses_personal_data,
    }[rule.law_id]

def evaluate(profile):
    """Return applicable laws split by status at the launch date."""
    applicable = []
    for rule in CATALOGUE:
        if not _matches(rule, profile):
            continue
        delta = (rule.effective_date - profile.launch_date).days
        applicable.append(ApplicableLaw(
            rule.law_id, rule.name, rule.jurisdiction, rule.effective_date,
            "in_force" if delta <= 0 else "upcoming",
            max(delta, 0), rule.duties, rule.evidence_needed, rule.trigger))
    applicable.sort(key=lambda a: (a.effective_date, a.law_id))
    in_force = [a for a in applicable if a.status == "in_force"]
    upcoming = [a for a in applicable if a.status == "upcoming"]
    evidence = sorted({e for a in applicable for e in a.evidence_needed})
    return {
        "profile": profile.name,
        "launch_date": profile.launch_date.isoformat(),
        "applicable": applicable,
        "in_force": in_force,
        "upcoming": upcoming,
        "evidence_checklist": evidence,
        "next_deadline": upcoming[0].effective_date.isoformat() if upcoming else None,
        "summary": f"{len(in_force)} in force, {len(upcoming)} upcoming at launch",
        "disclaimer": "Teaching model only; not legal advice.",
    }
