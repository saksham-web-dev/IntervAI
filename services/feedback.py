def generate_feedback(evaluation):
    score = evaluation.get("score", 0)
    relevance = evaluation.get("similarity", 0)
    keyword_coverage = evaluation.get("keyword_coverage", 0)
    word_count = evaluation.get("word_count", 0)
    completeness = evaluation.get("completeness_score", 0)
    performance = evaluation.get("performance", "Unknown")

    details = []

    if score >= 85:
        summary = "Excellent answer. Your response was relevant, detailed and covered important concepts."
    elif score >= 70:
        summary = "Good answer. You demonstrated a solid understanding, with some room to improve depth and clarity."
    elif score >= 50:
        summary = "Average answer. You covered some relevant points, but the response could be more detailed and structured."
    elif score >= 30:
        summary = "Your answer needs improvement. Focus on the question and include clearer technical details."
    else:
        summary = "The answer needs significant improvement. Focus on the core concept and explain it clearly."

    if relevance < 40:
        details.append("Your answer was not closely aligned with the question.")
    elif relevance >= 75:
        details.append("Your answer stayed strongly relevant to the question.")

    if keyword_coverage < 40:
        details.append("Several important concepts were missing from your answer.")
    elif keyword_coverage >= 75:
        details.append("You covered most of the important concepts expected in the answer.")

    if word_count < 15:
        details.append("Your answer was short; add explanation and a practical example.")
    elif word_count >= 50:
        details.append("Your answer contained enough detail to develop the explanation.")

    if completeness < 10:
        details.append("Try Definition → Explanation → Example → Conclusion for a more complete response.")
    elif completeness >= 15:
        details.append("Your answer provided a reasonably complete explanation.")

    return {
        "performance": performance,
        "summary": summary,
        "details": details
    }
