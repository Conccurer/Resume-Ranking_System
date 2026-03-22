import re
import string

# Common resume / JD noise words
NOISE_WORDS = [
    "curriculum vitae", "cv", "resume", "page", "contact",
    "email", "phone", "address", "linkedin", "github"
]

def clean_text(text: str) -> str:
    """
    General text cleaner for resumes and job descriptions
    """
    if not text:
        return ""

    text = text.lower()

    # Remove URLs
    text = re.sub(r"http\S+|www\S+", " ", text)

    # Remove emails
    text = re.sub(r"\S+@\S+", " ", text)

    # Remove numbers
    text = re.sub(r"\d+", " ", text)

    # Remove punctuation
    text = text.translate(str.maketrans("", "", string.punctuation))

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text)

    # Remove noise words
    for w in NOISE_WORDS:
        text = text.replace(w, " ")

    return text.strip()


def clean_resume(text: str) -> str:
    """
    Resume specific cleaning
    """
    text = clean_text(text)

    # Remove common resume section headers
    headers = [
        "education", "experience", "projects", "skills",
        "certifications", "summary", "objective", "profile"
    ]

    for h in headers:
        text = text.replace(h, " ")

    text = re.sub(r"\s+", " ", text)
    return text.strip()


def clean_job_description(text: str) -> str:
    """
    JD specific cleaning
    """
    text = clean_text(text)

    headers = [
        "requirements", "responsibilities", "qualifications",
        "about the job", "about us", "preferred"
    ]

    for h in headers:
        text = text.replace(h, " ")

    text = re.sub(r"\s+", " ", text)
    return text.strip()
