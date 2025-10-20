import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime
import json
import os

# ----------------------------
# Configuration & Mock AI Backend
# ----------------------------

AI_SERVICES = [
    "credit_scoring",
    "fraud_detection",
    "personalized_offers",
    "risk_monitoring",
    "customer_support_automation",
    "investment_recommendations",
    "loan_eligibility"
]

# AI Model versions and configurations
AI_MODELS = {
    "credit_scoring": {"version": "v2.1", "last_updated": "2025-09-15", "accuracy": 0.89},
    "fraud_detection": {"version": "v3.0", "last_updated": "2025-10-01", "accuracy": 0.94},
    "personalized_offers": {"version": "v1.8", "last_updated": "2025-08-20", "accuracy": 0.82},
    "risk_monitoring": {"version": "v2.5", "last_updated": "2025-09-10", "accuracy": 0.91},
    "customer_support_automation": {"version": "v1.5", "last_updated": "2025-07-30", "accuracy": 0.87},
    "investment_recommendations": {"version": "v2.0", "last_updated": "2025-09-25", "accuracy": 0.85},
    "loan_eligibility": {"version": "v2.3", "last_updated": "2025-10-05", "accuracy": 0.88}
}

DATA_SOURCES = {
    "salary_credits": "Your credited salary (last 12 months)",
    "transaction_history": "Spending & transfer patterns",
    "utility_payments": "Bill payment consistency",
    "account_balance": "Average & minimum balance",
    "social_media": "Social profiles (opt-in only)",
    "location_data": "Geolocation from mobile app",
    "web_browsing": "Bank website behavior"
}

# Simulated current user profile (in real system: pulled from secure DB)
def get_current_profile():
    return {
        "user_id": "user_12345",
        "age": 34,
        "income": 850000,
        "credit_score": 690,
        "credit_utilization": 42,
        "savings": 180000,
        "loan_amount_requested": 4500000,
        "recent_transaction": {"amount": 300000, "location": "Dubai", "type": "Intl Transfer"},
        "location": "Mumbai",
        "rural": False,
        "gender": "Female"
    }

# Simulated AI decision logic with detailed explanations
def run_credit_decision(profile):
    reasons = []
    positive_factors = []
    weights = {}
    
    # Credit Score Analysis
    if profile["credit_score"] < 700:
        reasons.append({
            "factor": "Credit Score",
            "explanation": f"Your credit score ({profile['credit_score']}) is below our threshold of 700.",
            "impact": "High",
            "recommendation": "Pay bills on time, reduce debt, and avoid new credit inquiries to improve your score."
        })
        weights["credit_score"] = -0.4
    else:
        positive_factors.append(f"Strong credit score ({profile['credit_score']})")
        weights["credit_score"] = 0.3
    
    # Credit Utilization Analysis
    if profile["credit_utilization"] > 30:
        reasons.append({
            "factor": "Credit Utilization",
            "explanation": f"You're using {profile['credit_utilization']}% of your available credit. We recommend keeping it below 30%.",
            "impact": "Medium",
            "recommendation": f"Try to reduce your credit usage by ₹{int((profile['credit_utilization'] - 30) * 10000)} to meet the threshold."
        })
        weights["credit_utilization"] = -0.3
    else:
        positive_factors.append(f"Healthy credit utilization ({profile['credit_utilization']}%)")
        weights["credit_utilization"] = 0.2
    
    # Savings Analysis
    if profile["savings"] < 200000:
        reasons.append({
            "factor": "Savings Balance",
            "explanation": f"Your savings (₹{profile['savings']:,}) are below the recommended ₹2,00,000.",
            "impact": "Medium",
            "recommendation": f"Build your savings by ₹{200000 - profile['savings']:,} to strengthen your application."
        })
        weights["savings"] = -0.2
    else:
        positive_factors.append(f"Adequate savings (₹{profile['savings']:,})")
        weights["savings"] = 0.25
    
    # Income Analysis
    if profile["income"] < 600000:
        reasons.append({
            "factor": "Annual Income",
            "explanation": f"Your annual income (₹{profile['income']:,}) is below our minimum threshold.",
            "impact": "High",
            "recommendation": "Consider adding a co-applicant or waiting until your income increases."
        })
        weights["income"] = -0.3
    else:
        positive_factors.append(f"Good annual income (₹{profile['income']:,})")
        weights["income"] = 0.25
    
    approved = len(reasons) == 0
    confidence = calculate_confidence_score(weights)
    
    return approved, reasons, positive_factors, weights, confidence

