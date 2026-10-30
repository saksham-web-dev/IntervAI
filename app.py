from flask import Flask, flash, render_template, request, session, redirect, url_for
import random
import re
import os
import logging
from logging.handlers import RotatingFileHandler

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from services.evaluator import evaluate_answer as evaluate_nlp_answer
from services.feedback import generate_feedback
from services.recommendation import generate_recommendations
from models.database import (
    save_interview,
    save_interview_answer,
    get_all_interviews,
    get_interview_with_answers,
    get_interview_statistics,
    get_user_by_id
)
from routes import register_blueprints
from auth import login_required, get_current_user, init_auth

try:
    from flask_wtf.csrf import CSRFProtect
    csrf = CSRFProtect()
except ImportError:
    csrf = None

app = Flask(__name__)

# ==========================================================
# CONFIGURATION
# ==========================================================

# Secret key - MUST be set via environment variable in production
secret_key = os.environ.get("SECRET_KEY")
if not secret_key:
    if os.environ.get("RENDER") or os.environ.get("PRODUCTION"):
        raise RuntimeError("SECRET_KEY environment variable is required in production")
    secret_key = "dev-only-change-me"
    app.logger.warning("Using default secret key. Set SECRET_KEY in production!")

app.secret_key = secret_key

# Detect production environment
is_production = bool(os.environ.get("RENDER") or os.environ.get("PRODUCTION"))

# Session configuration
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=is_production,  # True in production with HTTPS
    SESSION_COOKIE_SAMESITE='Lax',
    PERMANENT_SESSION_LIFETIME=86400 * 30,  # 30 days
)

# Debug mode - NEVER enable in production
app.debug = not is_production

# CSRF Protection
if csrf:
    csrf.init_app(app)

# Initialize auth module with user loader
init_auth(get_user_by_id)

# Register all routes
register_blueprints(app)


# ==========================================================
# LOGGING CONFIGURATION
# ==========================================================

def setup_logging(app):
    """Configure application logging."""
    log_level = logging.INFO if is_production else logging.DEBUG
    
    # Clear default handlers
    app.logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_format = logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    )
    console_handler.setFormatter(console_format)
    app.logger.addHandler(console_handler)
    
    # File handler for production
    if is_production:
        if not os.path.exists('logs'):
            os.makedirs('logs')
        file_handler = RotatingFileHandler(
            'logs/intervai.log',
            maxBytes=10240,
            backupCount=10
        )
        file_handler.setLevel(logging.INFO)
        file_format = logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        )
        file_handler.setFormatter(file_format)
        app.logger.addHandler(file_handler)
    
    app.logger.setLevel(log_level)
    app.logger.info('IntervAI startup')

setup_logging(app)


# Make current user available in all templates
@app.context_processor
def inject_user():
    return dict(current_user=get_current_user())


# ==========================================================
# ERROR HANDLERS
# ==========================================================

@app.errorhandler(400)
def bad_request_error(error):
    app.logger.warning(f'Bad Request: {error}')
    return render_template('errors/400.html'), 400


@app.errorhandler(401)
def unauthorized_error(error):
    app.logger.warning(f'Unauthorized: {error}')
    return render_template('errors/401.html'), 401


@app.errorhandler(403)
def forbidden_error(error):
    app.logger.warning(f'Forbidden: {error}')
    return render_template('errors/403.html'), 403


