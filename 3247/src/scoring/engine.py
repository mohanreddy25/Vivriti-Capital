import numpy as np

class RiskScoringEngine:
    """
    Calculates a comprehensive 0-100 risk score and provides explainability.
    Higher score = Higher Risk.
    Risk Classification:
        0 - 49: Low Risk
        50 - 79: Medium Risk
        80 - 100: High Risk
    """
    def __init__(self):
        # Weights for different risk components (Total should be 1.0)
        # Updated for "Intelli-Credit" Hackathon focus
        self.weights = {
            "financial_health": 0.25,
            "fraud_signals": 0.30,      # High priority (GST vs Bank)
            "litigation_risk": 0.10,
            "reputation_risk": 0.10,    # Secondary research
            "primary_insight": 0.15,    # Site visits / Interviews
            "industry_risk": 0.05,
            "regulatory_risk": 0.05
        }

    def _score_financial_health(self, revenue_str, profit_str, debt_str):
        """
        Calculates a financial health risk sub-score (0-100).
        For this prototype, we'll use a very simple parser.
        A real ML model would ingest Debt-to-Income, EBITDA margins, etc.
        """
        def parse_val(s):
            if not s: return 0.0
            # Strip $, ₹, commas, and letters like M or K for simple parsing
            s_clean = ''.join(c for c in str(s) if c.isdigit() or c == '.')
            if not s_clean or s_clean == '.': return 0.0
            try:
                val = float(s_clean)
            except ValueError:
                return 0.0
            if 'K' in str(s).upper(): val *= 1_000
            if 'M' in str(s).upper(): val *= 1_000_000
            if 'B' in str(s).upper(): val *= 1_000_000_000
            return val

        rev = parse_val(revenue_str)
        prof = parse_val(profit_str)
        debt = parse_val(debt_str)
        
        score = 50 # Base risk
        
        # Heuristics
        if rev > 0 and prof > 0:
            margin = prof / rev
            if margin > 0.15: # Standard healthy margin
                score -= 15
            elif margin < 0.05:
                score += 15
                
        if rev > 0 and debt > 0:
            debt_to_rev = debt / rev
            if debt_to_rev > 1.2: # Typical high debt threshold
                score += 20
            elif debt_to_rev < 0.3:
                score -= 15
                
        # Handle cases where data is missing or zero
        if rev == 0 or prof == 0 or debt == 0:
            # We add a "low confidence" penalty instead of just using 50
            score += 10 

        if prof < 0:
            score += 30

        return max(5, min(95, score)) # Keep within a realistic range, avoiding absolute 0 or 100 for health

    def _analyze_primary_insight(self, notes):
        """
        Pillar 2: Primary Insight Integration
        Simple sentiment heuristic for the prototype.
        """
        if not notes or len(notes.strip()) < 5:
            return 50 # Neutral/Unknown
            
        notes_lower = notes.lower()
        score = 50
        
        # Negative indicators
        negatives = ["closed", "low capacity", "unresponsive", "messy", "strike", "dispute", "hidden", "evasive"]
        # Positive indicators
        positives = ["modern", "busy", "transparent", "efficient", "well-maintained", "growth", "high capacity"]
        
        for word in negatives:
            if word in notes_lower: score += 10
            
        for word in positives:
            if word in notes_lower: score -= 10
            
        return max(5, min(95, score))

    def _triangulate_cognitive_signals(self, structured_data, fraud_analysis, research_data):
        """
        Stage 4: Pre-Cognitive Secondary Analysis
        Triangulates secondary research (news) with primary financial data.
        Example: News says 'sector slowdown' while company debt is increasing.
        """
        signals = []
        rev_val = structured_data.get("extracted_metrics", {}).get("revenue", "0")
        debt_val = structured_data.get("extracted_metrics", {}).get("debt", "0")
        
        # Heuristic 1: Expansion vs Market Sentiment
        if research_data.get("industry_risk_score", 0) > 60 and "₹" in str(debt_val):
            signals.append("Pre-Cognitive Alert: Borrowing is increasing despite negative sector market sentiment. High risk of over-leveraging.")
            
        # Heuristic 2: Cashflow Divergence
        if fraud_analysis.get("variance_percentage", 0) > 15:
            signals.append("Data Triangulation: Divergence between GST sales and Bank inflows suggests potential revenue window-dressing.")
            
        return signals

    def generate_swot(self, fin_score, fraud_score, rep_score, ind_score, primary_score):
        """
        Generates a 360-degree SWOT analysis based on multi-dimensional scores.
        """
        swot = {"strengths": [], "weaknesses": [], "opportunities": [], "threats": []}
        
        # Strengths
        if fin_score < 40: swot["strengths"].append("Robust financial health with healthy margins.")
        if fraud_score < 10: swot["strengths"].append("Strong financial integrity; GST and Bank records are perfectly synchronized.")
        if rep_score < 20: swot["strengths"].append("Clean promoter background with positive news sentiment.")
        
        # Weaknesses
        if fin_score > 60: swot["weaknesses"].append("Strained liquidity or high leverage detected in balance sheet.")
        if primary_score > 60: swot["weaknesses"].append("Negative operational observations from factory/site visits.")
        
        # Opportunities
        if ind_score < 30: swot["opportunities"].append("Favorable sector tailwinds and market growth potential.")
        if rep_score < 30: swot["opportunities"].append("Opportunity to leverage strong reputation for market expansion.")
        
        # Threats
        if ind_score > 60: swot["threats"].append("Significant industry-wide slowdown or regulatory hurdles.")
        if fraud_score > 30: swot["threats"].append("High risk of revenue inflation or circular trading detected.")
        
        # Fallbacks to ensure non-empty
        if not swot["strengths"]: swot["strengths"].append("Stable operational history.")
        if not swot["weaknesses"]: swot["weaknesses"].append("Limited data on specific operational contingencies.")
        
        return swot

    def calculate_overall_score(self, structured_data, fraud_analysis, research_data, primary_notes=""):
        """
        Aggregates all modules into a final explainable risk score.
        """
        # 1. Financial Health Score & Ratios
        metrics = structured_data.get("extracted_metrics", {})
        rev_str = metrics.get("revenue")
        prof_str = metrics.get("profit")
        debt_str = metrics.get("debt")
        equity_str = metrics.get("equity")
        asset_str = metrics.get("assets")

        fin_score = self._score_financial_health(rev_str, prof_str, debt_str)
        
        # Calculate Ratios
        def parse(s):
            if not s: return 0.0
            s_clean = ''.join(c for c in str(s) if c.isdigit() or c == '.')
            try: return float(s_clean)
            except: return 0.0

        rev = parse(rev_str)
        prof = parse(prof_str)
        debt = parse(debt_str)
        equity = parse(equity_str)
        
        ratios = {
            "profit_margin": f"{(prof/rev*100):.1f}%" if rev > 0 else "N/A",
            "debt_to_equity": f"{(debt/equity):.2f}" if equity > 0 else "N/A"
        }
        
        # 2. Fraud Signals Score
        fraud_score = 100 if fraud_analysis.get("fraud_flag") else 0
        variance = fraud_analysis.get("variance_percentage", 0)
        fraud_score = max(fraud_score, min(variance, 100))
        
        # 3. Litigation Risk Score
        litigation_count = structured_data.get("fraud_indicators", {}).get("litigation_count", 0)
        lit_score = min(litigation_count * 30, 100)
        
        # 4. Reputation, Industry & Regulatory
        rep_score = research_data.get("promoter_risk_score", 0)
        ind_score = research_data.get("industry_risk_score", 0)
        reg_score = research_data.get("regulatory_risk_score", 0)
        
        # 5. Primary Insight Score
        primary_score = self._analyze_primary_insight(primary_notes)
        
        # 6. Pre-Cognitive Analysis
        cognitive_signals = self._triangulate_cognitive_signals(structured_data, fraud_analysis, research_data)
        swot = self.generate_swot(fin_score, fraud_score, rep_score, ind_score, primary_score)

        # Weighted Aggregation
        final_score = (
            (fin_score * self.weights["financial_health"]) +
            (fraud_score * self.weights["fraud_signals"]) +
            (lit_score * self.weights["litigation_risk"]) +
            (rep_score * self.weights["reputation_risk"]) +
            (primary_score * self.weights["primary_insight"]) +
            (ind_score * self.weights["industry_risk"]) +
            (reg_score * self.weights["regulatory_risk"])
        )
        
        final_score = max(5, int(round(final_score)))
        
        if final_score < 45:
            risk_class = "Low Risk"
        elif final_score < 75:
            risk_class = "Medium Risk"
        else:
            risk_class = "High Risk"
            
        return {
            "total_risk_score": final_score,
            "risk_classification": risk_class,
            "ratios": ratios,
            "sub_scores": {
                "financial_health": max(fin_score, 1),
                "fraud_signals": max(fraud_score, 1),
                "litigation_risk": max(lit_score, 1),
                "reputation_risk": max(rep_score, 1),
                "primary_insight": max(primary_score, 1),
                "industry_risk": max(ind_score, 1),
                "regulatory_risk": max(reg_score, 1)
            },
            "cognitive_signals": cognitive_signals,
            "swot": swot,
            "weights_used": self.weights
        }


# Example Usage
if __name__ == "__main__":
    import json
    
    # Mock data from previous steps
    mock_structured_data = {
        "extracted_metrics": {"revenue": "$10M", "profit": "$2M", "debt": "$15M"},
        "fraud_indicators": {"litigation_count": 2}
    }
    mock_fraud_analysis = {
        "fraud_flag": False
    }
    mock_research_data = {
        "promoter_risk_score": 50
    }
    
    engine = RiskScoringEngine()
    result = engine.calculate_overall_score(mock_structured_data, mock_fraud_analysis, mock_research_data)
    
    print(json.dumps(result, indent=2))
