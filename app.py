import streamlit as st
from resume_parser import extract_text_from_pdf, parse_resume

st.title("Resume Parser")

uploaded_file = st.file_uploader("Upload a resume PDF", type=["pdf"])
if uploaded_file is not None:
    text = extract_text_from_pdf(uploaded_file)
    result = parse_resume(text)
    st.json(result)