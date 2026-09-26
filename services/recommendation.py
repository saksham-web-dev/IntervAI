def generate_recommendations(evaluation):
    recommendations = []

    score = evaluation.get("score", 0)
    relevance = evaluation.get("similarity", 0)
    keyword_coverage = evaluation.get("keyword_coverage", 0)
    word_count = evaluation.get("word_count", 0)
    completeness = evaluation.get("completeness_score", 0)

    if relevance < 50:
        recommendations.append("Stay focused on the exact question being asked.")

    if keyword_coverage < 50:
        recommendations.append("Revise the core concepts and include important technical terms in your answer.")

    if word_count < 30:
        recommendations.append("Give a more detailed answer and include a useful practical example.")

    if completeness < 15:
        recommendations.append("Structure answers as Definition → Explanation → Example → Conclusion.")

    if score >= 85:
        recommendations.append("Maintain this level and practice explaining concepts with real-world examples.")
    elif score >= 70:
        recommendations.append("Focus on improving depth and clarity to make your answers more interview-ready.")
    else:
        recommendations.append("Practice more questions and review the underlying concepts before another interview.")

    return recommendations
