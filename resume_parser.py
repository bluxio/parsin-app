import os
import re
import json
import PyPDF2
import spacy
import pandas as pd

# -------- Load Skills from JSON (with fallback) --------
SKILLS_FALLBACK = [
    "Python", "Java", "C++", "SQL", "Excel",
    "Machine Learning", "Data Analysis",
    "Communication", "Leadership", "Project Management"
]

SKILLS_PATH = os.path.join(os.path.dirname(__file__), "skills.json")
try:
    with open(SKILLS_PATH, "r") as f:
        SKILLS = json.load(f)
        if not isinstance(SKILLS, list):
            raise ValueError("skills.json must contain a JSON array of strings.")
except Exception:
    SKILLS = SKILLS_FALLBACK

# -------- Load spaCy model --------
nlp = spacy.load("en_core_web_sm")

# -------- Extract Text from PDF --------
def extract_text_from_pdf(file_path):
    try:
        text = ""
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text
    except Exception:
        return ""

# -------- Extraction Functions --------
def extract_email(text):
    match = re.search(r'[\w\.-]+@[\w\.-]+', text)
    return match.group(0) if match else None

def extract_phone(text):
    match = re.search(r'\+?\d[\d\s-]{8,}\d', text)
    return match.group(0) if match else None

def extract_skills(text):
    found = []
    for skill in SKILLS:
        if skill.lower() in text.lower():
            found.append(skill)
    return list(set(found)) if found else []

def extract_name(text):
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text
    return "Not found"

EDUCATION_KEYWORDS = ["Bachelor", "Master", "B.Sc", "M.Sc", "PhD", "High School", "University", "College"]

def extract_education(text):
    found = []
    for keyword in EDUCATION_KEYWORDS:
        if keyword.lower() in text.lower():
            found.append(keyword)
    return list(set(found)) if found else []

def extract_experience(text):
    pattern = r"(?:\d{4}\s*[-–]\s*(?:\d{4}|Present))"
    matches = re.findall(pattern, text)
    return matches if matches else []

# -------- Parse Resume --------
def parse_resume(text):
    data = {}
    data["email"] = extract_email(text) or "Not found"
    data["phone"] = extract_phone(text) or "Not found"
    data["skills"] = extract_skills(text)
    data["name"] = extract_name(text)
    data["education"] = extract_education(text)
    data["experience"] = extract_experience(text)
    return data

# -------- Batch Parsing --------
def parse_resumes_in_folder(folder_path):
    results = {}
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(".pdf"):
            file_path = os.path.join(folder_path, filename)
            text = extract_text_from_pdf(file_path)
            results[filename] = parse_resume(text)
    return results

# -------- Main CLI --------
if __name__ == "__main__":
    choice = input("Parse (1) single resume or (2) all resumes in folder? ")

    if choice == "1":
        file_path = input("Enter the resume PDF filename (full path or relative): ").strip()
        text = extract_text_from_pdf(file_path)
        result = parse_resume(text)
        print(result)
        with open("parsed_resume.json", "w") as f:
            json.dump(result, f, indent=4)
        print("Results saved to parsed_resume.json")

    elif choice == "2":
        folder_path = input("Enter folder path containing PDF resumes: ").strip()
        results = parse_resumes_in_folder(folder_path)
        print(results)
        with open("parsed_resumes.json", "w") as f:
            json.dump(results, f, indent=4)
        print("Results saved to parsed_resumes.json")

    else:
        print("Invalid choice.")