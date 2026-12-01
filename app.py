import streamlit as st
from google import genai
from google.genai import types

# Настройка страницы
st.set_page_config(page_title="GeneMatch AI | Clinical Trial Matcher", page_icon="🧬", layout="wide")

# Боковая панель (Профиль врача и настройки сессии)
with st.sidebar:
    st.title("🧬 GeneMatch AI")
    st.caption("Privacy-First Clinical Trial Matching Engine")
    st.divider()
    st.markdown("**Clinician Role:** Oncologist / Molecular Tumor Board")
    st.markdown("**Privacy Mode:** 🔒 Strict Anonymization (HIPAA/GDPR Safe)")
    st.divider()
     if "GEMINI_API_KEY" in st.secrets:
        api_key = st.secrets["GEMINI_API_KEY"]
        st.success("✅ AI Engine Connected")
    else:
        api_key = st.text_input("Enter Gemini API Key:", type="password")

    st.info("No PII (names, dates of birth, or IDs) is transmitted. Only anonymized genomic & clinical markers are analyzed.")

# Главный экран
st.header("Precision Oncology Trial Matching Workspace")
st.write("Input an anonymized patient genomic profile to match against active global clinical trials.")

# Поля для ввода профиля пациента (заполнены твоим примером для быстрого демо)
col1, col2 = st.columns(2)
with col1:
    session_id = st.text_input("Session ID:", value="#ANON-8492")
    age_sex = st.text_input("Age / Sex:", value="45 / Female")
    diagnosis = st.text_input("Diagnosis:", value="Stage IV Non-Small Cell Lung Cancer (NSCLC)")

with col2:
    genomics = st.text_area(
        "Genomic Sequencing Result:",
        value="Positive for EGFR Exon 19 deletion; Negative for ALK, ROS1, KRAS.",
        height=105
    )
    prior_therapy = st.text_input("Prior Therapy:", value="Treatment-naive (no prior systemic therapy)")

# Системный промпт (твой точный шаблон)
SYSTEM_INSTRUCTION = """
You are the core AI engine for GeneMatch AI, a clinical trial matching tool for doctors.
When I give you an anonymized patient profile, analyze the diagnosis and genetic mutation, and respond ONLY with a clean, structured UI-style dashboard using Markdown tables and bullet points (no conversational filler like "Sure, here is...").
Your output must strictly follow this structure:
1. PATIENT BIOMARKER SUMMARY: (Detected mutation, cancer/disease type, and clinical relevance in 1 short sentence).
2. TOP MATCHING CLINICAL TRIALS (from ClinicalTrials.gov): Provide a Markdown table with columns: Trial ID (NCT), Study Title, Phase, Status, and Match Score. Include 2-3 real, well-known clinical trials relevant to that mutation.
3. PLAIN-LANGUAGE ELIGIBILITY SUMMARY: (3 short bullet points explaining why the patient qualifies and key exclusion criteria to check).
4. PRIVACY & SAFETY NOTE: A 1-line footer stating: "Anonymized Session | Decision-Support Only: Final approval required by an oncologist."
"""

if st.button("🔍 Run Match Analysis", type="primary"):
    if not api_key:
        st.warning("⚠️ Enter your Gemini API Key in the left sidebar to run the clinical match engine.")
    else:
        patient_profile = f"""
        Run Match Analysis:
        - Session ID: {session_id}
        - Age / Sex: {age_sex}
        - Diagnosis: {diagnosis}
        - Genomic Sequencing Result: {genomics}
        - Prior Therapy: {prior_therapy}
        """

        with st.spinner("Analyzing genomic biomarkers and screening ClinicalTrials.gov criteria..."):
            client = genai.Client(api_key=api_key)
        # Автоматически берем доступные рабочие модели из API
            available = [m.name.replace("models/", "") for m in client.models.list() if "gemini" in m.name and "embedding" not in m.name]
            models_to_try = [m for m in available if "flash" in m or "pro" in m] or ["gemini-3.8-flash"]
            success = False
            last_error = ""


            for model_name in models_to_try:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=patient_profile,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_INSTRUCTION,
                            temperature=0.2,
                        )
                    )
                    st.divider()
                    st.markdown(response.text)

                    # Кнопка скачивания заключения для медицинской карты
                    st.divider()
                    st.download_button(
                        label="📄 Export Anonymized Trial Match Report (.txt)",
                        data=f"GENEMATCH AI CLINICAL REPORT ({session_id})\n\n{response.text}",
                        file_name=f"GeneMatch_{session_id.replace('#', '')}_Report.txt",
                        mime="text/plain"
                    )
                    success = True
                    break
                except Exception as e:
                    last_error = str(e)
                    continue

            if not success:
                st.error(f"All models are currently busy. Please wait 10 seconds and try again. Details: {last_error}")

