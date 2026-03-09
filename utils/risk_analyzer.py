def analyze_clause_risk(clause: str) -> dict:
    """
    Analyze a single clause and return risk category + risk score.
    """

    clause_lower = clause.lower()

    risk_category = "Neutral"
    risk_score = 1  # Default low risk

    # Termination Risk
    if "terminate" in clause_lower or "termination" in clause_lower:
        risk_category = "Termination"
        risk_score = 3

    # Penalty Risk
    if "penalty" in clause_lower or "fine" in clause_lower:
        risk_category = "Penalty"
        risk_score = 4

    # Liability Risk
    if "liable" in clause_lower or "liability" in clause_lower:
        risk_category = "Liability"
        risk_score = 4

    # Auto-Renewal Risk
    if "automatically renew" in clause_lower or "auto-renew" in clause_lower:
        risk_category = "Auto-Renewal"
        risk_score = 3

    return {
        "category": risk_category,
        "risk_score": risk_score
    }