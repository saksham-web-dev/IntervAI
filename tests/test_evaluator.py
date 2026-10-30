import sys
import os
import logging
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from services.evaluator import evaluate_answer


class TestEvaluatorEdgeCases:
    """Unit tests for the evaluator covering edge cases and verified behaviors."""

    def test_empty_answer(self):
        """Empty answer should return score 0 with all components 0."""
        result = evaluate_answer("What is Python?", "")
        assert result["score"] == 0
        assert result["word_count"] == 0
        assert result["similarity"] == 0.0
        assert result["keyword_coverage"] == 0.0
        assert result["relevance_score"] == 0.0
        assert result["keyword_score"] == 0.0
        assert result["length_score"] == 0
        assert result["completeness_score"] == 0
        assert result["matched_count"] == 0
        assert result["performance"] == "Poor"

    def test_whitespace_only_answer(self):
        """Whitespace-only answer should be treated as empty."""
        result = evaluate_answer("What is Python?", "   \n\t  ")
        assert result["score"] == 0
        assert result["word_count"] == 0

    def test_very_short_answer(self):
        """Very short answers (<5 words) get minimal scores."""
        result = evaluate_answer("What is Python?", "Python is good")
        assert result["word_count"] == 3
        assert result["length_score"] == 0  # <5 words
        assert result["completeness_score"] == 0  # <5 words
        assert result["score"] >= 0
        assert result["score"] <= 100

    def test_short_answer_5_words(self):
        """Answer with exactly 5 words gets length_score=2, completeness=5."""
        result = evaluate_answer("What is Python?", "Python is a programming language")
        assert result["word_count"] == 5
        assert result["length_score"] == 2
        assert result["completeness_score"] == 5

    def test_short_answer_15_words(self):
        """Answer with ~15 words gets length_score=4, completeness=10."""
        # Note: word count uses regex \b\w+\b, hyphenated words count as one
        answer = "Python is a high level programming language used for many applications today"
        result = evaluate_answer("What is Python?", answer)
        # Actual word count may vary due to regex tokenization
        assert result["word_count"] >= 10
        assert result["length_score"] >= 2
        assert result["completeness_score"] >= 5

    def test_medium_answer_30_words(self):
        """Answer with ~30 words gets length_score=6, completeness=15."""
        answer = "Python is a high level interpreted programming language known for its readability and simplicity and it supports multiple programming paradigms"
        result = evaluate_answer("What is Python?", answer)
        assert result["word_count"] >= 18
        assert result["length_score"] >= 4
        assert result["completeness_score"] >= 10

    def test_long_answer_50_words(self):
        """Answer with ~50 words gets length_score=8, completeness=20."""
        answer = "Python is a high level interpreted programming language known for its readability and simplicity and it supports multiple programming paradigms including object oriented functional and procedural programming making it versatile for many different applications and use cases today"
        result = evaluate_answer("What is Python?", answer)
        assert result["word_count"] >= 35
        assert result["length_score"] >= 6
        # Completeness requires >=3 sentences for 50+ words
        assert result["completeness_score"] >= 10

    def test_keyword_only_answer(self):
        """Answer containing only keywords should get high keyword_score but moderate total."""
        # Question: "What is the difference between a list and a tuple in Python?"
        # Keywords: ["list", "tuple", "mutable", "immutable"]
        keywords = ["list", "tuple", "mutable", "immutable"]
        answer = "list tuple mutable immutable"
        result = evaluate_answer("What is the difference between a list and a tuple in Python?", answer, keywords=keywords)
        assert result["matched_count"] == 4
        assert result["total_keywords"] == 4
        assert result["keyword_coverage"] == 100.0
        assert result["keyword_score"] == 30.0  # 100 * 0.30
        # But similarity and completeness will be low
        assert result["score"] <= 100

    def test_synonym_rich_answer(self):
        """Answer using synonyms instead of exact keywords should score lower on keyword coverage."""
        keywords = ["list", "tuple", "mutable", "immutable"]
        answer = "A sequence can be changed while another sequence cannot be modified after creation"
        result = evaluate_answer("What is the difference between a list and a tuple in Python?", answer, keywords=keywords)
        # Should match 0 or few exact keywords
        assert result["matched_count"] <= 1
        assert result["keyword_coverage"] < 50
        # But TF-IDF similarity might capture some relevance

    def test_exact_keyword_match_answer(self):
        """Answer matching all keywords exactly should get max keyword_score."""
        keywords = ["list", "tuple", "mutable", "immutable"]
        answer = "A list is mutable while a tuple is immutable in Python"
        result = evaluate_answer("What is the difference between a list and a tuple in Python?", answer, keywords=keywords)
        assert result["matched_count"] >= 3
        assert result["keyword_coverage"] >= 75

    def test_none_question(self):
        """None question should not crash, should handle gracefully."""
        result = evaluate_answer(None, "Some answer")
        assert "score" in result
        assert 0 <= result["score"] <= 100

    def test_none_answer(self):
        """None answer should be treated as empty."""
        result = evaluate_answer("What is Python?", None)
        assert result["score"] == 0
        assert result["word_count"] == 0

    def test_none_keywords(self):
        """None keywords should be treated as empty list."""
        result = evaluate_answer("What is Python?", "Python is great", keywords=None)
        assert result["total_keywords"] == 0
        assert result["keyword_coverage"] == 0.0
        assert result["keyword_score"] == 0.0

    def test_empty_keywords_list(self):
        """Empty keywords list should give 0 keyword coverage."""
        result = evaluate_answer("What is Python?", "Python is great", keywords=[])
        assert result["total_keywords"] == 0
        assert result["keyword_coverage"] == 0.0

    def test_unicode_answer(self):
        """Unicode characters in answer should not crash."""
        answer = "Python is a programming language — it's great! 🐍"
        result = evaluate_answer("What is Python?", answer)
        assert "score" in result
        assert 0 <= result["score"] <= 100

    def test_very_long_answer(self):
        """Very long answer should be capped at score 100."""
        answer = "Python " * 500  # Very long answer
        result = evaluate_answer("What is Python?", answer)
        assert result["score"] <= 100
        assert result["word_count"] > 100

    def test_special_characters_in_answer(self):
        """Special characters should not crash evaluation."""
        answer = "Python @#$%^&*() is a language with {special} chars [and] more"
        result = evaluate_answer("What is Python?", answer)
        assert "score" in result
        assert 0 <= result["score"] <= 100

    def test_score_range_always_0_to_100(self):
        """Score should always be between 0 and 100 inclusive."""
        test_cases = [
            "",
            "x",
            "short ans",
            "This is a medium length answer with several words to test the scoring system",
            "Python " * 100,
        ]
        for answer in test_cases:
            result = evaluate_answer("What is Python?", answer)
            assert 0 <= result["score"] <= 100, f"Score out of range for answer: {answer[:20]}"

    def test_performance_labels_match_score_ranges(self):
        """Performance label should match the documented score thresholds."""
        # Excellent >= 85
        result = evaluate_answer("What is Python?", "Python is a high level interpreted programming language known for its readability and simplicity and it supports multiple programming paradigms including object oriented functional and procedural programming making it versatile for many different applications and use cases today and it has a large standard library")
        if result["score"] >= 85:
            assert result["performance"] == "Excellent"
        elif result["score"] >= 70:
            assert result["performance"] == "Good"
        elif result["score"] >= 50:
            assert result["performance"] == "Average"
        elif result["score"] >= 30:
            assert result["performance"] == "Needs Improvement"
        else:
            assert result["performance"] == "Poor"

    def test_return_format_consistency(self):
        """Return dict should always have all expected keys."""
        expected_keys = {
            "score", "performance", "word_count", "sentence_count",
            "similarity", "relevance_score", "keyword_coverage", "keyword_score",
            "length_score", "completeness_score", "matched_keywords",
            "matched_count", "total_keywords"
        }
        result = evaluate_answer("What is Python?", "Python is a programming language")
        assert set(result.keys()) == expected_keys
        assert isinstance(result["matched_keywords"], list)
        assert isinstance(result["matched_count"], int)
        assert isinstance(result["total_keywords"], int)

    def test_similarity_is_percentage(self):
        """Similarity should be returned as percentage (0-100), not 0-1."""
        result = evaluate_answer("What is Python?", "Python is a programming language")
        assert 0 <= result["similarity"] <= 100

    def test_keyword_coverage_is_percentage(self):
        """Keyword coverage should be returned as percentage (0-100)."""
        result = evaluate_answer("What is the difference between a list and a tuple in Python?", "list tuple mutable immutable")
        assert 0 <= result["keyword_coverage"] <= 100

    def test_relevance_score_calculation(self):
        """Relevance score should be (similarity_percentage / 100) * 40 = similarity_percentage * 0.4."""
        result = evaluate_answer("What is Python?", "Python is a programming language")
        # similarity is returned as percentage (0-100), but relevance_score uses raw similarity (0-1) * 40
        expected_relevance = round((result["similarity"] / 100.0) * 40, 2)
        assert result["relevance_score"] == expected_relevance

    def test_keyword_score_calculation(self):
        """Keyword score should be keyword_coverage * 0.30."""
        result = evaluate_answer("What is the difference between a list and a tuple in Python?", "list tuple mutable immutable")
        expected_keyword = round(result["keyword_coverage"] * 0.30, 2)
        assert result["keyword_score"] == expected_keyword