@app.errorhandler(404)
def not_found_error(error):
    app.logger.info(f'Not Found: {request.url}')
    return render_template('errors/404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    app.logger.error(f'Server Error: {error}', exc_info=True)
    return render_template('errors/500.html'), 500


@app.errorhandler(Exception)
def handle_exception(error):
    """Catch-all for unhandled exceptions."""
    app.logger.exception(f'Unhandled Exception: {error}')
    if is_production:
        return render_template('errors/500.html'), 500
    raise


# ==========================================================
# QUESTION BANK
# ==========================================================

QUESTIONS = {

    # ======================================================
    # PYTHON DEVELOPER
    # ======================================================

    "python-developer": {

        "technical": {

            "easy": [
                "What is Python and what are its main features?",
                "What is the difference between a list and a tuple in Python?",
                "What are variables in Python?",
            ],

            "medium": [
                "Explain the difference between == and is in Python.",
                "What are Python decorators and why are they used?",
                "Explain exception handling in Python.",
            ],

            "hard": [
                "Explain Python memory management and garbage collection.",
                "What are generators in Python and how are they different from normal functions?",
                "Explain the concept of multithreading and multiprocessing in Python.",
            ]
        },

        "hr": {

            "easy": [
                "Tell me about yourself.",
                "Why do you want to become a Python Developer?",
                "What are your strengths?",
            ],

            "medium": [
                "Tell me about a challenging project you worked on.",
                "How do you handle deadlines?",
                "How do you deal with mistakes in your work?",
            ],

            "hard": [
                "Why should we hire you for this position?",
                "Where do you see yourself in the next five years?",
                "How would you handle disagreement with a team member?",
            ]
        }
    },


    # ======================================================
    # WEB DEVELOPER
    # ======================================================

    "web-developer": {

        "technical": {

            "easy": [
                "What is HTML?",
                "What is CSS used for?",
                "What is JavaScript?",
            ],

            "medium": [
                "What is the difference between frontend and backend development?",
                "Explain how an HTTP request works.",
                "What is responsive web design?",
            ],

            "hard": [
                "Explain REST APIs and their main principles.",
                "How would you improve the performance of a web application?",
                "Explain authentication and authorization in a web application.",
            ]
        },

        "hr": {

            "easy": [
                "Tell me about yourself.",
                "Why do you want to become a Web Developer?",
                "What are your strengths?",
            ],

            "medium": [
                "Tell me about a web project you have worked on.",
                "How do you handle tight deadlines?",
                "How do you learn new web technologies?",
            ],

            "hard": [
                "Why should we hire you?",
                "How would you handle a disagreement with a designer?",
                "Where do you see yourself in five years?",
            ]
        }
    },


    # ======================================================
    # DATA ANALYST
    # ======================================================

    "data-analyst": {

        "technical": {

            "easy": [
                "What is data analysis?",
                "What is a dataset?",
                "What is the difference between data and information?",
            ],

            "medium": [
                "What is Pandas used for in Python?",
                "Explain the difference between mean, median and mode.",
                "What is data visualization and why is it useful?",
            ],

            "hard": [
                "How would you handle missing values in a dataset?",
                "Explain the difference between correlation and causation.",
                "How would you identify outliers in a dataset?",
            ]
        },

        "hr": {

            "easy": [
                "Tell me about yourself.",
                "Why do you want to become a Data Analyst?",
                "What are your strengths?",
            ],

            "medium": [
                "Tell me about a project where you worked with data.",
                "How do you explain technical results to non-technical people?",
                "How do you handle large amounts of information?",
            ],

            "hard": [
                "Why should we hire you?",
                "How would you handle conflicting data from two sources?",
                "Where do you see yourself in five years?",
            ]
        }
    },


    # ======================================================
    # MACHINE LEARNING
    # ======================================================

    "machine-learning": {

        "technical": {

            "easy": [
                "What is Machine Learning?",
                "What is the difference between AI and Machine Learning?",
                "What is a training dataset?",
            ],

            "medium": [
                "What is supervised learning?",
                "What is overfitting?",
                "What is the difference between classification and regression?",
            ],

            "hard": [
                "Explain the bias-variance tradeoff.",
                "How can you handle an imbalanced dataset?",
                "Explain cross-validation and why it is used.",
            ]
        },

        "hr": {

            "easy": [
                "Tell me about yourself.",
                "Why are you interested in Machine Learning?",
                "What are your strengths?",
            ],

            "medium": [
                "Tell me about an AI or Machine Learning project you worked on.",
                "How do you keep yourself updated with AI technologies?",
                "How do you approach a difficult technical problem?",
            ],

            "hard": [
                "Why should we hire you?",
                "How would you explain an ML model to a non-technical person?",
                "Where do you see yourself in five years?",
            ]
        }
    },


    # ======================================================
    # SOFTWARE DEVELOPER
    # ======================================================

    "software-developer": {

        "technical": {

            "easy": [
                "What is a programming language?",
                "What is an algorithm?",
                "What is a database?",
            ],

            "medium": [
                "What is Object-Oriented Programming?",
                "Explain the software development life cycle.",
                "What is version control and why is Git used?",
            ],

            "hard": [
                "Explain the difference between scalability and performance.",
                "How would you design a system that handles millions of users?",
                "What are design patterns and why are they useful?",
            ]
        },

        "hr": {

            "easy": [
                "Tell me about yourself.",
                "Why do you want to become a Software Developer?",
                "What are your strengths?",
            ],

            "medium": [
                "Tell me about a software project you worked on.",
                "How do you handle debugging a difficult problem?",
                "How do you work in a team?",
            ],

            "hard": [
                "Why should we hire you?",
                "How would you handle a conflict with another developer?",
                "Where do you see yourself in five years?",
            ]
        }
    }
}


# ==========================================================
# QUESTION KEYWORDS
# ==========================================================

QUESTION_KEYWORDS = {

    # ------------------------------------------------------
    # PYTHON
    # ------------------------------------------------------

    "What is Python and what are its main features?":
        [
            "python",
            "programming",
            "language",
            "interpreted",
            "readable"
        ],

    "What is the difference between a list and a tuple in Python?":
        [
            "list",
            "tuple",
            "mutable",
            "immutable"
        ],

    "What are variables in Python?":
        [
            "variable",
            "value",
            "data",
            "store"
        ],

    "Explain the difference between == and is in Python.":
        [
            "value",
            "identity",
            "object",
            "comparison"
        ],

    "What are Python decorators and why are they used?":
        [
            "decorator",
            "function",
            "wrapper",
            "modify"
        ],

    "Explain exception handling in Python.":
        [
            "exception",
            "try",
            "except",
            "error",
            "handling"
        ],

    "Explain Python memory management and garbage collection.":
        [
            "memory",
            "garbage",
            "collection",
            "object",
            "allocation"
        ],

    "What are generators in Python and how are they different from normal functions?":
        [
            "generator",
            "yield",
            "iterator",
            "memory"
        ],

    "Explain the concept of multithreading and multiprocessing in Python.":
        [
            "thread",
            "process",
            "multithreading",
            "multiprocessing",
            "parallel"
        ],


    # ------------------------------------------------------
    # WEB DEVELOPMENT
    # ------------------------------------------------------

    "What is HTML?":
        [
            "html",
            "markup",
            "structure",
            "web",
            "page"
        ],

    "What is CSS used for?":
        [
            "css",
            "style",
            "design",
            "layout",
            "web"
        ],

    "What is JavaScript?":
        [
            "javascript",
            "programming",
            "language",
            "web",
            "interactive"
        ],

    "What is the difference between frontend and backend development?":
        [
            "frontend",
            "backend",
            "client",
            "server"
        ],

    "Explain how an HTTP request works.":
        [
            "http",
            "request",
            "response",
            "server",
            "client"
        ],

    "What is responsive web design?":
        [
            "responsive",
            "design",
            "screen",
            "mobile",
            "layout"
        ],

    "Explain REST APIs and their main principles.":
        [
            "rest",
            "api",
            "http",
            "request",
            "response",
            "stateless"
        ],

    "How would you improve the performance of a web application?":
        [
            "performance",
            "caching",
            "optimization",
            "database",
            "loading"
        ],

    "Explain authentication and authorization in a web application.":
        [
            "authentication",
            "authorization",
            "identity",
            "access",
            "security"
        ],


    # ------------------------------------------------------
    # DATA ANALYSIS
    # ------------------------------------------------------

    "What is data analysis?":
        [
            "data",
            "analysis",
            "information",
            "insights"
        ],

    "What is a dataset?":
        [
            "dataset",
            "data",
            "records",
            "values"
        ],

    "What is the difference between data and information?":
        [
            "data",
            "information",
            "processed",
            "meaning"
        ],

    "What is Pandas used for in Python?":
        [
            "pandas",
            "data",
            "dataframe",
            "analysis",
            "python"
        ],

    "Explain the difference between mean, median and mode.":
        [
            "mean",
            "median",
            "mode",
            "average",
            "data"
        ],

    "What is data visualization and why is it useful?":
        [
            "visualization",
            "data",
            "chart",
            "graph",
            "insight"
        ],

    "How would you handle missing values in a dataset?":
        [
            "missing",
            "values",
            "dataset",
            "remove",
            "imputation"
        ],

    "Explain the difference between correlation and causation.":
        [
            "correlation",
            "causation",
            "relationship",
            "cause"
        ],

    "How would you identify outliers in a dataset?":
        [
            "outliers",
            "data",
            "boxplot",
            "iqr",
            "values"
        ],


    # ------------------------------------------------------
    # MACHINE LEARNING
    # ------------------------------------------------------

    "What is Machine Learning?":
        [
            "machine",
            "learning",
            "data",
            "model",
            "prediction"
        ],

    "What is the difference between AI and Machine Learning?":
        [
            "ai",
            "artificial",
            "intelligence",
            "machine",
            "learning"
        ],

    "What is a training dataset?":
        [
            "training",
            "dataset",
            "model",
            "learning",
            "data"
        ],

    "What is supervised learning?":
        [
            "supervised",
            "learning",
            "label",
            "data",
            "prediction"
        ],

    "What is overfitting?":
        [
            "overfitting",
            "training",
            "data",
            "generalization",
            "model"
        ],

    "What is the difference between classification and regression?":
        [
            "classification",
            "regression",
            "prediction",
            "class",
            "value"
        ],

    "Explain the bias-variance tradeoff.":
        [
            "bias",
            "variance",
            "model",
            "overfitting",
            "underfitting"
        ],

    "How can you handle an imbalanced dataset?":
        [
            "imbalanced",
            "dataset",
            "oversampling",
            "undersampling",
            "class"
        ],

    "Explain cross-validation and why it is used.":
        [
            "cross",
            "validation",
            "training",
            "testing",
            "model"
        ],


    # ------------------------------------------------------
    # SOFTWARE DEVELOPMENT
    # ------------------------------------------------------

    "What is a programming language?":
        [
            "programming",
            "language",
            "code",
            "computer"
        ],

    "What is an algorithm?":
        [
            "algorithm",
            "steps",
            "problem",
            "solution"
        ],

    "What is a database?":
        [
            "database",
            "data",
            "storage",
            "records"
        ],

    "What is Object-Oriented Programming?":
        [
            "object",
            "oriented",
            "class",
            "inheritance"
        ],

    "Explain the software development life cycle.":
        [
            "software",
            "development",
            "requirements",
            "design",
            "testing"
        ],

    "What is version control and why is Git used?":
        [
            "version",
            "control",
            "git",
            "repository",
            "code"
        ],

    "Explain the difference between scalability and performance.":
        [
            "scalability",
            "performance",
            "users",
            "system",
            "load"
        ],

    "How would you design a system that handles millions of users?":
        [
            "scalability",
            "server",
            "database",
            "load",
            "caching"
        ],

    "What are design patterns and why are they useful?":
        [
            "design",
            "patterns",
            "software",
            "reusable",
            "solution"
        ],


    # ------------------------------------------------------
    # HR QUESTIONS
    # ------------------------------------------------------

    "Tell me about yourself.":
        [
            "experience",
            "skills",
            "education",
            "project",
            "background"
        ],

    "Why do you want to become a Python Developer?":
        [
            "python",
            "programming",
            "development",
            "interest",
            "skills"
        ],

    "Why do you want to become a Web Developer?":
        [
            "web",
            "development",
            "html",
            "css",
            "javascript"
        ],

    "Why do you want to become a Data Analyst?":
        [
            "data",
            "analysis",
            "analytics",
            "insights",
            "skills"
        ],

    "Why are you interested in Machine Learning?":
        [
            "machine",
            "learning",
            "ai",
            "model",
            "interest"
        ],

    "Why do you want to become a Software Developer?":
        [
            "software",
            "development",
            "programming",
            "coding",
            "skills"
        ],

    "What are your strengths?":
        [
            "strength",
            "communication",
            "problem",
            "teamwork",
            "learning"
        ],

    "Tell me about a challenging project you worked on.":
        [
            "project",
            "challenge",
            "problem",
            "solution",
            "result"
        ],

    "How do you handle deadlines?":
        [
            "deadline",
            "planning",
            "priority",
            "time",
            "task"
        ],

    "How do you deal with mistakes in your work?":
        [
            "mistake",
            "learn",
            "correct",
            "improve",
            "feedback"
        ],

    "Why should we hire you for this position?":
        [
            "skills",
            "experience",
            "value",
            "company",
            "contribute"
        ],

    "Why should we hire you?":
        [
            "skills",
            "experience",
            "value",
            "company",
            "contribute"
        ],

    "Where do you see yourself in the next five years?":
        [
            "career",
            "goals",
            "skills",
            "growth",
            "experience"
        ],

    "Where do you see yourself in five years?":
        [
            "career",
            "goals",
            "skills",
            "growth",
            "experience"
        ],

    "How would you handle disagreement with a team member?":
        [
            "communication",
            "discussion",
            "team",
            "solution",
            "respect"
        ],

    "Tell me about a web project you have worked on.":
        [
            "project",
            "web",
            "html",
            "css",
            "javascript"
        ],

    "How do you handle tight deadlines?":
        [
            "deadline",
            "priority",
            "planning",
            "time",
            "task"
        ],

    "How do you learn new web technologies?":
        [
            "learning",
            "documentation",
            "practice",
            "project",
            "technology"
        ],

    "How would you handle a disagreement with a designer?":
        [
            "communication",
            "designer",
            "discussion",
            "team",
            "solution"
        ],

    "Tell me about a project where you worked with data.":
        [
            "project",
            "data",
            "analysis",
            "pandas",
            "insights"
        ],

    "How do you explain technical results to non-technical people?":
        [
            "simple",
            "communication",
            "example",
            "explain",
            "audience"
        ],

    "How do you handle large amounts of information?":
        [
            "organize",
            "data",
            "priority",
            "analysis",
            "information"
        ],

    "How would you handle conflicting data from two sources?":
        [
            "data",
            "source",
            "verify",
            "compare",
            "accuracy"
        ],

    "Tell me about an AI or Machine Learning project you worked on.":
        [
            "project",
            "machine",
            "learning",
            "model",
            "result"
        ],

    "How do you keep yourself updated with AI technologies?":
        [
            "learning",
            "research",
            "articles",
            "courses",
            "technology"
        ],

    "How do you approach a difficult technical problem?":
        [
            "problem",
            "analysis",
            "solution",
            "research",
            "testing"
        ],

    "How would you explain an ML model to a non-technical person?":
        [
            "simple",
            "model",
            "example",
            "explain",
            "prediction"
        ],

    "Tell me about a software project you worked on.":
        [
            "project",
            "software",
            "coding",
            "problem",
            "solution"
        ],

    "How do you handle debugging a difficult problem?":
        [
            "debug",
            "error",
            "problem",
            "testing",
            "solution"
        ],

    "How do you work in a team?":
        [
            "team",
            "communication",
            "collaboration",
            "support",
            "responsibility"
        ],

    "How would you handle a conflict with another developer?":
        [
            "communication",
            "discussion",
            "developer",
            "team",
            "solution"
        ]
}


# ==========================================================
# ANSWER EVALUATION
# ==========================================================

def evaluate_answer(question, answer):
    """
    NLP-based answer evaluation using:
    1. TF-IDF + Cosine Similarity
    2. Keyword coverage
    3. Answer length
    4. Completeness
    """

    answer = answer.strip()
    answer_lower = answer.lower()

    words = re.findall(r"\b\w+\b", answer_lower)
    word_count = len(words)

    keywords = QUESTION_KEYWORDS.get(question, [])

    matched_keywords = [
        keyword for keyword in keywords
        if keyword.lower() in answer_lower
    ]

    if keywords:
        keyword_score = (
            len(matched_keywords) / len(keywords)
        ) * 30
    else:
        keyword_score = 0

    reference_text = question + " " + " ".join(keywords)

    if answer:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        tfidf_matrix = vectorizer.fit_transform([
            reference_text,
            answer
        ])

        similarity = cosine_similarity(
            tfidf_matrix[0:1],
            tfidf_matrix[1:2]
        )[0][0]

        relevance_score = similarity * 40
    else:
        similarity = 0
        relevance_score = 0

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

    sentences = re.split(r"[.!?]+", answer)
    sentences = [s.strip() for s in sentences if s.strip()]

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

    final_score = (
        relevance_score
        + keyword_score
        + length_score
        + completeness_score
    )

    final_score = round(min(final_score, 100))

    return {
        "score": final_score,
        "matched_keywords": matched_keywords,
        "matched_count": len(matched_keywords),
        "total_keywords": len(keywords),
        "word_count": word_count,
        "similarity": round(similarity * 100, 2),
        "relevance_score": round(relevance_score, 2),
        "keyword_score": round(keyword_score, 2),
        "length_score": length_score,
        "completeness_score": completeness_score
    }


def generate_answer_feedback(evaluation):
    score = evaluation.get("score", 0)
    word_count = evaluation.get("word_count", 0)
    similarity = evaluation.get("similarity", 0)
    keyword_coverage = evaluation.get("keyword_coverage", 0)

    strengths = []
    weaknesses = []
    recommendations = []

    if score >= 80:
        strengths.append(
            "Your answer received a strong evaluation score."
        )
    elif score >= 50:
        strengths.append(
            "Your answer demonstrates some relevant understanding."
        )
        weaknesses.append(
            "Some parts of the answer could be more complete."
        )
    else:
        weaknesses.append(
            "Your answer needs more relevant detail and clarity."
        )

    if word_count >= 40:
        strengths.append(
            "You provided a reasonably detailed response."
        )
    elif word_count >= 15:
        weaknesses.append(
            "Your answer could use more supporting detail."
        )
        recommendations.append(
            "Add a brief explanation or example to support your main point."
        )
    else:
        weaknesses.append(
            "Your answer is quite short."
        )
        recommendations.append(
            "Expand your answer with a definition, explanation, and example."
        )

    if keyword_coverage >= 70:
        strengths.append(
            "You covered many of the expected keywords."
        )
    elif keyword_coverage >= 40:
        weaknesses.append(
            "Some expected concepts or keywords were missing."
        )
        recommendations.append(
            "Review the key concepts related to the question and include them naturally."
        )
    else:
        weaknesses.append(
            "Your answer covered relatively few expected keywords."
        )
        recommendations.append(
            "Identify the main concepts the question is testing before answering."
        )

    if similarity >= 70:
        strengths.append(
            "Your response is closely aligned with the question."
        )
    elif similarity < 30:
        weaknesses.append(
            "Your response differs noticeably from the expected content."
        )
        recommendations.append(
            "Keep your answer focused on the specific question being asked."
        )

    if not recommendations:
        recommendations.append(
            "Keep practicing concise, structured answers and use a relevant example."
        )

    return {
        "strengths": " ".join(strengths),
        "weaknesses": " ".join(weaknesses),
        "recommendations": " ".join(recommendations),
        "feedback": (
            f"Score: {score}/100. "
            f"Keyword coverage: {keyword_coverage}%. "
            "Use the notes below to refine your next response."
        )
    }

# ==========================================================
# HOME
# ==========================================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================================
# INTERVIEW SETUP
# ==========================================================

@app.route("/setup")
@login_required
def interview_setup():

    return render_template("setup.html")


# ==========================================================
# START INTERVIEW
# ==========================================================

@app.route("/interview")
@login_required
def interview():

    role = request.args.get("role")

    interview_type = request.args.get("type")

    difficulty = request.args.get("difficulty")


    try:

        number = int(
            request.args.get("questions", 5)
        )

    except ValueError:

        number = 5


    # Make sure number is valid

    if number < 1:

        number = 1

    if number > 5:

        number = 5


    # ------------------------------------------------------
    # GET ROLE QUESTIONS
    # ------------------------------------------------------

    role_questions = QUESTIONS.get(role)


    if not role_questions:

        return "Invalid job role selected."


    selected_questions = []


    # ------------------------------------------------------
    # TECHNICAL INTERVIEW
    # ------------------------------------------------------

    if interview_type == "technical":

        selected_questions = (
            role_questions["technical"][difficulty].copy()
        )


    # ------------------------------------------------------
    # HR INTERVIEW
    # ------------------------------------------------------

    elif interview_type == "hr":

        selected_questions = (
            role_questions["hr"][difficulty].copy()
        )


    # ------------------------------------------------------
    # MIXED INTERVIEW
    # ------------------------------------------------------

    elif interview_type == "mixed":

        technical = (
            role_questions["technical"][difficulty].copy()
        )

        hr = (
            role_questions["hr"][difficulty].copy()
        )


        random.shuffle(technical)

        random.shuffle(hr)


        # Take questions from both categories

        selected_questions = (
            technical[:3] + hr[:2]
        )


    else:

        return "Invalid interview type."


    # ------------------------------------------------------
    # RANDOMIZE QUESTIONS
    # ------------------------------------------------------

    random.shuffle(selected_questions)


    # Limit according to selected number

    selected_questions = selected_questions[:number]


    # Safety check

    if not selected_questions:

        return "No questions available for this selection."


    # ------------------------------------------------------
    # SAVE INTERVIEW IN SESSION
    # ------------------------------------------------------

    session["questions"] = selected_questions

    session["answers"] = []

    session["current_question"] = 0

    session["role"] = role

    session["interview_type"] = interview_type

    session["difficulty"] = difficulty


    # ------------------------------------------------------
    # SHOW FIRST QUESTION
    # ------------------------------------------------------

    return render_template(

        "interview.html",

        question=selected_questions[0],

        question_number=1,

        total=len(selected_questions)

    )


# ==========================================================
# INTERVIEW QUESTION (GET)
# ==========================================================

@app.route("/interview/question")
@login_required
def interview_question():

    if "questions" not in session or "answers" not in session:
        return redirect(url_for("interview_setup"))

    questions = session["questions"]
    current = session.get("current_question", 0)

    if current >= len(questions):
        return redirect(url_for("completed"))

    return render_template(
        "interview.html",
        question=questions[current],
        question_number=current + 1,
        total=len(questions)
    )


# ==========================================================
# SUBMIT ANSWER
# ==========================================================

@app.route("/submit_answer", methods=["POST"])
@login_required
def submit_answer():

    answer = request.form.get("answer", "").strip()

    if not answer:
        flash(
            "Please enter an answer before continuing.",
            "warning"
        )
        return redirect(url_for("interview_question"))

    if "answers" not in session or "questions" not in session:
        return "Interview session expired."

    session["answers"].append(answer)

    current = session.get("current_question", 0)
    questions = session["questions"]

    current += 1
    session["current_question"] = current

    if current < len(questions):
        return redirect(url_for("interview_question"))

    answers = session["answers"]

    total_questions = len(questions)
    answered_questions = sum(
        1 for item in answers if item.strip()
    )

    evaluations = []
    total_score = 0

    # Evaluate every answer.
    for question, user_answer in zip(questions, answers):

        keywords = QUESTION_KEYWORDS.get(question, [])

        evaluation = evaluate_nlp_answer(
            question,
            user_answer,
            keywords
        )

        evaluation["question"] = question
        evaluation["answer"] = user_answer

        matched = evaluation.get("matched_count", 0)
        total = evaluation.get("total_keywords", 0)

        evaluation["keyword_coverage"] = (
            round((matched / total) * 100, 2)
            if total else 0
        )

        # Convert similarity to percentage if service returns 0–1.
        similarity = evaluation.get("similarity", 0)
        if 0 <= similarity <= 1:
            similarity = similarity * 100

        evaluation["similarity"] = round(similarity, 2)

        feedback_data = generate_answer_feedback(evaluation)
        evaluation.update(feedback_data)

        evaluations.append(evaluation)
        total_score += evaluation.get("score", 0)

    # Calculate overall performance.
    if evaluations:

        overall_score = round(
            total_score / len(evaluations)
        )

        average_relevance = sum(
            item.get("similarity", 0)
            for item in evaluations
        ) / len(evaluations)

        average_keyword_coverage = sum(
            item.get("keyword_coverage", 0)
            for item in evaluations
        ) / len(evaluations)

        average_word_count = sum(
            item.get("word_count", 0)
            for item in evaluations
        ) / len(evaluations)

        average_completeness = sum(
            item.get("completeness_score", 0)
            for item in evaluations
        ) / len(evaluations)

        if overall_score >= 85:
            performance = "Excellent"
        elif overall_score >= 70:
            performance = "Good"
        elif overall_score >= 50:
            performance = "Average"
        elif overall_score >= 30:
            performance = "Needs Improvement"
        else:
            performance = "Poor"

        overall_evaluation = {
            "score": overall_score,
            "performance": performance,
            "similarity": round(average_relevance, 2),
            "keyword_coverage": round(
                average_keyword_coverage, 2
            ),
            "word_count": round(average_word_count, 1),
            "completeness_score": round(
                average_completeness, 2
            )
        }

    else:
        overall_score = 0

        overall_evaluation = {
            "score": 0,
            "performance": "No Evaluation",
            "similarity": 0,
            "keyword_coverage": 0,
            "word_count": 0,
            "completeness_score": 0
        }

    # Overall feedback and recommendations.
    feedback_result = generate_feedback(overall_evaluation)
    recommendations = generate_recommendations(
        overall_evaluation
    )

    # Strengths and weaknesses.
    strengths = []
    weaknesses = []

    if answered_questions == total_questions and total_questions > 0:
        strengths.append(
            "You attempted all interview questions."
        )

    if overall_evaluation["similarity"] >= 70:
        strengths.append(
            "Your answers stayed closely related to the questions."
        )

    if overall_evaluation["keyword_coverage"] >= 70:
        strengths.append(
            "You covered many of the important concepts expected in the answers."
        )

    if overall_evaluation["completeness_score"] >= 15:
        strengths.append(
            "Your answers contained enough detail to explain the topics clearly."
        )

    if not strengths:
        strengths.append(
            "You completed the interview and received measurable feedback for further practice."
        )

    if overall_evaluation["similarity"] < 50:
        weaknesses.append(
            "Improve relevance by answering the exact question before adding extra details."
        )

    if overall_evaluation["keyword_coverage"] < 50:
        weaknesses.append(
            "Include more important concepts and technical terms in your answers."
        )

    if overall_evaluation["completeness_score"] < 10:
        weaknesses.append(
            "Give more complete explanations with a clear example where appropriate."
        )

    if overall_evaluation["word_count"] < 30:
        weaknesses.append(
            "Your answers were relatively short; add useful explanation instead of one-line responses."
        )

    if not weaknesses:
        weaknesses.append(
            "No major weakness was detected by the current evaluation metrics."
        )

    # Save completed interview.
    interview_id = save_interview(
        role=session.get("role", "Unknown"),
        interview_type=session.get(
            "interview_type", "Unknown"
        ),
        difficulty=session.get("difficulty", "Unknown"),
        total_questions=total_questions,
        answered_questions=answered_questions,
        score=overall_score,
        performance=overall_evaluation.get(
            "performance", "Unknown"
        ),
        user_id=session.get("user_id")
    )

    # Save each question's answer and evaluation.
    for index, item in enumerate(evaluations, start=1):

        save_interview_answer(
            interview_id=interview_id,
            question_number=index,
            question=item.get("question", ""),
            answer=item.get("answer", ""),
            score=item.get("score", 0),
            performance=overall_evaluation.get(
                "performance", ""
            ),
            feedback=item.get("feedback", ""),
            strengths=item.get("strengths", ""),
            weaknesses=item.get("weaknesses", ""),
            recommendations=item.get(
                "recommendations", ""
            ),
            word_count=item.get("word_count", 0),
            similarity=item.get("similarity", 0),
            keyword_coverage=item.get(
                "keyword_coverage", 0
            )
        )

    # Store result in session.
    session["interview_result"] = {
        "total": total_questions,
        "answered": answered_questions,
        "score": overall_score,
        "feedback": feedback_result.get("summary", ""),
        "strengths": strengths,
        "weaknesses": weaknesses,
        "overall_evaluation": overall_evaluation,
        "feedback_result": feedback_result,
        "recommendations": recommendations,
        "evaluations": evaluations
    }

    return redirect(url_for("completed"))


# ==========================================================
# COMPLETED / RESULT PAGE
# ==========================================================

@app.route("/completed")
def completed():

    result = session.get("interview_result")

    if not result:
        return redirect(url_for("interview_setup"))

    return render_template(
        "completed.html",
        total=result["total"],
        answered=result["answered"],
        score=result["score"],
        feedback=result["feedback"],
        strengths=result["strengths"],
        weaknesses=result["weaknesses"],
        overall_evaluation=result["overall_evaluation"],
        feedback_result=result["feedback_result"],
        recommendations=result["recommendations"],
        evaluations=result["evaluations"]
    )


# ==========================================================
# RUN APPLICATION
# ==========================================================

if __name__ == "__main__":
    app.run(debug=True)