def calculate_confidence_score(weights):
    """Calculate AI confidence based on weighted factors"""
    total_weight = sum(abs(v) for v in weights.values())
    if total_weight == 0:
        return 0.5
    positive_weight = sum(v for v in weights.values() if v > 0)
    return min(0.99, max(0.01, (positive_weight + 1) / (total_weight + 1)))

def check_fraud_alert(profile):
    tx = profile["recent_transaction"]
    if tx["location"] == "Dubai" and tx["amount"] > 200000:
        return {
            "flagged": True,
            "triggers": [
                "First transaction in this country",
                f"Amount exceeds typical pattern (₹{tx['amount']:,})",
                "No prior travel notification"
            ],
            "timestamp": datetime.now().isoformat()
        }
    return {"flagged": False}

def generate_fairness_report():
    return pd.DataFrame({
        "Segment": ["Urban", "Rural", "Male", "Female", "Age < 30", "Age ≥ 60"],
        "Approval Rate (%)": [76, 61, 74, 71, 69, 57],
        "Decision Count": [1250, 420, 950, 720, 630, 310]
    })

# ----------------------------
# Persistent Storage (Local JSON)
# ----------------------------

DATA_DIR = "ai_governance_data"
os.makedirs(DATA_DIR, exist_ok=True)

def get_file_path(filename):
    return os.path.join(DATA_DIR, f"{filename}.json")

def load_consent():
    path = get_file_path("user_consent")
    if os.path.exists(path):
        with open(path, "r") as f:
            data = json.load(f)
            # Handle both old format (bool) and new format (nested dict)
            if data and isinstance(list(data.values())[0], bool):
                # Convert old format to new nested format
                return {svc: {src: True for src in DATA_SOURCES} for svc in AI_SERVICES}
            return data
    return {svc: {src: True for src in DATA_SOURCES} for svc in AI_SERVICES}

def save_consent(consent):
    with open(get_file_path("user_consent"), "w") as f:
        json.dump(consent, f)

def load_profile():
    path = get_file_path("user_profile")
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return get_current_profile()

def save_profile(profile):
    with open(get_file_path("user_profile"), "w") as f:
        json.dump(profile, f)

def log_decision(decision_type, details):
    log_path = get_file_path("audit_log")
    entry = {
        "timestamp": datetime.now().isoformat(),
        "decision_type": decision_type,
        "details": details,
        "model_version": AI_MODELS.get(decision_type.split('_')[0], {}).get("version", "unknown"),
        "consent_at_time": load_consent(),
        "user_id": get_current_profile()["user_id"],
        "auditable": True
    }
    log = []
    if os.path.exists(log_path):
        with open(log_path, "r") as f:
            log = json.load(f)
    log.append(entry)
    with open(log_path, "w") as f:
        json.dump(log, f, indent=2)

def log_data_access(service, data_sources_used):
    """Log when AI accesses customer data"""
    access_log_path = get_file_path("data_access_log")
    entry = {
        "timestamp": datetime.now().isoformat(),
        "service": service,
        "data_sources": data_sources_used,
        "user_id": get_current_profile()["user_id"],
        "purpose": f"AI decision-making for {service}"
    }
    log = []
    if os.path.exists(access_log_path):
        with open(access_log_path, "r") as f:
            log = json.load(f)
    log.append(entry)
    with open(access_log_path, "w") as f:
        json.dump(log, f, indent=2)

def get_bias_metrics():
    """Generate bias detection metrics"""
    return {
        "gender_disparity": 0.03,  # 3% difference
        "rural_urban_gap": 0.15,   # 15% difference
        "age_bias_score": 0.08,    # 8% bias
        "income_fairness": 0.92,   # 92% fair
        "overall_fairness": 0.87   # 87% overall fairness score
    }

# ----------------------------
# Streamlit App
# ----------------------------

st.set_page_config(page_title="Ethical AI Banking Platform", layout="wide")
st.title("🏦 Ethical AI in Banking: Trust, Transparency & Control")

