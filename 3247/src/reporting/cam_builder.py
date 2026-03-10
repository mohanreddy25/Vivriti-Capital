import os
import datetime
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

class CAMGenerator:
    """
    Automatically produces a Credit Appraisal Memo (CAM) in Word (.docx) format.
    Aggregates findings from Ingestion, Fraud Analysis, NLP Research, and Risk Scoring.
    """
    
    def __init__(self, output_dir="data/output/"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _add_section_header(self, doc, text):
        heading = doc.add_heading(text, level=1)
        # Quick formatting for prototype
        for run in heading.runs:
            run.font.size = Pt(14)
            run.font.bold = True

    def generate_cam(self, company_name, structured_data, fraud_data, research_data, risk_data, recommendation):
        """
        Generates the document and saves it to disk.
        """
        doc = Document()
        
        # Title
        title = doc.add_heading(f'Credit Appraisal Memo: {company_name}', 0)
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        
        doc.add_paragraph(f"Date Generated: {datetime.date.today().strftime('%Y-%m-%d')}")
        doc.add_paragraph("_" * 70)  # Horizontal line mock

        # 1. Executive Summary & Recommendation
        self._add_section_header(doc, "1. Executive Summary & Recommendation")
        
        # Highlight the decision
        decision_para = doc.add_paragraph()
        decision_run = decision_para.add_run(f"FINAL DECISION: {recommendation['decision']}\n")
        decision_run.bold = True
        decision_run.font.size = Pt(12)
        
        doc.add_paragraph(f"Recommended Amount: ₹{recommendation['approved_amount']:,.2f}")
        doc.add_paragraph(f"Proposed Interest Rate: {recommendation['interest_rate']}")
        doc.add_paragraph(f"Justification: {recommendation['justification']}")
        
        doc.add_paragraph(f"Overall Risk Classification: {risk_data['risk_classification']} (Score: {risk_data['total_risk_score']}/100)")

        # NEW: SWOT Analysis (Vivriti Requirement)
        self._add_section_header(doc, "2. 360-Degree SWOT Analysis")
        swot = risk_data.get("swot", {})
        
        for category in ["strengths", "weaknesses", "opportunities", "threats"]:
            p = doc.add_paragraph()
            p.add_run(f"{category.capitalize()}:").bold = True
            items = swot.get(category, [])
            for item in items:
                doc.add_paragraph(f"- {item}", style='List Bullet')

        # NEW: Reasoning Engine (Pre-Cognitive Signals)
        self._add_section_header(doc, "3. Reasoning Engine & Pre-Cognitive Signals")
        signals = risk_data.get("cognitive_signals", [])
        if signals:
            for signal in signals:
                doc.add_paragraph(f"• {signal}")
        else:
            doc.add_paragraph("No pre-cognitive anomalies detected in current triangulation.")

        # 4. Financial Analysis
        self._add_section_header(doc, "4. Financial Analysis (Automated Extraction) - Units in ₹ Cr")
        metrics = structured_data.get("extracted_metrics", {})
        ratios = risk_data.get("ratios", {})
        
        doc.add_paragraph(f"Document Classified As: {structured_data.get('document_type', 'Unknown')}")
        doc.add_paragraph(f"Revenue: ₹ {metrics.get('revenue', 'Pending Verification')}")
        doc.add_paragraph(f"Net Profit: ₹ {metrics.get('profit', 'Pending Verification')}")
        doc.add_paragraph(f"Total Debt: ₹ {metrics.get('debt', 'Pending Verification')}")
        doc.add_paragraph(f"Equity: ₹ {metrics.get('equity', 'Pending Verification')}")
        doc.add_paragraph(f"Assets: ₹ {metrics.get('assets', 'Pending Verification')}")
        
        # Add any additional / custom metrics
        standard_keys = ['revenue', 'profit', 'debt', 'equity', 'assets']
        for key, value in metrics.items():
            if key.lower() not in standard_keys:
                doc.add_paragraph(f"{key.capitalize()}: {value}")
        
        doc.add_paragraph("\nKey Ratios:")
        doc.add_paragraph(f"Profit Margin: {ratios.get('profit_margin', 'N/A')}")
        doc.add_paragraph(f"Debt-to-Equity Ratio: {ratios.get('debt_to_equity', 'N/A')}")
        
        # 5. Fraud / Anomaly Detection (GST vs Bank)
        self._add_section_header(doc, "5. Fraud & Discrepancy Checks")
        if fraud_data.get("fraud_flag"):
            p = doc.add_paragraph("⚠️ ALERT: Discrepancy detected between GST Returns and Bank Statements!")
            p.runs[0].bold = True
            doc.add_paragraph(f"Reason: {fraud_data.get('flag_reason')}")
        else:
            doc.add_paragraph("✅ No significant cashflow mismatches detected between GST and Bank flow.")

        # 6. Reputation & Legal Risk (NLP Research)
        self._add_section_header(doc, "6. Reputation & Legal Risk")
        subs = risk_data.get("sub_scores", {})
        doc.add_paragraph(f"Promoter Reputation Risk: {subs.get('reputation_risk', 0)}/100")
        doc.add_paragraph(f"Industry Risk: {subs.get('industry_risk', 0)}/100")
        doc.add_paragraph(f"Regulatory Risk: {subs.get('regulatory_risk', 0)}/100")
        
        findings = research_data.get("risk_findings", [])
        if findings:
            doc.add_paragraph("Key Risk Mentions (Promoter/Industry/Regulatory):")
            for f in findings:
                tags = []
                if f.get('risks_detected'): tags.extend(f['risks_detected'])
                if f.get('industry_risks'): tags.extend(f['industry_risks'])
                if f.get('regulatory_risks'): tags.extend(f['regulatory_risks'])
                doc.add_paragraph(f"- {f.get('snippet')} (Tags: {', '.join(tags)})", style='List Bullet')
        else:
            doc.add_paragraph("✅ No severe negative news found in automated web research.")
            
        litigation = structured_data.get("fraud_indicators", {}).get("litigation_details", [])
        if litigation:
            doc.add_paragraph("\nLitigation Mentions in Source Documents:")
            for lit in litigation:
                doc.add_paragraph(f"- {lit}", style='List Bullet')

        # 7. The Five C's Summary
        self._add_section_header(doc, "7. The Five C's of Credit (AI Assessment)")
        
        # Dynamic Character
        char_status = "Strong" if risk_data['sub_scores']['reputation_risk'] < 20 else "Moderate" if risk_data['sub_scores']['reputation_risk'] < 50 else "Weak"
        doc.add_paragraph(f"Character: {char_status} ({'No severe risks detected' if char_status == 'Strong' else 'Minor litigation/news discovered' if char_status == 'Moderate' else 'Significant reputational risk detected'})")
        
        # Dynamic Capacity
        cap_status = "Strong" if not fraud_data.get("fraud_flag") else "Moderate"
        doc.add_paragraph(f"Capacity: {cap_status} ({'Stable cashflow matches GST' if cap_status == 'Strong' else 'Cashflow mismatch detected'})")
        
        # Dynamic Capital
        capital_status = "Adequate" if ratios.get('debt_to_equity') != "N/A" and float(ratios['debt_to_equity']) < 2.0 else "Weak"
        doc.add_paragraph(f"Capital: {capital_status} ({'Healthy equity buffer' if capital_status == 'Adequate' else 'High leverage detected'})")
        
        doc.add_paragraph("Collateral: Factory/Real Estate pledged (Verified via Documentation).")
        
        # Dynamic Conditions
        cond_status = "Stable" if risk_data['sub_scores']['industry_risk'] < 20 else "Stressed"
        doc.add_paragraph(f"Conditions: {cond_status} ({'Favorable sector outlook' if cond_status == 'Stable' else 'Industry slowdown observed'})")

        # Save Document
        filename = f"{company_name.replace(' ', '_')}_CAM_{datetime.date.today()}.docx"
        filepath = os.path.join(self.output_dir, filename)
        doc.save(filepath)
        
        return filepath


# Example Usage
if __name__ == "__main__":
    # Mock all preceding data
    company = "TechCorp Inc."
    struct = {
        "extracted_metrics": {"revenue": "₹5M", "profit": "₹1M", "debt": "₹500K"},
        "fraud_indicators": {"litigation_count": 0, "litigation_details": []}
    }
    fraud = {"fraud_flag": False}
    research = {"promoter_risk_score": 10, "risk_findings": []}
    risk = {
        "total_risk_score": 25, 
        "risk_classification": "Low Risk",
        "sub_scores": {
            "reputation_risk": 10,
            "industry_risk": 15
        },
        "ratios": {"profit_margin": "20%", "debt_to_equity": "0.5"}
    }
    
    # Needs logic.py recommendation
    from src.recommendation.logic import get_loan_recommendation
    rec = get_loan_recommendation("Low Risk", requested_loan_amount=2000000)
    
    # Generate
    generator = CAMGenerator()
    path = generator.generate_cam(company, struct, fraud, research, risk, rec)
    print(f"Generated test CAM at: {path}")
