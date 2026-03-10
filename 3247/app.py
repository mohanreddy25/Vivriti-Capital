import streamlit as st
import os
import json
import time
import google.generativeai as genai

# Import project modules
from src.ingestion.parser import DocumentParser
from src.ingestion.extractor import FinancialExtractor
from src.analysis.fraud_analysis import FraudAnalyzer
from src.research.agent import ResearchAgent
from src.scoring.engine import RiskScoringEngine
from src.scoring.quantum_scorer import QuantumRiskOptimizer
from src.recommendation.logic import get_loan_recommendation
from src.reporting.cam_builder import CAMGenerator

# Set up raw data directory for uploads
os.makedirs("data/raw", exist_ok=True)

st.set_page_config(page_title="AI Credit Analyst", layout="wide")

st.title("🤖 AI Credit Decisioning Engine")
st.write("Upload company financial documents to generate an automated Credit Appraisal Memo (CAM).")

# --- SESSION STATE INITIALIZATION ---
if "step" not in st.session_state:
    st.session_state.step = 1
if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = None
if "onboarding_data" not in st.session_state:
    st.session_state.onboarding_data = {}
if "p_notes" not in st.session_state:
    st.session_state.p_notes = ""
if "uploaded_files_data" not in st.session_state:
    st.session_state.uploaded_files_data = {}
if "custom_schema" not in st.session_state:
    st.session_state.custom_schema = []

# --- SIDEBAR (Persistent Settings) ---
with st.sidebar:
    st.header("⚙️ System Settings")
    default_key = ""
    google_api_key = st.text_input("Google Gemini API Key", value=default_key, type="password", placeholder="Enter your API key")
    if not google_api_key:
        st.warning("⚠️ Enter your Gemini API key above to enable the AI Assistant.")
    use_quantum = st.checkbox("Enable Quantum Optimization", value=True)
    use_samples = st.checkbox("Use Sample Documents", value=False)
    use_sandbox = True
    
    if st.button("🔄 Reset Application"):
        st.session_state.step = 1
        st.session_state.analysis_results = None
        st.session_state.onboarding_data = {}
        st.rerun()