# Sidebar Navigation
st.sidebar.title("🧭 Features")
page = st.sidebar.radio("Go to", [
    "🏠 Dashboard Overview",
    "🔍 AI Decision Explanation",
    "🚨 Real-Time Alerts & Appeals",
    "🎛️ Data Consent & Control",
    "👤 Explain My AI Profile",
    "⚖️ Fairness & Audit Dashboard",
    "🤖 Query AI System",
    "📊 My Data Activity Log"
])

profile = load_profile()
consent = load_consent()

# ----------------------------
# 0. Dashboard Overview
# ----------------------------
if page == "🏠 Dashboard Overview":
    st.header("🏠 Welcome to Ethical AI Banking")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Trust Score", "87%", "+5%")
    with col2:
        st.metric("Active AI Services", "5/7", "2 disabled")
    with col3:
        st.metric("Data Usage", "Controlled", "✓")
    with col4:
        st.metric("Pending Alerts", "1", "-2")
    
    st.markdown("### 🎯 What This Platform Offers")
    st.info("""
    **Complete Transparency & Control Over AI Decisions**
    
    ✅ **Understand AI Decisions**: Get plain-language explanations for every automated decision  
    ✅ **Control Your Data**: Choose exactly what data AI can use for each service  
    ✅ **Real-Time Alerts**: Be notified instantly when AI takes action on your account  
    ✅ **Appeal & Override**: Challenge AI decisions with human review  
    ✅ **Fairness Monitoring**: See how AI treats different customer groups  
    ✅ **Full Auditability**: Access complete logs of all AI actions  
    """)
    
    st.markdown("### 🔒 Your Rights")
    rights_col1, rights_col2 = st.columns(2)
    with rights_col1:
        st.markdown("""
        **Data Rights (GDPR & RBI Compliant)**
        - Right to access your AI profile
        - Right to correct inaccurate data
        - Right to delete your data
        - Right to data portability
        """)
    with rights_col2:
        st.markdown("""
        **AI Decision Rights**
        - Right to explanation of AI decisions
        - Right to human review
        - Right to opt-out of AI decisions
        - Right to know what data was used
        """)
    
    st.markdown("### 📈 Recent AI Activity")
    recent_activity = pd.DataFrame({
        "Time": ["2 hours ago", "1 day ago", "3 days ago", "5 days ago"],
        "Service": ["Fraud Detection", "Credit Scoring", "Personalized Offers", "Risk Monitoring"],
        "Action": ["Flagged Transaction", "Loan Application Reviewed", "Investment Product Suggested", "Account Health Check"],
        "Status": ["✅ Resolved", "❌ Denied", "✓ Accepted", "✓ Normal"]
    })
    st.dataframe(recent_activity, use_container_width=True)

