import re
import PyPDF2
import spacy
import json
import os
# Load spaCy model globally
nlp = spacy.load("en_core_web_sm")


# -------- Extract Text from PDF --------
def extract_text_from_pdf(file_path):
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            if page.extract_text():
                text += page.extract_text() + "\n"
    return text

# -------- Extract Skills --------
SKILLS = [
    "Python", "Java", "C++", "SQL", "Excel",
    "Machine Learning", "Data Analysis",
    "Communication", "Leadership", "Project Management"
]

def extract_skills(text):
    found = []
    for skill in SKILLS:
        if skill.lower() in text.lower():
            found.append(skill)
    return list(set(found))  # remove duplicates

# -------- Extract Education --------
EDUCATION_KEYWORDS = [
    "Bachelor", "Master", "B.Sc", "M.Sc", "PhD", "Diploma", "High School",
    "Associate", "Degree", "University", "College", "School"
]

def extract_education(text):
    education_lines = []
    lines = text.split('\n')
    for line in lines:
        for keyword in EDUCATION_KEYWORDS:
            if keyword.lower() in line.lower():
                education_lines.append(line.strip())
                break
    return list(set(education_lines))

# -------- Extract Experience --------
def extract_experience(text):
    experience_patterns = [
        r'(\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s*\d{4})\s*[-–]\s*(Present|\d{4})',
        r'(\d{4})\s*[-–]\s*(Present|\d{4})'
    ]
    experiences = []
    for pattern in experience_patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            experiences.append(' - '.join(match))
    return list(set(experiences))

# -------- Parse Resume --------
def extract_name(text):
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text
    return None

def parse_resume(text):
    data = {}

    # Emails
    email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    emails = re.findall(email_pattern, text)
    data["emails"] = list(set([e.lower() for e in emails]))

    # Phone numbers
    phone_pattern = r"\+?\d[\d\s\-\(\)]{7,}\d"
    phones = re.findall(phone_pattern, text)
    data["phones"] = list(set([p.strip() for p in phones]))

    # Skills
    data["skills"] = extract_skills(text)

    # Name
    data["name"] = extract_name(text)

    # Education
    data["education"] = extract_education(text)

    # Experience
    data["experience"] = extract_experience(text)

    return data

def parse_resumes_in_folder(folder_path):
    results = {}
    for filename in os.listdir(folder_path):
        if filename.lower().endswith(".pdf"):
            file_path = os.path.join(folder_path, filename)
            text = extract_text_from_pdf(file_path)
            results[filename] = parse_resume(text)
    return results

# -------- Main Function --------
if __name__ == "__main__":
    choice = input("Parse (1) single resume or (2) all resumes in folder? ")

    if choice == "1":
        file_path = "/Users/boluakande/resume_parser/mock_resume.pdf"  # change to your file
        text = extract_text_from_pdf(file_path)
        result = parse_resume(text)
        print(result)
        with open("parsed_resume.json", "w") as f:
            json.dump(result, f, indent=4)
        print("Results saved to parsed_resume.json")

    elif choice == "2":
        folder_path = "/Users/boluakande/resume_parser/resumes"  # folder containing resumes
        results = parse_resumes_in_folder(folder_path)
        print(results)
        with open("parsed_resumes.json", "w") as f:
            json.dump(results, f, indent=4)
        print("Results saved to parsed_resumes.json")

    else:
        print("Invalid choice.")
