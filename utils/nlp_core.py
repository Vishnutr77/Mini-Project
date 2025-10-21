# utils/nlp_core.py
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pdfplumber
import docx
import io
import re

# Load the small English model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Downloading spaCy model. Run 'python -m spacy download en_core_web_sm'")
    exit()

def extract_text_from_file(file_stream, filename):
    """Extracts text from PDF or DOCX file streams."""
    text = ""
    filename = filename.lower()
    
    try:
        if filename.endswith('.pdf'):
            with pdfplumber.open(file_stream) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() if page.extract_text() else ""
        elif filename.endswith('.docx'):
            # docx requires a file path, so we use the in-memory stream directly
            document = docx.Document(file_stream)
            text = "\n".join([paragraph.text for paragraph in document.paragraphs])
        
    except Exception as e:
        print(f"Error during text extraction: {e}")
        text = ""

    # Basic cleaning
    text = text.lower()
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def extract_skills(text):
    """A basic function to extract a list of skills from text using spaCy and simple tagging."""
    
    # NOTE: In a real project, this list would be huge and category-specific.
    # We use a small, generic list for demonstration.
    SKILLS_LIST = [
        "python", "flask", "django", "sql", "javascript", "react", "html", "css",
        "nlp", "machine learning", "tensorflow", "pytorch", "aws", "docker", 
        "git", "communication", "leadership", "teamwork", "data analysis"
    ]
    
    found_skills = set()
    doc = nlp(text.lower())
    
    # Check for exact matches and bigrams
    for skill in SKILLS_LIST:
        if skill in text:
            found_skills.add(skill)
    
    # Basic Named Entity Recognition (NER) for high-level entities
    for ent in doc.ents:
        if ent.label_ in ["ORG", "GPE"] and len(ent.text.split()) > 1:
            pass # We ignore orgs/locations for simplicity
    
    return list(found_skills)

def calculate_match_score(resume_text, job_description):
    """Calculates cosine similarity between resume and JD using TF-IDF."""
    
    # Step 1: Combine the documents
    documents = [resume_text, job_description]
    
    # Step 2: Initialize and fit TF-IDF Vectorizer
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(documents)
    
    # Step 3: Calculate Cosine Similarity
    # We only care about the similarity between the two documents (index 0 and 1)
    similarity_matrix = cosine_similarity(tfidf_matrix[0], tfidf_matrix[1])
    
    # The result is a 1x1 array, extract the value
    match_score = similarity_matrix[0][0]
    
    # Convert to percentage
    return round(match_score * 100, 2)