# ----------------------------
# 1. AI Decision Explanation
# ----------------------------
elif page == "🔍 AI Decision Explanation":
    st.header("🔍 AI Decision Explanation with Natural Language")
    
    st.markdown("""
    This feature provides **clear, understandable explanations** for every AI-driven decision.
    No technical jargon - just plain language you can understand.
    """)
    
    decision_type = st.selectbox("Select Decision to Explain", [
        "Credit/Loan Application",
        "Fraud Alert",
        "Investment Recommendation",
        "Credit Limit Change",
        "Interest Rate Adjustment"
    ])
    
    if decision_type == "Credit/Loan Application":
        st.subheader("📋 Credit Decision Analysis")
        
        # Get detailed decision
        approved, reasons, positive_factors, weights, confidence = run_credit_decision(profile)
        
        # Decision Status with Confidence
        status_col1, status_col2 = st.columns([2, 1])
        with status_col1:
            if approved:
                st.success(f"✅ **Application APPROVED**")
            else:
                st.error(f"❌ **Application DENIED**")
        with status_col2:
            st.metric("AI Confidence", f"{confidence*100:.1f}%")
        
        # Log this decision
        log_decision("credit_scoring", {
            "approved": approved,
            "confidence": confidence,
            "loan_amount": profile.get("loan_amount_requested", 0)
        })
        log_data_access("credit_scoring", ["salary_credits", "transaction_history", "credit_score"])
        
        # Positive Factors
        if positive_factors:
            st.markdown("### ✅ What Worked in Your Favor")
            for pf in positive_factors:
                st.success(f"✓ {pf}")
        
        # Negative Factors with Detailed Explanations
        if reasons:
            st.markdown("### ⚠️ Areas of Concern (Plain Language)")
            for idx, reason in enumerate(reasons, 1):
                with st.expander(f"{idx}. {reason['factor']} - Impact: {reason['impact']}", expanded=True):
                    st.write(f"**Why this matters:** {reason['explanation']}")
                    st.info(f"**What you can do:** {reason['recommendation']}")
        
        # Model Information
        st.markdown("### 🤖 AI Model Information")
        model_info = AI_MODELS.get("credit_scoring", {})
        info_col1, info_col2, info_col3 = st.columns(3)
        with info_col1:
            st.metric("Model Version", model_info.get("version", "N/A"))
        with info_col2:
            st.metric("Last Updated", model_info.get("last_updated", "N/A"))
        with info_col3:
            st.metric("Accuracy", f"{model_info.get('accuracy', 0)*100:.0f}%")
    
    # What-if simulator
    st.markdown("### 🔮 What-If Scenario Simulator")
    st.markdown("Test different scenarios to see how changes would affect your application:")
    
    col1, col2 = st.columns(2)
    with col1:
        sim_income = st.number_input("Simulated Income (₹)", value=profile["income"])
    with col2:
        sim_util = st.slider("Simulated Credit Utilization (%)", 0, 100, profile["credit_utilization"])
    
    col3, col4 = st.columns(2)
    with col3:
        sim_credit_score = st.slider("Simulated Credit Score", 300, 850, profile["credit_score"])
    with col4:
        sim_savings = st.number_input("Simulated Savings (₹)", min_value=0, value=profile["savings"])
    
    sim_profile = profile.copy()
    sim_profile.update({
        "income": sim_income, 
        "credit_utilization": sim_util,
        "credit_score": sim_credit_score,
        "savings": sim_savings
    })
    sim_approved, sim_reasons, sim_positive, sim_weights, sim_confidence = run_credit_decision(sim_profile)
    
    st.markdown("#### 🎯 Simulated Outcome:")
    result_col1, result_col2 = st.columns([2, 1])
    with result_col1:
        if sim_approved:
            st.success("✅ Would be APPROVED")
        else:
            st.error("❌ Would be DENIED")
    with result_col2:
        st.metric("Confidence", f"{sim_confidence*100:.1f}%")
    
    if sim_positive:
        st.markdown("**Positive Factors:**")
        for pf in sim_positive:
            st.write(f"✓ {pf}")
    
    if sim_reasons:
        st.markdown("**Remaining Issues:**")
        for reason in sim_reasons:
            st.write(f"⚠️ {reason['factor']}: {reason['explanation']}")
    
    # Visual dashboard
    impact_df = pd.DataFrame({
        "Factor": ["Credit Score", "Utilization", "Savings"],
        "Value": [profile["credit_score"], profile["credit_utilization"], profile["savings"]],
        "Threshold": [700, 30, 200000],
        "Status": [
            "✅" if profile["credit_score"] >= 700 else "⚠️",
            "✅" if profile["credit_utilization"] <= 30 else "⚠️",
            "✅" if profile["savings"] >= 200000 else "⚠️"
        ]
    })
    st.markdown("### 📊 Decision Factor Dashboard")
    st.dataframe(impact_df, use_container_width=True)

# ----------------------------
# 2. Real-Time Alerts & Appeals
# ----------------------------
elif page == "🚨 Real-Time Alerts & Appeals":
    st.header("🚨 Real-Time AI Alerts & Appeals")
    
    fraud = check_fraud_alert(profile)
    if fraud["flagged"]:
        st.warning("⚠️ AI has flagged a recent transaction as unusual.")
        st.info(f"**Time**: {fraud['timestamp'][:19]}")
        
        st.markdown("### 🔍 Why Was This Triggered?")
        for t in fraud["triggers"]:
            st.write(f"- {t}")
        
        st.markdown("### 🛡️ Take Action")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ This Was Me – Whitelist"):
                st.success("Pattern whitelisted. No future alerts for similar transactions.")
                log_decision("fraud_appeal", {"action": "whitelisted", "location": profile["recent_transaction"]["location"]})
        with col2:
            if st.button("🔒 Lock Account & Investigate"):
                st.error("Account temporarily locked. Support will contact you.")
    else:
        st.success("✅ No active alerts. All AI actions are within your normal behavior.")

