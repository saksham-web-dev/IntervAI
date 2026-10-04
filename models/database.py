import sqlite3
from pathlib import Path


# =========================================================
# DATABASE PATH
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "intervai.db"


# =========================================================
# CONNECTION
# =========================================================

def get_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    # Enable foreign-key support.
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

def init_db():
    connection = get_connection()
    cursor = connection.cursor()

    # -----------------------------------------------------
    # Main interviews table
    # -----------------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS interviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            interview_type TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            total_questions INTEGER NOT NULL,
            answered_questions INTEGER NOT NULL,
            score REAL NOT NULL,
            performance TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # -----------------------------------------------------
    # Individual answers table
    # -----------------------------------------------------

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS interview_answers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            interview_id INTEGER NOT NULL,
            question_number INTEGER NOT NULL,
            question TEXT NOT NULL,
            answer TEXT,
            score REAL DEFAULT 0,
            performance TEXT,
            feedback TEXT,
            strengths TEXT,
            weaknesses TEXT,
            recommendations TEXT,
            word_count INTEGER DEFAULT 0,
            similarity REAL DEFAULT 0,
            keyword_coverage REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (interview_id)
                REFERENCES interviews(id)
                ON DELETE CASCADE
        )
        """
    )

    connection.commit()
    connection.close()


# =========================================================
# SAVE INTERVIEW
# =========================================================

def save_interview(
    role,
    interview_type,
    difficulty,
    total_questions,
    answered_questions,
    score,
    performance
):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO interviews (
                role,
                interview_type,
                difficulty,
                total_questions,
                answered_questions,
                score,
                performance
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                role,
                interview_type,
                difficulty,
                total_questions,
                answered_questions,
                score,
                performance
            )
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


# =========================================================
# SAVE INDIVIDUAL ANSWER
# =========================================================

def save_interview_answer(
    interview_id,
    question_number,
    question,
    answer,
    score,
    performance,
    feedback,
    strengths,
    weaknesses,
    recommendations,
    word_count=0,
    similarity=0,
    keyword_coverage=0
):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO interview_answers (
                interview_id,
                question_number,
                question,
                answer,
                score,
                performance,
                feedback,
                strengths,
                weaknesses,
                recommendations,
                word_count,
                similarity,
                keyword_coverage
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                interview_id,
                question_number,
                question,
                answer,
                score,
                performance,
                feedback,
                strengths,
                weaknesses,
                recommendations,
                word_count,
                similarity,
                keyword_coverage
            )
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


# =========================================================
# GET ALL INTERVIEWS
# =========================================================

def get_all_interviews():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                i.*,

                COALESCE(
                    (
                        SELECT COUNT(*)
                        FROM interview_answers a
                        WHERE a.interview_id = i.id
                    ),
                    0
                ) AS answer_records

            FROM interviews i

            ORDER BY
                datetime(i.created_at) DESC,
                i.id DESC
            """
        )

        return cursor.fetchall()

    finally:
        connection.close()


# =========================================================
# GET SINGLE INTERVIEW
# =========================================================

def get_interview_by_id(interview_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT *
            FROM interviews
            WHERE id = ?
            """,
            (interview_id,)
        )

        return cursor.fetchone()

    finally:
        connection.close()


# =========================================================
# GET ANSWERS FOR INTERVIEW
# =========================================================

def get_interview_answers(interview_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT *
            FROM interview_answers
            WHERE interview_id = ?
            ORDER BY question_number ASC, id ASC
            """,
            (interview_id,)
        )

        return cursor.fetchall()

    finally:
        connection.close()


# =========================================================
# GET INTERVIEW + ANSWERS
# =========================================================

def get_interview_with_answers(interview_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT *
            FROM interviews
            WHERE id = ?
            """,
            (interview_id,)
        )

        interview = cursor.fetchone()

        if interview is None:
            return None, []

        cursor.execute(
            """
            SELECT *
            FROM interview_answers
            WHERE interview_id = ?
            ORDER BY question_number ASC, id ASC
            """,
            (interview_id,)
        )

        answers = cursor.fetchall()

        return interview, answers

    finally:
        connection.close()


# =========================================================
# STATISTICS
# =========================================================

def get_interview_statistics():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                COUNT(*) AS total_interviews,

                COALESCE(
                    AVG(score),
                    0
                ) AS average_score,

                COALESCE(
                    MAX(score),
                    0
                ) AS best_score,

                COALESCE(
                    SUM(answered_questions),
                    0
                ) AS total_questions

            FROM interviews
            """
        )

        return cursor.fetchone()

    finally:
        connection.close()


# =========================================================
# DATABASE LOCATION HELPER
# =========================================================

def get_database_path():
    return DATABASE_PATH


# =========================================================
# INITIALIZE DATABASE
# =========================================================

init_db()