# --- MAIN RENDERER ---
if st.session_state.analysis_results:
    # --- STAGE 4: ANALYSIS & REPORTING (Results View) ---
    res = st.session_state.analysis_results
    st.success(f"✅ Analysis Complete for {res['company_name']}")
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📝 Ingestion & Extraction", 
        "🕵️ Fraud & Research", 
        "⚖️ Risk Score & Decision", 
        "📄 Investment Report", 
        "💬 AI Assistant"
    ])
    
    with tab1:
        st.subheader("Document Parsing & Financial Extraction")
        st.markdown("### 📊 Extracted Financial Metrics (Units in ₹ Cr)")
        col1, col2, col3, col4, col5 = st.columns(5)
        metrics = res["structured_data"].get("extracted_metrics", {})
        col1.metric("Revenue", f"₹ {metrics.get('revenue', 'N/A')}")
        col2.metric("Profit", f"₹ {metrics.get('profit', 'N/A')}")
        col3.metric("Debt", f"₹ {metrics.get('debt', 'N/A')}")
        col4.metric("Equity", f"₹ {metrics.get('equity', 'N/A')}")
        col5.metric("Assets", f"₹ {metrics.get('assets', 'N/A')}")
        
        st.divider()
        st.subheader("🏛️ Entity Details")
        d = st.session_state.onboarding_data
        c1, c2, c3 = st.columns(3)
        c1.write(f"**CIN:** {d.get('cin', 'N/A')}")
        c2.write(f"**PAN:** {d.get('pan', 'N/A')}")
        c3.write(f"**Sector:** {d.get('sector', 'N/A')}")

    with tab2:
        colA, colB = st.columns(2)
        with colA:
            st.subheader("🏦 GST vs Bank Analysis")
            f_data = res["fraud_data"]
            if f_data.get("fraud_flag"):
                st.error(f"🚨 **FRAUD ALERT:** {f_data.get('flag_reason')}")
            else:
                st.success("✅ No cashflow mismatch detected.")
            m1, m2, m3 = st.columns(3)
            m1.metric("Bank Inflows", f"₹{f_data.get('total_bank_inflow', 0):,.0f}")
            m2.metric("Total GST Sales", f"₹{f_data.get('total_gst_sales', 0):,.0f}")
            m3.metric("Variance", f"{f_data.get('variance_percentage', 0)}%")
        with colB:
            st.subheader("📰 NLP Background Research")
            r_data = res["research_data"]
            risk_score = r_data.get("promoter_risk_score", 0)
            if risk_score > 50: st.warning(f"🚨 High Reputational Risk (Score: {risk_score}/100)")
            elif risk_score > 20: st.info(f"⚠️ Moderate Reputational Risk (Score: {risk_score}/100)")
            else: st.success(f"✅ Low Reputational Risk (Score: {risk_score}/100)")
            st.write(f"Scanned {r_data.get('total_articles_scanned', 0)} recent news articles.")
            
            st.divider()
            st.subheader("💡 Primary Insight Sentiment")
            p_score = res["risk_data"]["sub_scores"]["primary_insight"]
            if p_score < 40: st.success(f"✅ Positive Feedback (Score: {p_score}/100)")
            elif p_score < 65: st.info(f"⚠️ Neutral Observations (Score: {p_score}/100)")
            else: st.error(f"🚨 Negative Sentiment (Score: {p_score}/100)")

    with tab3:
        st.subheader("⚖️ Final AI Underwriting Decision")
        final_score = res["final_display_score"]
        st.progress(final_score / 100)
        st.markdown(f"**Total AI Risk Score:** `{final_score} / 100` ({res['display_classification']})")
        
        subs = res["risk_data"].get("sub_scores", {})
        
        s1, s2, s3, s4, s5, s6 = st.columns(6)
        s1.metric("Financial", f"{subs.get('financial_health', 0)}")
        s2.metric("Fraud", f"{subs.get('fraud_signals', 0)}")
        s3.metric("Litigation", f"{subs.get('litigation_risk', 0)}")
        s4.metric("Reputation", f"{subs.get('reputation_risk', 0)}")
        s5.metric("Primary", f"{subs.get('primary_insight', 0)}")
        s6.metric("Industry", f"{subs.get('industry_risk', 0)}")
        
        st.divider()
        st.subheader("Loan Recommendation")
        rec = res["recommendation"]
        if rec["decision"] == "APPROVED": st.success(f"**{rec['decision']}** - ₹{rec['approved_amount']:,.2f}")
        else: st.warning(f"**{rec['decision']}**")
        st.write(f"**Rationale:** {rec['justification']}")

    with tab4:
        st.subheader("📄 Vivriti Comprehensive Investment Report")
        st.info("This report includes SWOT Analysis and Pre-Cognitive Risk Signals.")
        with open(res["cam_path"], "rb") as file:
            st.download_button(label="📥 Download Investment Report (.docx)", data=file, file_name=os.path.basename(res["cam_path"]))

    with tab5:
        st.subheader("💬 AI Credit Assistant")
        
        # --- BUILT-IN RULE-BASED CHATBOT (No API required) ---
        def _local_answer(query, res):
            q = query.lower()
            r = res
            swot = r["risk_data"].get("swot", {})
            metrics = r["structured_data"].get("extracted_metrics", {})
            rec = r["recommendation"]
            signals = r["risk_data"].get("cognitive_signals", [])
            subs = r["risk_data"].get("sub_scores", {})
            
            if any(w in q for w in ["swot", "strength", "weakness", "opportunit", "threat"]):
                s = swot.get("strengths", ["N/A"])
                w = swot.get("weaknesses", ["N/A"])
                o = swot.get("opportunities", ["N/A"])
                t = swot.get("threats", ["N/A"])
                return (
                    f"### SWOT Analysis for **{r['company_name']}**\n\n"
                    f"**✅ Strengths:** {', '.join(s)}\n\n"
                    f"**⚠️ Weaknesses:** {', '.join(w)}\n\n"
                    f"**🚀 Opportunities:** {', '.join(o)}\n\n"
                    f"**🔴 Threats:** {', '.join(t)}"
                )
            elif any(w in q for w in ["risk", "score", "classif"]):
                return (
                    f"**Risk Profile for {r['company_name']}:**\n\n"
                    f"- Overall Score: **{r['final_display_score']}/100** ({r['display_classification']})\n"
                    f"- Financial Health: {subs.get('financial_health', 'N/A')}/100\n"
                    f"- Fraud Signals: {subs.get('fraud_signals', 'N/A')}/100\n"
                    f"- Reputation Risk: {subs.get('reputation_risk', 'N/A')}/100\n"
                    f"- Industry Risk: {subs.get('industry_risk', 'N/A')}/100\n"
                    f"- Primary Insight: {subs.get('primary_insight', 'N/A')}/100"
                )
            elif any(w in q for w in ["decision", "loan", "approv", "reject", "recommend"]):
                amount = f"₹{rec['approved_amount']:,.0f}" if rec['approved_amount'] > 0 else "N/A"
                return (
                    f"**Loan Recommendation:**\n\n"
                    f"- Decision: **{rec['decision']}**\n"
                    f"- Approved Amount: {amount}\n"
                    f"- Interest Rate: {rec.get('interest_rate', 'N/A')}\n"
                    f"- Rationale: {rec.get('justification', 'N/A')}"
                )
            elif any(w in q for w in ["financial", "revenue", "profit", "debt", "equity", "asset"]):
                return (
                    f"**Financial Metrics for {r['company_name']}:**\n\n"
                    f"- Revenue: ₹ {metrics.get('revenue', 'N/A')}\n"
                    f"- Profit: ₹ {metrics.get('profit', 'N/A')}\n"
                    f"- Debt: ₹ {metrics.get('debt', 'N/A')}\n"
                    f"- Equity: ₹ {metrics.get('equity', 'N/A')}\n"
                    f"- Assets: ₹ {metrics.get('assets', 'N/A')}"
                )
            elif any(w in q for w in ["signal", "cognitive", "alert", "triangulat"]):
                if signals:
                    return "**Pre-Cognitive Risk Signals:**\n\n" + "\n".join(f"• {s}" for s in signals)
                else:
                    return "✅ No pre-cognitive risk signals were triggered. The data appears consistent across all dimensions."
            elif any(w in q for w in ["summar", "overview", "brief", "tell me"]):
                return (
                    f"**Credit Assessment Summary — {r['company_name']}**\n\n"
                    f"- **Risk:** {r['final_display_score']}/100 — {r['display_classification']}\n"
                    f"- **Decision:** {rec['decision']}\n"
                    f"- **Key Strength:** {swot.get('strengths', ['N/A'])[0]}\n"
                    f"- **Key Risk:** {swot.get('threats', ['N/A'])[0]}\n"
                    f"- **Cognitive Signal:** {signals[0] if signals else 'None detected'}"
                )
            elif any(w in q for w in ["fraud", "gst", "bank", "mismatch"]):
                fraud = r["fraud_data"]
                if fraud.get("fraud_flag"):
                    return f"🚨 **Fraud Alert Triggered!**\n\nReason: {fraud.get('flag_reason')}"
                return f"✅ **No fraud signals detected.** GST sales and Bank inflows are within acceptable variance."
            else:
                return (
                    f"I'm your AI Credit Assistant for **{r['company_name']}**. You can ask me about:\n\n"
                    f"- 📊 **SWOT Analysis** — Strengths, Weaknesses, Opportunities, Threats\n"
                    f"- ⚖️ **Risk Profile** — Scores, sub-scores, classification\n"
                    f"- 💰 **Financial Metrics** — Revenue, Profit, Debt\n"
                    f"- 🏦 **Fraud Signals** — GST vs Bank analysis\n"
                    f"- 🏆 **Loan Decision** — Recommendation and rationale\n"
                    f"- 🧠 **Pre-Cognitive Signals** — AI risk triangulation"
                )
        
        if "messages" not in st.session_state:
            st.session_state.messages = [{"role": "assistant", "content": f"I've analyzed **{res['company_name']}**. Ask me about Risk, SWOT, Financials, or the Loan Decision!"}]
        
        for msg in st.session_state.messages: 
            st.chat_message(msg["role"]).write(msg["content"])
            
        if chat_input := st.chat_input("Ask about the SWOT, Risk, or Financials..."):
            st.session_state.messages.append({"role": "user", "content": chat_input})
            st.chat_message("user").write(chat_input)
            
            with st.chat_message("assistant"):
                reply = None
                # Try Gemini first if API key is provided
                if google_api_key:
                    try:
                        genai.configure(api_key=google_api_key)
                        model = genai.GenerativeModel('gemini-1.5-pro')
                        context = (
                            f"You are a Senior Credit Analyst. Answer concisely.\n"
                            f"Company: {res['company_name']} | Risk: {res['final_display_score']}/100 ({res['display_classification']})\n"
                            f"Decision: {res['recommendation']['decision']}\n"
                            f"Metrics: {res['structured_data'].get('extracted_metrics')}\n"
                            f"SWOT: {res['risk_data'].get('swot')}\n"
                            f"Signals: {res['risk_data'].get('cognitive_signals')}\n"
                        )
                        response = model.generate_content(f"{context}\n\nUser: {chat_input}")
                        reply = response.text
                    except Exception:
                        pass  # Fall through to built-in chatbot
                
                # Use built-in chatbot as primary or fallback
                if not reply:
                    reply = _local_answer(chat_input, res)
                
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})


