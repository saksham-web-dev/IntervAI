import re
import logging

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


def evaluate_answer(question, answer, keywords=None):
    """Evaluate an interview answer with classical NLP metrics."""
    question = (question or "").strip()
    answer = (answer or "").strip()
    keywords = keywords or []
    answer_lower = answer.lower()

    words = re.findall(r"\b\w+\b", answer_lower)
    word_count = len(words)

    sentences = [
        s.strip() for s in re.split(r"[.!?]+", answer) if s.strip()
    ]

    matched_keywords = [
        keyword for keyword in keywords
        if keyword.lower() in answer_lower
    ]

    keyword_coverage = (
        (len(matched_keywords) / len(keywords)) * 100
        if keywords else 0
    )

    similarity = 0.0
    if question and answer:
        reference_text = question + " " + " ".join(keywords)
        try:
            vectorizer = TfidfVectorizer(
                stop_words="english",
                ngram_range=(1, 2)
            )
            matrix = vectorizer.fit_transform([reference_text, answer])
            similarity = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
        except ValueError as e:
            # TF-IDF can fail on very short answers or answers with only stop words
            logger.warning(
                "TF-IDF evaluation failed for question=%r answer=%r keywords=%r: %s",
                question[:50], answer[:50], keywords, e
            )
            similarity = 0.0

    if word_count >= 80:
        length_score = 10
    elif word_count >= 50:
        length_score = 8
    elif word_count >= 30:
        length_score = 6
    elif word_count >= 15:
        length_score = 4
    elif word_count >= 5:
        length_score = 2
    else:
        length_score = 0

    if word_count >= 50 and len(sentences) >= 3:
        completeness_score = 20
    elif word_count >= 30 and len(sentences) >= 2:
        completeness_score = 15
    elif word_count >= 15:
        completeness_score = 10
    elif word_count >= 5:
        completeness_score = 5
    else:
        completeness_score = 0

    relevance_score = similarity * 40
    keyword_score = keyword_coverage * 0.30

    final_score = round(max(0, min(
        relevance_score + keyword_score + length_score + completeness_score,
        100
    )))

    if final_score >= 85:
        performance = "Excellent"
    elif final_score >= 70:
        performance = "Good"
    elif final_score >= 50:
        performance = "Average"
    elif final_score >= 30:
        performance = "Needs Improvement"
    else:
        performance = "Poor"

    return {
        "score": final_score,
        "performance": performance,
        "word_count": word_count,
        "sentence_count": len(sentences),
        "similarity": round(similarity * 100, 2),
        "relevance_score": round(relevance_score, 2),
        "keyword_coverage": round(keyword_coverage, 2),
        "keyword_score": round(keyword_score, 2),
        "length_score": length_score,
        "completeness_score": completeness_score,
        "matched_keywords": matched_keywords,
        "matched_count": len(matched_keywords),
        "total_keywords": len(keywords)
    }
