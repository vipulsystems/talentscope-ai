# backend/app/models/resume_match.py
import re
import logging
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


def clean_text(text: str) -> str:
    text = (text or "").lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def match_resume_to_jd(resume_text: str, jd_requirements: list) -> dict:
    """
    Returns:
      - similarity_score: float (0–100)
      - requirements_matched: list of matched skills
    """

    try:
        resume_text = clean_text(resume_text)
        jd_requirements = jd_requirements or []
        jd_text = clean_text(" ".join(jd_requirements))

        if not resume_text or not jd_text:
            return {"similarity_score": 0.0, "requirements_matched": []}

        # ---------- TF-IDF (better than CountVectorizer) ----------
        vectorizer = TfidfVectorizer(stop_words="english")
        vectors = vectorizer.fit_transform([resume_text, jd_text])

        sim = cosine_similarity(vectors[0], vectors[1])[0][0]
        score = round(float(sim) * 100, 2)

        # ---------- Skill Matching ----------
        matched = []

        for skill in jd_requirements:
            skill_clean = clean_text(skill)

            # relaxed matching (substring instead of strict word boundary)
            if skill_clean in resume_text:
                matched.append(skill)

        return {
            "similarity_score": score,
            "requirements_matched": matched
        }

    except Exception as e:
        logger.error(f"Resume matching failed: {e}")

        return {
            "similarity_score": 0.0,
            "requirements_matched": []
        }