# ----------------------------
# 3. Data Consent & Control
# ----------------------------
elif page == "🎛️ Data Consent & Control":
    st.header("🎛️ Granular Data Consent")
    
    st.markdown("Control which data sources are used for each AI service:")
    
    new_consent = {}
    for svc in AI_SERVICES:
        st.subheader(f"**{svc.replace('_', ' ').title()}**")
        cols = st.columns(len(DATA_SOURCES))
        svc_consent = {}
        for i, (src, desc) in enumerate(DATA_SOURCES.items()):
            key = f"{svc}_{src}"
            default = consent.get(svc, {}).get(src, False)
            svc_consent[src] = cols[i].checkbox(
                src.replace('_', ' ').title(),
                value=default,
                help=desc,
                key=key  # Unique key for each checkbox
            )
        new_consent[svc] = svc_consent
    
    if st.button("💾 Save All Consent Preferences"):
        save_consent(new_consent)
        st.success("✅ Consent preferences updated!")
        log_decision("consent_update", new_consent)
    
    st.markdown("### 📥 Data Rights")
    col1, col2 = st.columns(2)
    with col1:
        profile_json = json.dumps(profile, indent=2)
        st.download_button("📄 Download My AI Profile", profile_json, "my_ai_profile.json")
    with col2:
        if st.button("🗑️ Request Full Data Deletion"):
            st.warning("Deletion request logged. Processed within 72 hours per regulatory policy.")

# ----------------------------
# 4. Explain My AI Profile
# ----------------------------
elif page == "👤 Explain My AI Profile":
    st.header("👤 Explain My AI Profile")
    
    st.markdown("This is the profile our AI systems use to make decisions about you:")
    
    editable = {}
    editable["age"] = st.number_input("Age", min_value=18, max_value=100, value=profile["age"])
    editable["income"] = st.number_input("Annual Income (₹)", min_value=0, value=profile["income"])
    editable["credit_score"] = st.slider("Credit Score", 300, 850, profile["credit_score"])
    editable["credit_utilization"] = st.slider("Credit Utilization (%)", 0, 100, profile["credit_utilization"])
    editable["savings"] = st.number_input("Savings Balance (₹)", min_value=0, value=profile["savings"])
    editable["location"] = st.text_input("Location", profile["location"])
    editable["rural"] = st.checkbox("Rural Resident", profile["rural"])
    editable["gender"] = st.selectbox("Gender", ["Male", "Female", "Other"], 
                                      index=["Male", "Female", "Other"].index(profile["gender"]))
    
    if st.button("🔄 Update Profile & Re-evaluate"):
        editable["user_id"] = profile["user_id"]
        editable["loan_amount_requested"] = profile["loan_amount_requested"]
        editable["recent_transaction"] = profile["recent_transaction"]
        save_profile(editable)
        st.success("Profile updated! AI decisions will reflect these changes.")