elif st.session_state.step == 1:
    # --- STAGE 1: ENTITY ONBOARDING ---
    st.header("Step 1: Entity Onboarding")
    st.write("Enter basic details for the credit assessment.")
    
    with st.form("onboarding_form"):
        col1, col2 = st.columns(2)
        c_name = col1.text_input("Company Name", value=st.session_state.onboarding_data.get("company_name", ""))
        c_promoter = col2.text_input("Key Promoter", value=st.session_state.onboarding_data.get("promoter_name", ""))
        
        col3, col4 = st.columns(2)
        c_cin = col3.text_input("CIN (Corporate Identification Number)", value=st.session_state.onboarding_data.get("cin", ""))
        c_pan = col4.text_input("PAN (Permanent Account Number)", value=st.session_state.onboarding_data.get("pan", ""))
        
        col5, col6 = st.columns(2)
        c_sector = col5.selectbox("Sector", ["Manufacturing", "Services", "Retail", "Tech", "Agriculture"], index=0)
        c_turnover = col6.number_input("Annual Turnover (₹ Cr)", min_value=0.0, value=10.0)
        
        st.divider()
        st.subheader("Loan Details")
        col7, col8 = st.columns(2)
        l_amount = col7.number_input("Requested Amount (₹)", min_value=100000, value=1000000)
        l_interest = col8.number_input("Target Interest Rate (%)", min_value=1.0, max_value=30.0, value=10.5, step=0.1)
        l_tenure = st.slider("Tenure (Months)", 6, 60, 24)
        
        submit = st.form_submit_button("Next: Data Ingestion ➡️")
        
        if submit:
            if not (c_name and c_promoter and c_cin):
                st.error("Please fill mandatory fields: Company Name, Promoter, and CIN.")
            else:
                st.session_state.onboarding_data = {
                    "company_name": c_name,
                    "promoter_name": c_promoter,
                    "cin": c_cin,
                    "pan": c_pan,
                    "sector": c_sector,
                    "turnover": c_turnover,
                    "loan_amount": l_amount,
                    "loan_interest": l_interest,
                    "loan_tenure": l_tenure
                }
                st.session_state.step = 2
                st.rerun()

