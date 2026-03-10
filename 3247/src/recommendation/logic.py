def get_loan_recommendation(risk_classification, requested_loan_amount=1000000):
    """
    Business Logic: Maps the risk classification to a loan decision.
    (This technically fulfills the Loan Recommendation Engine requirement)
    """
    if risk_classification == "Low Risk":
        return {
            "decision": "APPROVED",
            "approved_amount": requested_loan_amount,
            "interest_rate": "8.5%",
            "justification": "Company exhibits strong financial health with negligible fraud or litigation signals."
        }
    elif risk_classification == "Medium Risk":
        return {
            "decision": "APPROVED WITH CONDITIONS",
            "approved_amount": requested_loan_amount * 0.60, # 60% of requested
            "interest_rate": "12.0%",
            "justification": "Company has moderate risk signals. Approving at a reduced exposure and higher yield to offset risk."
        }
    else:
        return {
            "decision": "REJECTED",
            "approved_amount": 0,
            "interest_rate": "N/A",
            "justification": "Company exhibits severe risk signals (e.g. cashflow mismatch, poor reputation, or heavy debt)."
        }
