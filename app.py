import streamlit as st
import pandas as pd
import pickle
import numpy as np
import time
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import io

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Love Lens 💖", layout="centered")

# ---------------- SESSION STATE ----------------
if "started" not in st.session_state:
    st.session_state.started = False
if "evaluated" not in st.session_state:
    st.session_state.evaluated = False

# ---------------- ANIMATED UI ----------------
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
    background: linear-gradient(-45deg, #ff9a9e, #fad0c4, #fbc2eb, #a18cd1);
    background-size: 400% 400%;
    animation: gradientBG 12s ease infinite;
}
@keyframes gradientBG {
    0% {background-position: 0% 50%;}
    50% {background-position: 100% 50%;}
    100% {background-position: 0% 50%;}
}
.glass {
    background: rgba(255, 255, 255, 0.25);
    backdrop-filter: blur(15px);
    padding: 25px;
    border-radius: 20px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.2);
    margin-bottom: 25px;
    animation: fadeInUp 0.8s ease forwards;
}
@keyframes fadeInUp {
    from {transform: translateY(20px); opacity: 0;}
    to {transform: translateY(0px); opacity: 1;}
}
.stButton>button {
    background: linear-gradient(90deg, #ff4b6e, #ff758c);
    color: white;
    border-radius: 12px;
    height: 3em;
    width: 100%;
    font-size: 16px;
    border: none;
    transition: 0.3s;
}
.stButton>button:hover {
    transform: scale(1.05);
    box-shadow: 0px 0px 20px rgba(255, 75, 110, 0.6);
}
.score-text {
    font-size: 42px;
    font-weight: bold;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOGIN ----------------
if not st.session_state.started:
    st.markdown("<div class='glass'>", unsafe_allow_html=True)
    st.title("💖 Welcome to Love Lens")
    st.subheader("AI-Based Compatibility & Relationship Insights")

    partner1 = st.text_input("Partner 1 Name")
    partner2 = st.text_input("Partner 2 Name")

    if st.button("Start Compatibility Test 💘"):
        if partner1 and partner2:
            st.session_state.partner1 = partner1
            st.session_state.partner2 = partner2
            st.session_state.started = True
            st.rerun()
        else:
            st.warning("Please enter both names ❤️")

    st.markdown("</div>", unsafe_allow_html=True)
    st.stop()

# ---------------- LOAD MODEL ----------------
model = pickle.load(open("lovelens_model.pkl", "rb"))

# ---------------- HEADER ----------------
st.markdown("<div class='glass'>", unsafe_allow_html=True)
st.title(f"💞 {st.session_state.partner1} ❤️ {st.session_state.partner2}")
st.subheader("20-Question Compatibility Assessment")
st.markdown("</div>", unsafe_allow_html=True)

# ---------------- QUESTIONS ----------------
questions = [
    "We communicate openly about our feelings.",
    "We listen without interrupting each other.",
    "We resolve misunderstandings calmly.",
    "I fully trust my partner.",
    "My partner trusts me completely.",
    "We are honest even in difficult situations.",
    "We handle conflicts maturely.",
    "Arguments don’t turn into personal attacks.",
    "We apologize and forgive easily.",
    "We emotionally support each other.",
    "We celebrate each other’s achievements.",
    "We feel safe expressing vulnerability.",
    "We agree on financial priorities.",
    "We are comfortable discussing money.",
    "We share similar future goals.",
    "We agree on major life decisions.",
    "Our families are supportive.",
    "We respect each other’s family values.",
    "We motivate each other to grow.",
    "We encourage personal development."
]

options = ["Strongly Disagree", "Disagree", "Neutral", "Agree", "Strongly Agree"]
score_map = {opt: i+1 for i, opt in enumerate(options)}

answers = []

st.markdown("<div class='glass'>", unsafe_allow_html=True)
for i, q in enumerate(questions):
    response = st.radio(f"{i+1}. {q}", options, key=f"q{i}")
    answers.append(score_map[response])
st.markdown("</div>", unsafe_allow_html=True)

# ---------------- REVERSE SCORING (Future Safe) ----------------
# (Currently all questions are positively framed.
# If you add negative questions later, add their indices here.)
negative_indices = []  

processed_answers = []
for idx, value in enumerate(answers):
    if idx in negative_indices:
        processed_answers.append(6 - value)
    else:
        processed_answers.append(value)

# ---------------- FEATURE ENGINEERING ----------------
EI = np.mean(processed_answers[9:12])
CQ = np.mean(processed_answers[0:3])
TS = np.mean(processed_answers[3:6])
CR = np.mean(processed_answers[6:9])
RB = np.mean(processed_answers[12:14])
SV = np.mean(processed_answers[14:16])
MR = np.mean(processed_answers[16:18])
AP = np.mean(processed_answers[18:20])

sections = {
    "Emotional Intimacy": EI,
    "Communication Breakdown": CQ,
    "Trust Issues": TS,
    "Unresolved Conflict": CR,
    "Financial Imbalance": RB,
    "Future Vision Mismatch": SV,
    "Mutual Respect Issues": MR,
    "Growth Misalignment": AP
}

if st.button("Evaluate Marriage Success 💍"):
    st.session_state.evaluated = True

# ---------------- RESULTS ----------------
if st.session_state.evaluated:

    with st.spinner("Analyzing compatibility... 💞"):
        time.sleep(2)

    feature_dict = {
        "EI": EI, "CQ": CQ, "TS": TS, "CR": CR,
        "RB": RB, "SV": SV, "MR": MR, "AP": AP
    }

    input_data = pd.DataFrame([feature_dict])
    input_data = input_data[model.feature_names_in_]

    ml_probability = model.predict_proba(input_data)[0][1] * 100

    # -------- HYBRID COMPATIBILITY FIX --------
    logical_score = (np.mean(processed_answers) / 5) * 100
    final_probability = (logical_score * 0.6) + (ml_probability * 0.4)
    final_probability = max(0, min(100, final_probability))

    st.markdown("<div class='glass'>", unsafe_allow_html=True)

    counter_placeholder = st.empty()
    for i in range(int(final_probability)+1):
        counter_placeholder.markdown(
            f"<div class='score-text'>Compatibility Score: {i}%</div>",
            unsafe_allow_html=True
        )
        time.sleep(0.01)

    st.progress(int(final_probability))

    st.markdown("### 📊 Section-wise Scores")
    for section, score in sections.items():
        st.write(f"**{section}:** {round(score,2)} / 5")

    st.markdown("### ⚠ Relationship Weaknesses")

    weaknesses = {k: v for k, v in sections.items() if v < 3.5}

    universal_reasons = {
        "Communication Breakdown":
            ("Poor Communication",
             "Lack of open communication creates misunderstandings.",
             "Practice weekly honest talks and active listening."),
        "Trust Issues":
            ("Trust Deficit",
             "Trust gaps create insecurity and instability.",
             "Build consistency and transparency."),
        "Unresolved Conflict":
            ("Unresolved Conflicts",
             "Arguments without closure build resentment.",
             "Focus on solving problems instead of blaming."),
        "Emotional Intimacy":
            ("Emotional Disconnection",
             "Lack of bonding can create emotional loneliness.",
             "Spend quality time and express vulnerability."),
        "Financial Imbalance":
            ("Financial Stress",
             "Money disagreements create long-term tension.",
             "Plan finances together clearly."),
        "Future Vision Mismatch":
            ("Future Goal Conflict",
             "Different life goals can create incompatibility.",
             "Discuss long-term plans openly."),
        "Mutual Respect Issues":
            ("Respect Deficit",
             "Lack of respect damages emotional safety.",
             "Validate and appreciate each other."),
        "Growth Misalignment":
            ("Personal Growth Conflict",
             "Growing in different directions creates distance.",
             "Encourage shared growth.")
    }

    pdf_buffer = io.BytesIO()

    if weaknesses:
        for factor in weaknesses:
            title, explanation, solution = universal_reasons[factor]
            st.write(f"⚠ **{title}**")
            st.write(explanation)
            st.write(f"✔ Suggested Improvement: {solution}")
            st.write("")

    # PDF generation
    doc = SimpleDocTemplate(pdf_buffer)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("Love Lens Compatibility Report", styles["Title"]))
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph(
        f"Partners: {st.session_state.partner1} & {st.session_state.partner2}",
        styles["Normal"]))
    elements.append(Spacer(1, 0.2 * inch))
    elements.append(Paragraph(
        f"Compatibility Score: {round(final_probability,2)}%",
        styles["Heading2"]))
    elements.append(Spacer(1, 0.3 * inch))

    for section, score in sections.items():
        elements.append(Paragraph(
            f"{section}: {round(score,2)} / 5",
            styles["Normal"]))
        elements.append(Spacer(1, 0.1 * inch))

    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph("Relationship Weaknesses:", styles["Heading3"]))
    elements.append(Spacer(1, 0.2 * inch))

    if weaknesses:
        for factor in weaknesses:
            title, explanation, solution = universal_reasons[factor]
            elements.append(Paragraph(f"<b>{title}</b>", styles["Normal"]))
            elements.append(Paragraph(explanation, styles["Normal"]))
            elements.append(Paragraph(
                f"Suggested Improvement: {solution}",
                styles["Normal"]))
            elements.append(Spacer(1, 0.3 * inch))
    else:
        elements.append(Paragraph("No major weaknesses detected.", styles["Normal"]))

    doc.build(elements)

    st.download_button(
        "📄 Download PDF Report",
        data=pdf_buffer.getvalue(),
        file_name="LoveLens_Report.pdf",
        mime="application/pdf"
    )

    st.markdown("</div>", unsafe_allow_html=True)

# ---------------- RESTART ----------------
if st.button("Start New Test 🔄"):
    st.session_state.started = False
    st.session_state.evaluated = False
    st.rerun()