elif st.session_state.step == 2:
    # --- STAGE 2: INTELLIGENT DATA INGESTION ---
    st.header("Step 2: Intelligent Data Ingestion")
    st.write("Upload the 5 critical document types for high-precision analysis.")
    
    with st.form("ingestion_form"):
        f_annual = st.file_uploader("1. Annual Reports (P&L, Cashflow, BS)", type=["pdf"])
        f_alm = st.file_uploader("2. ALM (Asset-Liability Management)", type=["pdf", "csv"])
        f_shareholding = st.file_uploader("3. Shareholding Pattern", type=["pdf", "csv"])
        f_borrowing = st.file_uploader("4. Borrowing Profile", type=["pdf", "csv"])
        f_portfolio = st.file_uploader("5. Portfolio Cuts/Performance", type=["pdf", "csv"])
        
        # We also need the bank/gst for the existing fraud engine
        st.divider()
        st.subheader("Supplementary Data (for Fraud Triangulation)")
        f_bank = st.file_uploader("Bank Statement (CSV)", type=["csv"])
        f_gst = st.file_uploader("GST Returns (CSV)", type=["csv"])
        
        st.divider()
        p_notes = st.text_area("Primary Due Diligence Notes (Field Visit/Interviews)")
        
        c1, c2 = st.columns([1, 5])
        back = c1.form_submit_button("⬅️ Back")
        analyze = st.form_submit_button("🚀 Run Intelligent Analysis")
        
        if back:
            st.session_state.step = 1
            st.rerun()
            
        if analyze:
            if not use_samples and not (f_annual and f_bank and f_gst):
                st.error("Please upload the mandatory documents (Annual Report, Bank, and GST).")
            else:
                with st.spinner("Vivriti AI: Running Auto-Classification..."):
                    # Store files and run initial classification
                    files = {
                        "Annual Report": f_annual,
                        "ALM": f_alm,
                        "Shareholding": f_shareholding,
                        "Borrowing Profile": f_borrowing,
                        "Portfolio": f_portfolio,
                        "Bank Statement": f_bank,
                        "GST Statement": f_gst
                    }
                    
                    saved_files = {}
                    uploaded_data = {}
                    
                    extractor = FinancialExtractor()
                    parser = DocumentParser()
                    
                    for label, file in files.items():
                        if file:
                            path = f"data/raw/temp_{label.lower().replace(' ', '_')}"
                            if hasattr(file, 'name'):
                                path += os.path.splitext(file.name)[1]
                            else:
                                path += ".pdf" # default
                                
                            with open(path, "wb") as f:
                                f.write(file.getbuffer() if hasattr(file, 'getbuffer') else b"")
                            
                            # Auto-classify
                            text_snippet = ""
                            if path.endswith('.pdf'):
                                text_snippet = parser.parse_pdf(path)[:1000]
                            
                            auto_type = extractor.identify_document_type(file.name if hasattr(file, 'name') else label, text_snippet)
                            uploaded_data[label] = {"path": path, "auto_type": auto_type, "manual_type": auto_type}
                    
                    if use_samples:
                        # Mock sample data for review
                        uploaded_data["Annual Report"] = {"path": "data/raw/annual_report.pdf", "auto_type": "Annual Report", "manual_type": "Annual Report"}
                        uploaded_data["Bank Statement"] = {"path": "data/raw/bank_statement.csv", "auto_type": "Bank Statement", "manual_type": "Bank Statement"}
                        uploaded_data["GST Statement"] = {"path": "data/raw/gst_return.csv", "auto_type": "GST Statement", "manual_type": "GST Statement"}

                    st.session_state.p_notes = p_notes
                    st.session_state.uploaded_files_data = uploaded_data
                    st.session_state.step = 3
                    st.rerun()

