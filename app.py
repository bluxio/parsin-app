import streamlit as st
from resume_parser import extract_text_from_pdf, parse_resume
import json

st.title("Resume Parser")

uploaded_files = st.file_uploader("Upload resume PDFs", type=["pdf"], accept_multiple_files=True)
if uploaded_files:
    results = []
    for uploaded_file in uploaded_files:
        text = extract_text_from_pdf(uploaded_file)
        result = parse_resume(text)
        results.append(result)
    st.table(results)
    combined_json = json.dumps(results, indent=4)
    st.download_button("Download JSON", data=combined_json, file_name="parsed_resumes.json", mime="application/json")