# ----------------------------
# 5. Fairness & Audit Dashboard
# ----------------------------
elif page == "⚖️ Fairness & Audit Dashboard":
    st.header("📊 AI Governance: Fairness & Audit")
    
    st.subheader("⚖️ Fairness Report (Last 30 Days)")
    fairness_df = generate_fairness_report()
    fig = px.bar(fairness_df, x="Segment", y="Approval Rate (%)", 
                 color="Approval Rate (%)", color_continuous_scale="Blues")
    st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("📋 Auditable Decision Log")
    log_path = get_file_path("audit_log")
    if os.path.exists(log_path):
        with open(log_path, "r") as f:
            log = json.load(f)
        if log:
            log_df = pd.DataFrame(log)
            log_df["timestamp"] = pd.to_datetime(log_df["timestamp"])
            st.dataframe(log_df[["timestamp", "decision_type", "model_version"]].sort_values("timestamp", ascending=False),
                         use_container_width=True)
        else:
            st.write("No decisions logged yet.")
    else:
        st.write("No audit log found.")
    
    st.subheader("🔄 Human-in-the-Loop Override")
    st.write("Review and override high-stakes AI decisions:")
    case = st.selectbox("Select Decision to Override", ["Loan Application #L-8892", "Fraud Alert #F-2025-10-18"])
    action = st.radio("Override Action", ["Approve", "Deny", "Escalate to Senior Analyst"])
    justification = st.text_area("Justification (required for audit)")
    if st.button("✅ Apply Human Override") and justification:
        log_decision("human_override", {
            "case_id": case,
            "action": action,
            "justification": justification,
            "overridden_by": "compliance_officer"
        })
        st.success("Override recorded in audit log.")
    
    # Bias Detection Metrics
    st.subheader("🎯 Bias Detection & Fairness Metrics")
    bias_metrics = get_bias_metrics()
    
    metric_col1, metric_col2, metric_col3 = st.columns(3)
    with metric_col1:
        val = bias_metrics["gender_disparity"]
        st.metric("Gender Disparity", f"{val*100:.1f}%", 
                 "✓ Within Acceptable Limit" if val < 0.05 else "⚠️ Needs Review")
    with metric_col2:
        val = bias_metrics["rural_urban_gap"]
        st.metric("Rural-Urban Gap", f"{val*100:.1f}%",
                 "✓ Within Acceptable Limit" if val < 0.10 else "⚠️ Needs Review")
    with metric_col3:
        st.metric("Overall Fairness Score", f"{bias_metrics['overall_fairness']*100:.0f}%",
                 "✓ Good" if bias_metrics['overall_fairness'] > 0.80 else "⚠️ Needs Improvement")