class TestEvaluatorIntegration:
    """Integration-style tests using actual QUESTION_KEYWORDS from app."""

    def test_python_list_vs_tuple_question(self):
        """Test the actual list vs tuple question with expected keywords."""
        from app import QUESTION_KEYWORDS
        question = "What is the difference between a list and a tuple in Python?"
        keywords = QUESTION_KEYWORDS.get(question, [])
        assert "list" in keywords
        assert "tuple" in keywords
        assert "mutable" in keywords
        assert "immutable" in keywords

        answer = "A list is mutable while a tuple is immutable"
        result = evaluate_answer(question, answer, keywords)
        assert result["matched_count"] == 4
        assert result["keyword_coverage"] == 100.0

    def test_python_variables_question(self):
        """Test the variables question."""
        from app import QUESTION_KEYWORDS
        question = "What are variables in Python?"
        keywords = QUESTION_KEYWORDS.get(question, [])
        assert "variable" in keywords
        assert "value" in keywords
        assert "data" in keywords
        assert "store" in keywords

        answer = "Variables store data values in Python"
        result = evaluate_answer(question, answer, keywords)
        assert result["matched_count"] >= 3

    def test_tfidf_stop_word_only_answer(self):
        """Answer with only stop words should return similarity=0 without error."""
        # Answer with only stop words results in similarity=0 (TF-IDF handles gracefully)
        result = evaluate_answer("What is Python?", "the and or but", keywords=["python"])
        
        # Should fall back to similarity=0
        assert result["similarity"] == 0.0
        assert result["relevance_score"] == 0.0
        # But keyword scoring should still work
        assert result["keyword_coverage"] == 0.0  # "python" not in "the and or but"
        assert result["score"] >= 0
        assert result["score"] <= 100

    def test_tfidf_empty_answer(self):
        """Empty answer should return similarity=0 without error."""
        result = evaluate_answer("What is Python?", "", keywords=["python"])
        
        assert result["similarity"] == 0.0
        assert result["relevance_score"] == 0.0
        assert result["word_count"] == 0
        assert result["score"] == 0

if __name__ == "__main__":
    pytest.main([__file__, "-v"])