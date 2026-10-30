from flask import Blueprint, render_template, session, redirect, url_for, flash
from auth import login_required

from models.database import (
    get_all_interviews,
    get_interview_statistics,
    get_interview_with_answers
)


dashboard_bp = Blueprint(
    "dashboard_bp",
    __name__,
    url_prefix=""
)


# =========================================================
# DASHBOARD
# =========================================================

@dashboard_bp.route("/dashboard")
@login_required
def dashboard():

    user_id = session.get("user_id")
    interviews = get_all_interviews(user_id)
    statistics = get_interview_statistics(user_id)

    total_interviews = int(
        statistics["total_interviews"] or 0
    )

    average_score = round(
        float(statistics["average_score"] or 0),
        1
    )

    best_score = round(
        float(statistics["best_score"] or 0),
        1
    )

    total_questions = int(
        statistics["total_questions"] or 0
    )


    # =====================================================
    # RECENT INTERVIEWS
    # =====================================================

    recent_interviews = []

    for interview in interviews[:10]:

        recent_interviews.append({
            "id": interview["id"],
            "role": interview["role"],
            "interview_type": interview["interview_type"],
            "difficulty": interview["difficulty"],
            "score": round(
                float(interview["score"] or 0),
                1
            ),
            "performance": (
                interview["performance"]
                or "Completed"
            ),
            "answered_questions": (
                interview["answered_questions"]
                or 0
            ),
            "total_questions": (
                interview["total_questions"]
                or 0
            ),
            "date": interview["created_at"]
        })


    # =====================================================
    # PROGRESS DATA
    # =====================================================

    progress_data = []

    # Database returns newest first.
    # Reverse for chronological progress.

    for index, interview in enumerate(
        reversed(interviews),
        start=1
    ):

        progress_data.append({
            "label": f"Interview {index}",
            "score": round(
                float(interview["score"] or 0),
                1
            )
        })


    # =====================================================
    # WEAK AREAS
    # =====================================================

    weak_areas = []

    if total_interviews > 0:

        if average_score < 50:
            weak_areas.append(
                "Overall interview performance needs improvement."
            )

        incomplete_interviews = sum(
            1
            for interview in interviews
            if (
                interview["answered_questions"] or 0
            ) < (
                interview["total_questions"] or 0
            )
        )

        if incomplete_interviews > 0:
            weak_areas.append(
                "Some interview questions were left unanswered."
            )

    if not weak_areas:

        if total_interviews == 0:
            weak_areas.append(
                "Complete your first interview to identify weak areas."
            )
        else:
            weak_areas.append(
                "Continue practicing to identify more specific weak areas."
            )


    # =====================================================
    # RECOMMENDATIONS
    # =====================================================

    recommendations = []

    if total_interviews == 0:

        recommendations = [
            "Complete your first mock interview.",
            "Try both technical and HR interviews.",
            "Practice regularly to build consistency."
        ]

    else:

        if average_score < 50:

            recommendations.append(
                "Review the core concepts related to your selected job roles."
            )

        elif average_score < 70:

            recommendations.append(
                "Focus on improving answer depth, relevance and clarity."
            )

        else:

            recommendations.append(
                "Maintain your performance and practice more challenging questions."
            )

        recommendations.append(
            "Use practical examples when explaining technical concepts."
        )

        recommendations.append(
            "Complete multiple interview sessions to track long-term progress."
        )


    # =====================================================
    # RENDER DASHBOARD
    # =====================================================

    return render_template(
        "dashboard.html",

        total_interviews=total_interviews,

        average_score=average_score,

        best_score=best_score,

        total_questions=total_questions,

        recent_interviews=recent_interviews,

        progress_data=progress_data,

        weak_areas=weak_areas,

        recommendations=recommendations
    )


# =========================================================
# INTERVIEW HISTORY
# =========================================================

@dashboard_bp.route("/history")
@login_required
def interview_history():

    user_id = session.get("user_id")
    interviews = get_all_interviews(user_id)

    return render_template(
        "history.html",
        interviews=interviews
    )


# =========================================================
# INTERVIEW DETAIL / REPORT
# =========================================================

@dashboard_bp.route("/history/<int:interview_id>")
@login_required
def interview_detail(interview_id):

    user_id = session.get("user_id")
    interview, answers = get_interview_with_answers(
        interview_id,
        user_id
    )

    if interview is None:
        return render_template(
            "history.html",
            interviews=get_all_interviews(user_id),
            error_message="Interview report not found."
        ), 404

    return render_template(
        "interview_detail.html",
        interview=interview,
        answers=answers
    )