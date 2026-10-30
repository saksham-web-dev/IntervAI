import sys
sys.path.insert(0, 'C:/saksham2/IntervAI')
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Test what happens with stop-word-only answers
test_cases = [
    ("What is Python?", "the and or but"),
    ("What is Python?", "a an the"),
    ("What is Python?", ""),
    ("What is Python?", "python"),
]

for question, answer in test_cases:
    print(f"\nQuestion: '{question}'")
    print(f"Answer: '{answer}'")
    reference_text = question + " python"
    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform([reference_text, answer])
        print(f"  Vocabulary: {vectorizer.vocabulary_}")
        print(f"  Matrix shape: {matrix.shape}")
        similarity = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
        print(f"  Similarity: {similarity}")
    except ValueError as e:
        print(f"  ValueError: {e}")
    except Exception as e:
        print(f"  Other error: {type(e).__name__}: {e}")