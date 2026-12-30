import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Skill name -> words that count as that skill
SKILLS = {
    "Python": ["python"], "SQL": ["sql", "mysql", "postgresql"],
    "Git": ["git", "github"], "NumPy": ["numpy"], "Pandas": ["pandas"],
    "Matplotlib": ["matplotlib"], "Scikit-learn": ["scikit-learn", "sklearn"],
    "Machine learning": ["machine learning", "ml"],
    "Deep learning": ["deep learning", "neural network", "neural networks"],
    "TensorFlow": ["tensorflow", "keras"], "PyTorch": ["pytorch"],
    "NLP": ["nlp", "natural language processing"],
    "Computer vision": ["computer vision", "opencv"],
    "Generative AI": ["generative ai", "genai", "llm", "llms"],
    "Statistics": ["statistics", "probability"],
    "Data structures": ["data structures", "dsa"],
    "Flask or FastAPI": ["flask", "fastapi"], "Streamlit": ["streamlit"],
    "Docker": ["docker"], "Cloud": ["aws", "azure", "gcp"],
}


def find_skills(text):
    text = " ".join(text.lower().split())
    return {
        name for name, words in SKILLS.items()
        if any(re.search(rf"(?<![a-z0-9]){re.escape(w)}(?![a-z0-9])", text) for w in words)
    }


def analyze(resume, job):
    have, need = find_skills(resume), find_skills(job)
    tfidf = TfidfVectorizer(stop_words="english").fit_transform([resume, job])
    return {
        "matched": sorted(need & have),
        "missing": sorted(need - have),
        "coverage": len(need & have) / len(need) if need else None,
        "similarity": float(cosine_similarity(tfidf[0], tfidf[1])[0][0]),
    }


def rank_by_mentions(skills, job):
    """Most-mentioned skills in the description come first."""
    text = job.lower()

    def mentions(name):
        return sum(
            len(re.findall(rf"(?<![a-z0-9]){re.escape(w)}(?![a-z0-9])", text))
            for w in SKILLS[name]
        )

    return sorted(skills, key=mentions, reverse=True)


# Small project to learn each skill
PRACTICE = {
    "Python": "Build a command-line expense tracker.",
    "SQL": "Store your project data in SQLite and write queries with JOIN and GROUP BY.",
    "Git": "Put a project on GitHub and commit after each change.",
    "Deep learning": "Train a digit classifier on MNIST.",
    "TensorFlow": "Train a digit classifier with Keras.",
    "PyTorch": "Follow the official beginner tutorial, then change the model.",
    "NLP": "Build a spam message detector.",
    "Computer vision": "Classify photos of 5 everyday products.",
    "Generative AI": "Build a small question-answering app with an LLM API.",
    "Flask or FastAPI": "Serve your placement model through an API.",
    "Docker": "Put your Streamlit app in a container.",
}
