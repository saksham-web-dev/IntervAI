import sys
sys.path.insert(0, 'C:/saksham2/IntervAI')
from services.evaluator import evaluate_answer
import logging

# Enable logging
logging.basicConfig(level=logging.WARNING)

# Test various answers that might trigger TF-IDF failure
test_answers = [
    "the and or but",
    "a an the",
    "is are was were",
    "a",
    "the",
    "",
    "   ",
]

for answer in test_answers:
    print(f"\nTesting answer: '{answer}'")
    result = evaluate_answer("What is Python?", answer, keywords=["python"])
    print(f"  similarity: {result['similarity']}")
    print(f"  word_count: {result['word_count']}")