# ----------------------------
# 6. Query AI System
# ----------------------------
elif page == "🤖 Query AI System":
    st.header("🤖 Ask the AI System Questions")
    
    st.markdown("""
    Have questions about how AI works in your banking? Ask here and get instant answers!
    This feature allows you to **query the AI for clarifications** on any automated recommendation or decision.
    """)
    
    # Predefined questions
    st.subheader("💡 Common Questions")
    common_questions = [
        "Why was my credit limit reduced?",
        "What data do you use for fraud detection?",
        "How can I improve my credit score?",
        "Why am I seeing these investment recommendations?",
        "What factors affect my loan interest rate?",
        "How does the AI detect unusual transactions?",
        "Can I opt-out of AI-driven decisions?",
        "What happens to my data if I close my account?"
    ]
    
    selected_question = st.selectbox("Select a question or type your own below:", [""] + common_questions)
    
    custom_question = st.text_area("Or ask your own question:", value=selected_question if selected_question else "")
    
    if st.button("🔍 Ask AI") and custom_question:
        st.markdown("### 💬 AI Response")
        
        # Simulated intelligent responses based on question content
        question_lower = custom_question.lower()
        
        if "credit limit" in question_lower or "reduced" in question_lower:
            st.info("""
            **Why your credit limit was reduced:**
            
            Our AI detected the following pattern changes:
            - Your credit utilization increased to 67% (from 42% last month)
            - Two missed payment alerts in the last 90 days
            - Credit score decreased by 25 points
            
            The AI model (v2.1-credit-risk) automatically adjusts limits to protect both you and the bank from over-leverage.
            
            **How to restore your limit:**
            1. Make on-time payments for the next 3 months
            2. Reduce utilization below 30%
            3. Your limit will be automatically re-evaluated
            
            *You can appeal this decision under 'Real-Time Alerts & Appeals'*
            """)
        
        elif "fraud" in question_lower or "unusual" in question_lower:
            st.info("""
            **How AI Detects Fraud:**
            
            Our fraud detection AI (v3.0) uses multiple data points:
            - **Transaction patterns**: Location, amount, time, merchant type
            - **Historical behavior**: Your typical spending habits
            - **Geographic data**: Sudden location changes
            - **Device fingerprinting**: Login device and IP address
            - **Network analysis**: Connections to known fraud patterns
            
            **Real-time checks:**
            ✓ Every transaction is scored in <100ms
            ✓ High-risk transactions trigger instant alerts
            ✓ You get SMS/app notification within seconds
            
            **Your control:** You can whitelist locations and set custom thresholds in 'Data Consent & Control'
            """)
        
        elif "credit score" in question_lower or "improve" in question_lower:
            st.info(f"""
            **Personalized Credit Score Improvement Plan:**
            
            Your current score: **{profile['credit_score']}**
            Target score: **750+**
            
            **Priority Actions (AI-Recommended):**
            1. 🎯 Reduce credit utilization from {profile['credit_utilization']}% to <30% → +25 points
            2. 💰 Increase savings by ₹{max(0, 200000 - profile['savings']):,} → +15 points
            3. 📅 Make all payments on-time for 6 months → +30 points
            4. ⏳ Maintain oldest credit account (age matters) → +10 points
            5. ❌ Avoid new credit inquiries for 3 months → +5 points
            
            **Estimated Timeline:** 6-9 months to reach 750+
            
            *Track progress in your AI Profile dashboard*
            """)
        
        elif "data" in question_lower and ("use" in question_lower or "collect" in question_lower):
            st.info("""
            **Data Used by AI Services:**
            
            We are **100% transparent** about data usage:
            
            | Service | Data Sources | Your Control |
            |---------|--------------|--------------|
            | Credit Scoring | Salary, Transaction History, Credit Reports | ✓ Customizable |
            | Fraud Detection | Location, Transaction Patterns, Device Info | ✓ Customizable |
            | Personalized Offers | Spending Categories, Savings Balance | ✓ Customizable |
            | Risk Monitoring | Account Balance, Payment History | ✓ Customizable |
            
            **Your Rights:**
            - See exactly what data is used (go to 'Data Consent & Control')
            - Toggle each data source on/off per service
            - Download all your data anytime
            - Request complete deletion
            
            *All data usage is logged and auditable*
            """)
        
        elif "opt-out" in question_lower or "opt out" in question_lower:
            st.info("""
            **Opting Out of AI Decisions:**
            
            Yes, you have the **right to opt-out** of automated decisions!
            
            **What happens when you opt-out:**
            - All decisions go through human review
            - Processing time: 2-3 business days (vs instant AI)
            - Same approval criteria apply
            - No penalty for choosing human review
            
            **How to opt-out:**
            1. Go to 'Data Consent & Control'
            2. Disable the specific AI service
            3. Toggle "Require Human Review for [Service]"
            
            **Hybrid Option:** Keep AI for routine decisions, but require human review for:
            - Loan applications >₹5L
            - Credit limit reductions
            - Account closures
            
            *This is your right under RBI Digital Lending Guidelines*
            """)
        
        elif "close" in question_lower and "account" in question_lower:
            st.info("""
            **Data Deletion Upon Account Closure:**
            
            Per GDPR & RBI regulations:
            
            **Immediate (0-7 days):**
            - AI models stop processing your data
            - Real-time service access revoked
            - Marketing data deleted
            
            **Within 30 days:**
            - Personal identifiable information deleted
            - AI training data anonymized or removed
            - Transactional data archived (regulatory requirement)
            
            **Retention (Legal Requirement):**
            - Some data must be kept for 7 years (RBI mandate)
            - Fully anonymized - cannot identify you
            - Only for regulatory audit purposes
            
            **You can request:**
            - Full data deletion certificate
            - List of archived data
            - Audit log of deletion process
            """)
        
        else:
            st.info("""
            **General AI System Information:**
            
            Our AI banking platform is built on:
            - ✓ Transparency: Every decision is explainable
            - ✓ Control: You decide what data is used
            - ✓ Fairness: Regular bias audits
            - ✓ Privacy: GDPR & RBI compliant
            - ✓ Accountability: Full audit trails
            
            **Want more specific information?**
            Try asking about:
            - Specific AI decisions (credit, fraud, etc.)
            - Data usage and privacy
            - Your rights and controls
            - How to improve your financial profile
            
            Or select from common questions above!
            """)
        
        # Log the query
        log_decision("ai_query", {
            "question": custom_question,
            "timestamp": datetime.now().isoformat()
        })

