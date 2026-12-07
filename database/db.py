
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "students.db"


# ---------- DATABASE CONNECTION ----------
def get_connection():
    return sqlite3.connect(DB_PATH)


# ---------- CREATE TABLES ----------
def create_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            theme TEXT DEFAULT 'Dark'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_email TEXT NOT NULL,
            topic TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            total_questions INTEGER NOT NULL,
            score INTEGER NOT NULL,
            percentage REAL NOT NULL,
            quiz_mode TEXT,
            completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learning_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_email TEXT NOT NULL,
            started_at TEXT NOT NULL,
            ended_at TEXT
        )
    """)

    # Enrolled courses table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS enrolled_courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_email TEXT NOT NULL,
            course_name TEXT NOT NULL,
            provider TEXT,
            course_url TEXT,
            progress INTEGER DEFAULT 0,
            enrolled_at TEXT NOT NULL,
            UNIQUE(student_email, course_name, provider)
        )
    """)

    conn.commit()
    conn.close()


# ---------- REGISTER STUDENT ----------
def register_student(name, email, password_hash, salt):

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO students
            (name, email, password_hash, salt)
            VALUES (?, ?, ?, ?)
        """, (name, email.lower(), password_hash, salt))

        conn.commit()
        conn.close()

        return True

    except sqlite3.IntegrityError:
        return False


# ---------- GET STUDENT ----------
def get_student(email):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE email = ?",
        (email.lower(),)
    )

    student = cursor.fetchone()
    conn.close()

    return student


# ---------- UPDATE THEME ----------
def update_theme(email, theme):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE students SET theme = ? WHERE email = ?",
        (theme, email.lower())
    )

    conn.commit()
    conn.close()


# ---------- SAVE QUIZ RESULT ----------
def save_quiz_result(
    student_email,
    topic,
    difficulty,
    total_questions,
    score,
    percentage,
    quiz_mode
):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO quiz_history (
            student_email,
            topic,
            difficulty,
            total_questions,
            score,
            percentage,
            quiz_mode
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        student_email.lower(),
        topic,
        difficulty,
        total_questions,
        score,
        percentage,
        quiz_mode
    ))

    conn.commit()
    conn.close()


# ---------- GET STUDENT QUIZ HISTORY ----------
def get_quiz_history(student_email):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM quiz_history
        WHERE student_email = ?
        ORDER BY completed_at DESC
    """, (student_email.lower(),))

    history = cursor.fetchall()
    conn.close()

    return history


# ---------- START LEARNING SESSION ----------
def start_learning_session(student_email):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO learning_sessions
        (student_email, started_at)
        VALUES (?, ?)
    """, (
        student_email.lower(),
        datetime.now().isoformat()
    ))

    session_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return session_id


# ---------- END LEARNING SESSION ----------
def end_learning_session(session_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE learning_sessions
        SET ended_at = ?
        WHERE id = ? AND ended_at IS NULL
    """, (
        datetime.now().isoformat(),
        session_id
    ))

    conn.commit()
    conn.close()


# ---------- GET LEARNING HOURS ----------
def get_learning_hours(student_email):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT started_at, ended_at
        FROM learning_sessions
        WHERE student_email = ?
        AND ended_at IS NOT NULL
    """, (student_email.lower(),))

    sessions = cursor.fetchall()
    conn.close()

    total_minutes = 0

    for started_at, ended_at in sessions:

        try:
            start = datetime.fromisoformat(started_at)
            end = datetime.fromisoformat(ended_at)

            duration = (end - start).total_seconds() / 60

            total_minutes += max(0, duration)

        except (ValueError, TypeError):
            continue

    return round(total_minutes / 60, 2)


# ---------- ENROLL IN COURSE ----------
def enroll_course(student_email, course_name, provider="", course_url=""):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO enrolled_courses (
                student_email,
                course_name,
                provider,
                course_url,
                progress,
                enrolled_at
            )
            VALUES (?, ?, ?, ?, 0, ?)
        """, (
            student_email.lower(),
            course_name.strip(),
            provider.strip(),
            course_url.strip(),
            datetime.now().isoformat()
        ))

        conn.commit()
        success = cursor.rowcount > 0

    except sqlite3.IntegrityError:
        success = False

    conn.close()
    return success


# ---------- GET ENROLLED COURSES ----------
def get_enrolled_courses(student_email):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM enrolled_courses
        WHERE student_email = ?
        ORDER BY enrolled_at DESC
    """, (student_email.lower(),))

    courses = cursor.fetchall()
    conn.close()

    return courses


# ---------- GET ENROLLED COURSE COUNT ----------
def get_enrolled_course_count(student_email):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM enrolled_courses
        WHERE student_email = ?
    """, (student_email.lower(),))

    count = cursor.fetchone()[0]
    conn.close()

    return count


# ---------- UPDATE COURSE PROGRESS ----------
def update_course_progress(student_email, course_id, progress):

    progress = max(0, min(100, int(progress)))

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE enrolled_courses
        SET progress = ?
        WHERE id = ? AND student_email = ?
    """, (
        progress,
        course_id,
        student_email.lower()
    ))

    conn.commit()
    conn.close()