elif st.session_state.step == 3:
    # --- STAGE 3: CLASSIFICATION REVIEW & DYNAMIC SCHEMA ---
    st.header("Step 3: Classification Review & Schema Mapping")
    st.write("Review the auto-classification and define the extraction schema.")
    
    with st.form("review_form"):
        st.subheader("📋 Document Classification")
        doc_categories = ["Annual Report", "ALM", "Shareholding Pattern", "Borrowing Profile", "Portfolio Performance", "Bank Statement", "GST Statement", "Other"]
        
        updated_types = {}
        for label, data in st.session_state.uploaded_files_data.items():
            col_a, col_b = st.columns([2, 1])
            col_a.write(f"**Source:** {label}")
            idx = doc_categories.index(data["manual_type"]) if data["manual_type"] in doc_categories else 0
            new_type = col_b.selectbox(f"Category for {label}", doc_categories, index=idx, key=f"cat_{label}")
            updated_types[label] = new_type
            
        st.divider()
        st.subheader("🧬 Dynamic Extraction Schema")
        st.write("Define standard and custom fields to extract from these documents.")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Standard Metrics**")
            extract_rev = st.checkbox("Revenue / Turnover", value=True)
            extract_prof = st.checkbox("Net Profit / EBITDA", value=True)
            extract_debt = st.checkbox("Total Debt / Borrowings", value=True)
        with col2:
            st.markdown("**Contextual Insights**")
            extract_swot = st.checkbox("SWOT Signals", value=True)
            extract_fraud = st.checkbox("Fraud Triangulation", value=True)
            
        custom_fields = st.text_input("Custom Extraction Tags (e.g. Depreciation, Contingent Liabilities, Inventory)", placeholder="Enter comma separated tags")
        
        st.divider()
        c1, c2 = st.columns([1, 5])
        back = c1.form_submit_button("⬅️ Back")
        start_analysis = st.form_submit_button("🔨 Confirm & Process Analysis")
        
        if back:
            st.session_state.step = 2
            st.rerun()
            
        if start_analysis:
            # Update manual types
            for label, new_type in updated_types.items():
                st.session_state.uploaded_files_data[label]["manual_type"] = new_type
            
            st.session_state.custom_schema = [f.strip() for f in custom_fields.split(",") if f.strip()]
            
            # RUN ANALYSIS PIPELINE
            with st.spinner("Vivriti AI Engine is Processing..."):
                parser = DocumentParser()
                extractor = FinancialExtractor()
                analyzer = FraudAnalyzer()
                agent = ResearchAgent()
                engine = RiskScoringEngine()
                
                # Get relevant paths from internal file map
                up_data = st.session_state.uploaded_files_data
                fin_path = up_data.get("Annual Report", {}).get("path") or "data/raw/annual_report.pdf"
                bank_path = up_data.get("Bank Statement", {}).get("path") or "data/raw/bank_statement.csv"
                gst_path = up_data.get("GST Statement", {}).get("path") or "data/raw/gst_return.csv"
                
                parsed_data = parser.process_document(fin_path) 
                
                # Use the manual classification and custom schema
                structured_data = extractor.consolidate_financial_data(
                    parsed_data, 
                    sandbox_mode=use_sandbox,
                    doc_type=up_data.get("Annual Report", {}).get("manual_type", "Annual Report"),
                    custom_fields=st.session_state.custom_schema
                )
                
                fraud_data = analyzer.detect_cashflow_mismatch(bank_path, gst_path)
                
                onboarding = st.session_state.onboarding_data
                research_data = agent.run_background_check(onboarding["company_name"], onboarding["promoter_name"])
                
                risk_data = engine.calculate_overall_score(structured_data, fraud_data, research_data, st.session_state.p_notes)
                
                final_score = risk_data["total_risk_score"]
                display_class = risk_data["risk_classification"]
                rec = get_loan_recommendation(display_class, onboarding["loan_amount"])
                
                # Inject interest rate if provided
                if onboarding.get("loan_interest"):
                    rec["interest_rate"] = f"{onboarding['loan_interest']}%"
                
                cam_gen = CAMGenerator()
                cam_path = cam_gen.generate_cam(onboarding["company_name"], structured_data, fraud_data, research_data, risk_data, rec)
                
                st.session_state.analysis_results = {
                    "company_name": onboarding["company_name"],
                    "promoter_name": onboarding["promoter_name"],
                    "structured_data": structured_data,
                    "fraud_data": fraud_data,
                    "research_data": research_data,
                    "risk_data": risk_data,
                    "final_display_score": final_score,
                    "display_classification": display_class,
                    "recommendation": rec,
                    "cam_path": cam_path,
                    "quantum_data": {"is_active": False}
                }
                st.rerun()