# ----------------------------
# 7. My Data Activity Log
# ----------------------------
elif page == "📊 My Data Activity Log":
    st.header("📊 My Data Activity Log")
    
    st.markdown("""
    **Complete transparency on when and how AI accesses your data.**
    This log shows every instance of AI services using your information.
    """)
    
    # Data Access Log
    st.subheader("🔍 Recent Data Access")
    access_log_path = get_file_path("data_access_log")
    
    if os.path.exists(access_log_path):
        with open(access_log_path, "r") as f:
            access_log = json.load(f)
        
        if access_log:
            access_df = pd.DataFrame(access_log)
            access_df["timestamp"] = pd.to_datetime(access_df["timestamp"])
            access_df = access_df.sort_values("timestamp", ascending=False)
            
            # Display with expandable details
            for idx, row in access_df.head(20).iterrows():
                with st.expander(f"🕐 {row['timestamp'].strftime('%Y-%m-%d %H:%M:%S')} - {row['service'].replace('_', ' ').title()}"):
                    st.write(f"**Purpose:** {row['purpose']}")
                    st.write(f"**Data Sources Accessed:** {', '.join(row['data_sources'])}")
                    st.write(f"**User ID:** {row['user_id']}")
        else:
            st.info("No data access recorded yet. AI activity will appear here.")
    else:
        st.info("No data access log found. Start using AI services to see activity.")
    
    # Real-time Alerts Settings
    st.subheader("⚡ Real-Time Alert Preferences")
    st.markdown("Get notified when AI accesses your data or makes decisions:")
    
    alert_col1, alert_col2 = st.columns(2)
    with alert_col1:
        st.checkbox("📧 Email Alerts", value=True, key="alert_email")
        st.checkbox("📱 SMS Alerts", value=True, key="alert_sms")
        st.checkbox("🔔 Push Notifications", value=True, key="alert_push")
    with alert_col2:
        st.checkbox("⚠️ High-stakes decisions only", value=False, key="alert_high_stakes")
        st.checkbox("📊 Weekly digest", value=True, key="alert_weekly")
        st.checkbox("🚨 Immediate for fraud alerts", value=True, key="alert_fraud_immediate")
    
    if st.button("💾 Save Alert Preferences"):
        st.success("✅ Alert preferences updated!")
    
    # Data Usage Summary
    st.subheader("📈 Data Usage Summary (Last 30 Days)")
    summary_data = pd.DataFrame({
        "Data Source": list(DATA_SOURCES.keys()),
        "Access Count": [12, 45, 8, 23, 2, 15, 5],
        "Last Accessed": ["2 hours ago", "1 day ago", "3 days ago", "1 day ago", "30 days ago", "5 days ago", "10 days ago"]
    })
    st.dataframe(summary_data, use_container_width=True)
    
    # Export Options
    st.subheader("📥 Export Your Data")
    export_col1, export_col2, export_col3 = st.columns(3)
    with export_col1:
        if st.button("📄 Download Activity Log (JSON)"):
            if os.path.exists(access_log_path):
                with open(access_log_path, "r") as f:
                    data = f.read()
                st.download_button("⬇️ Download JSON", data, "my_data_activity.json")
    with export_col2:
        if st.button("📊 Download as CSV"):
            if os.path.exists(access_log_path):
                with open(access_log_path, "r") as f:
                    access_log = json.load(f)
                if access_log:
                    df = pd.DataFrame(access_log)
                    csv = df.to_csv(index=False)
                    st.download_button("⬇️ Download CSV", csv, "my_data_activity.csv")
    with export_col3:
        if st.button("🗑️ Request Data Deletion"):
            st.warning("⚠️ Data deletion request submitted. Will be processed within 72 hours per regulatory requirements.")
            log_decision("data_deletion_request", {
                "timestamp": datetime.now().isoformat(),
                "status": "pending"
            })

# ----------------------------
# Footer
# ----------------------------
st.sidebar.markdown("---")
st.sidebar.markdown("### � Platform Compliance")
st.sidebar.caption("""
✓ **RBI Digital Lending Guidelines**  
✓ **GDPR Data Protection**  
✓ **AI Ethics Principles**  
✓ **ISO 27001 Security Standards**
""")

st.sidebar.markdown("### 🛡️ Your Protection")
st.sidebar.caption("""
🔒 End-to-end encryption  
👁️ Full transparency  
⚖️ Fairness audits  
📊 Complete auditability  
🚨 Real-time alerts
""")

st.sidebar.markdown("---")
st.sidebar.caption("🏦 **Ethical AI Banking Platform**")
st.sidebar.caption("Built with trust, transparency & customer control")
st.sidebar.caption("© 2025 • GHCI Hackathon Project")