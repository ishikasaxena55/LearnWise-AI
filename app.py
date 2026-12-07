from database.db import (
    create_table,
    register_student,
    get_student,
    update_theme,
    save_quiz_result,
    get_quiz_history,
    start_learning_session,
    end_learning_session,
    get_learning_hours,
    enroll_course,
    get_enrolled_courses,
    get_enrolled_course_count,
    update_course_progress
)
import time
import streamlit as st
import plotly.graph_objects as go

from streamlit_autorefresh import st_autorefresh
from utils.quiz import generate_quiz
from utils.resume import extract_resume_text
from utils.ai import get_ai_response
from utils.courses import recommend_courses
from utils.auth import hash_password, verify_password
# ---------- PAGE CONFIG ----------
st.set_page_config(
    page_title="LearnWise AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------- DATABASE ----------
create_table()


# ---------- SESSION STATE ---------- 
if "active_learning_session" not in st.session_state:
    st.session_state.active_learning_session = None
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "theme" not in st.session_state:
    st.session_state.theme = "Dark"


# ---------- THEME COLORS ----------
def apply_theme():

    if st.session_state.theme == "Dark":
        bg = "#0b1020"
        sidebar = "#10172a"
        card = "#18233b"
        border = "#34415f"
        text = "#f8fafc"
        muted = "#cbd5e1"
        accent = "#a78bfa"

    else:
        bg = "#f3f6ff"
        sidebar = "#ffffff"
        card = "#ffffff"
        border = "#dbe3f0"
        text = "#172033"
        muted = "#526078"
        accent = "#6d28d9"

    st.markdown(f"""
    <style>
    .stApp {{
        background: {bg};
        color: {text};
    }}

    [data-testid="stSidebar"] {{
        background: {sidebar};
        border-right: 1px solid {border};
    }}

    [data-testid="stSidebar"] * {{
        color: {text} !important;
    }}

    .block-container {{
        padding-top: 2rem;
        padding-bottom: 2rem;
    }}

    h1, h2, h3, p, label {{
        color: {text} !important;
    }}

    div[data-testid="stMetric"] {{
        background: {card};
        border: 1px solid {border};
        padding: 18px;
        border-radius: 14px;
    }}

    div[data-testid="stMetricValue"] {{
        color: {accent} !important;
    }}

    .stButton > button {{
        background: linear-gradient(90deg, #7c3aed, #2563eb);
        color: white !important;
        border: none;
        border-radius: 9px;
        padding: 8px 18px;
        transition: all 0.2s ease;
    }}

    /* Sidebar navigation: normal buttons */
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {{
        background: transparent !important;
        color: {text} !important;
        border: 1px solid {border} !important;
        border-radius: 11px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        padding: 10px 14px !important;
        box-shadow: none !important;
    }}

    /* Sidebar navigation: selected button */
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
        background: linear-gradient(90deg, #6366f1, #8b5cf6) !important;
        color: #ffffff !important;
        border: 1px solid #a78bfa !important;
        border-left: 4px solid #c4b5fd !important;
        border-radius: 11px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        font-weight: 700 !important;
        box-shadow: 0 3px 12px rgba(99, 102, 241, 0.25) !important;
    }}

    section[data-testid="stSidebar"] .stButton > button:hover {{
        border-color: #a78bfa !important;
        transform: translateX(2px);
    }}

    </style>
    """, unsafe_allow_html=True)


apply_theme()


# ---------- LOGIN / SIGNUP ----------
if not st.session_state.authenticated:

    st.markdown(
        "<h1 style='text-align:center'>🎓 LearnWise AI</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center'>Your Intelligent Learning Assistant</p>",
        unsafe_allow_html=True
    )

    st.divider()

    left, center, right = st.columns([1, 1.5, 1])

    with center:

        login_tab, signup_tab = st.tabs(
            ["Login", "Create Account"]
        )

        # ---------- LOGIN ----------
        with login_tab:

            st.subheader("Welcome Back!")
            st.write("Login to continue your learning journey.")

            with st.form("login_form"):

                login_email = st.text_input("Email Address")

                login_password = st.text_input(
                    "Password",
                    type="password"
                )

                login_button = st.form_submit_button(
                    "Login",
                    use_container_width=True
                )

                if login_button:

                    student = get_student(login_email.strip())

                    if student and verify_password(
                        login_password,
                        student[3],
                        student[4]
                    ):

                        st.session_state.authenticated = True
                        st.session_state.student_name = student[1]
                        st.session_state.student_email = student[2]
                        st.session_state.theme = student[5] or "Dark"

                        st.success("Login successful!")
                        st.rerun()

                    else:
                        st.error("Incorrect email or password.")

        # ---------- SIGNUP ----------
        with signup_tab:

            st.subheader("Create Your Account")
            st.write("Join LearnWise AI today.")

            with st.form("signup_form"):

                new_name = st.text_input("Full Name")
                new_email = st.text_input("Email Address")

                new_password = st.text_input(
                    "Create Password",
                    type="password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                signup_button = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

                if signup_button:

                    if not new_name.strip() or not new_email.strip():
                        st.error("Please enter your name and email.")

                    elif "@" not in new_email or "." not in new_email:
                        st.error("Please enter a valid email address.")

                    elif len(new_password) < 8:
                        st.error("Password must contain at least 8 characters.")

                    elif new_password != confirm_password:
                        st.error("Passwords do not match.")

                    else:

                        password_hash, salt = hash_password(
                            new_password
                        )

                        registered = register_student(
                            new_name.strip(),
                            new_email.strip(),
                            password_hash,
                            salt
                        )

                        if registered:

                            st.session_state.authenticated = True
                            st.session_state.student_name = new_name.strip()
                            st.session_state.student_email = new_email.strip().lower()
                            st.session_state.theme = "Dark"

                            st.success("Account created successfully!")
                            st.rerun()

                        else:
                            st.error("This email is already registered.")

    st.stop()




# ---------- SIDEBAR ----------
with st.sidebar:

    st.markdown("### 🧭 MAIN MENU")

    menu_items = {
        "🏠 Overview": "Overview",
        "🤖 AI Tutor": "AI Tutor",
        "📄 Resume Analyzer": "Resume Analyzer",
        "📚 Course Recommendations": "Course Recommendations",
        "📝 Quiz Generator": "Quiz Generator",
        "🗺️ Learning Roadmap": "Learning Roadmap",
        "📊 Progress Analytics": "Progress Analytics",
        "👤 My Profile": "My Profile"
    }

    if "selected_menu" not in st.session_state:
        st.session_state.selected_menu = "Overview"

    for label, page in menu_items.items():

        is_active = st.session_state.selected_menu == page

        if st.button(
            label,
            key=f"nav_{page}",
            use_container_width=True,
            type="primary" if is_active else "secondary"
        ):
            st.session_state.selected_menu = page
            st.rerun()

    menu = st.session_state.selected_menu

    st.divider()

    st.markdown("### 🎨 APPEARANCE")

    theme_choice = st.radio(
        "Choose Theme",
        ["Dark", "Light"],
        index=0 if st.session_state.theme == "Dark" else 1,
        horizontal=True,
        key="theme_selector"
    )

    if theme_choice != st.session_state.theme:
        st.session_state.theme = theme_choice
        update_theme(
            st.session_state.student_email,
            theme_choice
        )
        st.rerun()

    st.divider()

    st.markdown("### 👤 STUDENT WORKSPACE")
    st.write(f"Welcome, {st.session_state.student_name}")

    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()


# ---------- OVERVIEW ----------
if menu == "Overview":
        
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    st.title(
        f"Welcome, {st.session_state.student_name} 👋"
    )

    st.write(
        "Your intelligent space to learn, grow and achieve more."
    )

    st.divider()

    # Fetch actual quiz history
    email = st.session_state.student_email
    history = get_quiz_history(email)

    total_quizzes = len(history)

    if total_quizzes > 0:
        scores = [row[6] for row in history]
        average_score = sum(scores) / total_quizzes
        best_score = max(scores)
    else:
        average_score = 0
        best_score = 0

    # Dashboard Metrics
    col1, col2, col3, col4 = st.columns(4)

    learning_hours = get_learning_hours(email)

    col1.metric("Courses Enrolled", get_enrolled_course_count(email))
    col2.metric("Learning Hours", f"{learning_hours:.2f} hrs")
    col3.metric("Quizzes Completed", total_quizzes)
    col4.metric("Average Score", f"{average_score:.1f}%")

    st.caption(
        f"Your best quiz score: {best_score:.1f}%"
    )

    st.divider()

    # Study Session Tracker
    st.subheader("⏱️ Study Session Tracker")

    if st.session_state.active_learning_session is None:

        st.info("You are not currently tracking a study session.")

        if st.button("▶️ Start Study Session", width="stretch"):
            session_id = start_learning_session(email)
            st.session_state.active_learning_session = session_id

            st.success("Study session started!")
            st.rerun()

    else:

        st.success("Your study session is currently active.")

        if st.button("⏹️ Stop Study Session", width="stretch"):

            end_learning_session(
                st.session_state.active_learning_session
            )

            st.session_state.active_learning_session = None

            st.success("Study session saved!")
            st.rerun()

    st.markdown("## 📊 Learning Analytics")

    left, right = st.columns([2, 1])

    with left:

        from datetime import datetime, timedelta

        today = datetime.now().date()
        week_start = today - timedelta(days=today.weekday())

        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        weekly_quizzes = [0] * 7

        for row in history:
            try:
                quiz_date = datetime.strptime(
                    row[8][:10], "%Y-%m-%d"
                ).date()

                if week_start <= quiz_date <= today:
                    weekly_quizzes[quiz_date.weekday()] += 1

            except (ValueError, TypeError):
                continue

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=days,
            y=weekly_quizzes,
            mode="lines+markers",
            fill="tozeroy",
            line=dict(color="#8b5cf6", width=3),
            marker=dict(size=8)
        ))

        fig.update_layout(
            title="Weekly Quiz Activity",
            paper_bgcolor="#18233b" if st.session_state.theme == "Dark" else "#ffffff",
            plot_bgcolor="#18233b" if st.session_state.theme == "Dark" else "#ffffff",
            font=dict(
                color="#e2e8f0" if st.session_state.theme == "Dark" else "#172033"
            ),
            yaxis_title="Quizzes Completed",
            xaxis_title="Day",
            yaxis=dict(rangemode="tozero"),
            margin=dict(l=20, r=20, t=50, b=20),
            height=320
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        st.markdown("### 🎯 Learning Progress")

        if total_quizzes > 0:

            st.metric(
                "Average Performance",
                f"{average_score:.1f}%"
            )

            st.progress(
                min(average_score / 100, 1.0)
            )


         

        st.divider()

    if not st.session_state.chat_history:
        st.info("👋 Hello! Ask me anything about your studies.")

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_question = st.chat_input("Ask your question here...")

    if user_question:
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_question
        })

        with st.chat_message("user"):
            st.markdown(user_question)

        with st.chat_message("assistant"):
            with st.spinner("LearnWise AI is thinking..."):
                answer = get_ai_response(user_question)
                st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

# ---------- AI TUTOR ----------
elif menu == "AI Tutor":

    st.title("🤖 LearnWise AI Tutor")
    st.write("Your personal AI learning assistant.")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    st.caption("Ask questions, understand concepts and learn faster.")

    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()

    st.divider()

    if not st.session_state.chat_history:
        st.info("👋 Hello! Ask me anything about your studies.")

    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_question = st.chat_input("Ask your question here...")

    if user_question:
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_question
        })

        with st.chat_message("user"):
            st.markdown(user_question)

        with st.chat_message("assistant"):
            with st.spinner("LearnWise AI is thinking..."):
                answer = get_ai_response(user_question)
                st.markdown(answer)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })




# ---------- RESUME ANALYZER ----------
elif menu == "Resume Analyzer":

    st.title("📄 AI Resume Analyzer")
    st.write("Upload your resume and get AI-powered career suggestions.")

    resume = st.file_uploader(
        "Upload your resume (PDF)",
        type=["pdf"]
    )

    if resume:
        st.success("Resume uploaded successfully!")

        if st.button("🚀 Analyze My Resume"):

            with st.spinner("Extracting and analyzing your resume..."):

                resume_text = extract_resume_text(resume)

                if resume_text is None:
                    st.error("Could not extract text. Please upload a text-based PDF.")

                elif resume_text.startswith("ERROR:"):
                    st.error(resume_text)

                else:
                    prompt = f"""
                    Analyze this student's resume.

                    Give the following sections:
                    1. Resume Summary
                    2. Technical Skills Identified
                    3. Missing or Recommended Skills
                    4. Strengths
                    5. Areas of Improvement
                    6. Suitable Entry-Level IT Job Roles
                    7. Action Plan for Improvement

                    Keep the feedback practical and beginner-friendly.

                    RESUME CONTENT:
                    {resume_text}
                    """

                    analysis = get_ai_response(prompt)

                    st.markdown("## 📊 Resume Analysis")
                    st.markdown(analysis)

# ---------- COURSE RECOMMENDATIONS ----------
elif menu == "Course Recommendations":

    st.title("📚 Course Recommendations")
    st.write("Get learning resources based on your interests and career goals.")
    st.divider()

    st.subheader("➕ Enroll in a Course")

    with st.form("enroll_course_form"):

        course_name = st.text_input("Course Name")
        provider = st.text_input("Course Provider")
        course_url = st.text_input("Course Link (Optional)")

        enroll_button = st.form_submit_button("Enroll Now")

        if enroll_button:

            if not course_name.strip():
                st.warning("Please enter a course name.")

            else:
                enroll_course(
                    st.session_state.student_email,
                    course_name.strip(),
                    provider.strip(),
                    course_url.strip()
                )

                st.success("Course enrolled successfully!")
                st.rerun()
    interest = st.selectbox(
        "Choose your learning interest",
        [
            "Python",
            "Data Science",
            "Machine Learning",
            "Web Development",
            "Artificial Intelligence",
            "Cloud Computing",
            "Data Structures and Algorithms"
        ]
    )  
    st.divider()

    st.subheader("📚 My Enrolled Courses")

    enrolled_courses = get_enrolled_courses(
        st.session_state.student_email
    )

    if enrolled_courses:

        for course in enrolled_courses:

            with st.expander(course[2]):

                st.write(f"**Provider:** {course[3]}")

                if course[4]:
                    st.markdown(
                        f"[Open Course]({course[4]})"
                    )

                st.progress(course[5] / 100)

                st.caption(f"Progress: {course[5]}%")

                new_progress = st.slider(
                    "Update Progress",
                    min_value=0,
                    max_value=100,
                    value=int(course[5]),
                    step=5,
                    key=f"progress_{course[0]}"
                )

                if st.button(
                    "Save Progress",
                    key=f"save_progress_{course[0]}"
                ):
                    update_course_progress(
                        st.session_state.student_email,
                        course[0],
                        new_progress
                    )
                    st.success("Course progress updated!")
                    st.rerun()
                

    else:
        st.info("You have not enrolled in any courses yet.")

    skill_level = st.selectbox(
        "Select your current skill level",
        ["Beginner", "Intermediate", "Advanced"]
    )

    goal = st.text_input(
        "What is your learning or career goal?",
        placeholder="Example: Prepare for a Python developer internship"
    )

    if st.button("🚀 Find My Courses", use_container_width=True):

        if not goal.strip():
            st.warning("Please enter your learning or career goal.")
        else:
            with st.spinner("Finding suitable learning recommendations..."):
                recommendations = recommend_courses(
                    interest,
                    skill_level,
                    goal.strip()
                )

            if recommendations:
                st.session_state.course_recommendations = recommendations
            else:
                st.error("Could not generate recommendations. Please try again.")

    if st.session_state.get("course_recommendations"):
        st.divider()
        st.markdown("## ✨ Your Personalized Recommendations")
        st.markdown(st.session_state.course_recommendations)

# ---------- QUIZ GENERATOR ----------
elif menu == "Quiz Generator":

    st.title("📝 AI Quiz Generator")
    st.write("Generate personalized MCQ quizzes using LearnWise AI.")

    st.markdown("---")

    topic = st.text_input("Enter your quiz topic")

    col1, col2 = st.columns(2)

    with col1:
        difficulty = st.selectbox(
            "Select difficulty",
            ["Easy", "Medium", "Hard"]
        )

    with col2:
        number = st.selectbox(
            "Number of questions",
            [5, 10]
        )

    quiz_mode = st.radio(
        "Select Quiz Mode",
        ["Practice Mode", "Exam Mode"],
        horizontal=True,
        help="Practice Mode has no timer. Exam Mode has a countdown timer."
    )

    # ---------- GENERATE QUIZ ----------
    if st.button("🚀 Generate Quiz", use_container_width=True):

        if not topic.strip():
            st.warning("Please enter your quiz topic.")

        else:
            with st.spinner("Creating your AI quiz..."):

                questions = generate_quiz(
                    topic.strip(),
                    difficulty,
                    number
                )

            if questions:

                for i in range(10):
                    st.session_state.pop(f"quiz_answer_{i}", None)

                st.session_state.generated_quiz = questions
                st.session_state.quiz_mode = quiz_mode
                st.session_state.quiz_topic = topic.strip()
                st.session_state.quiz_difficulty = difficulty
                st.session_state.quiz_submitted = False
                st.session_state.quiz_score = 0
                st.session_state.quiz_time_expired = False
                st.session_state.quiz_result_saved = False

                if quiz_mode == "Exam Mode":
                    st.session_state.quiz_deadline = (
                        time.time() + (len(questions) * 60)
                    )
                else:
                    st.session_state.quiz_deadline = None

                st.rerun()

            else:
                st.error("Quiz generation failed. Please try again.")

    # ---------- DISPLAY GENERATED QUIZ ----------
    if "generated_quiz" in st.session_state:

        questions = st.session_state.generated_quiz
        total = len(questions)

        st.divider()

        st.subheader(
            f"📚 Quiz: {st.session_state.quiz_topic}"
        )

        st.caption(
            f"Total Questions: {total} | "
            f"Difficulty: {st.session_state.quiz_difficulty} | "
            f"Mode: {st.session_state.quiz_mode}"
        )

        # ---------- SAVE RESULT FUNCTION ----------
        def save_current_quiz_result(score):

            if not st.session_state.get("quiz_result_saved", False):

                percentage = (score / total) * 100

                save_quiz_result(
                    st.session_state.student_email,
                    st.session_state.quiz_topic,
                    st.session_state.quiz_difficulty,
                    total,
                    score,
                    percentage,
                    st.session_state.quiz_mode
                )

                st.session_state.quiz_result_saved = True

        # ---------- EXAM TIMER ----------
        if (
            st.session_state.get("quiz_mode") == "Exam Mode"
            and not st.session_state.get("quiz_submitted", False)
        ):

            st_autorefresh(
                interval=1000,
                limit=None,
                key="quiz_timer_refresh"
            )

            remaining = max(
                0,
                int(st.session_state.quiz_deadline - time.time())
            )

            minutes, seconds = divmod(remaining, 60)

            st.subheader(
                f"⏱️ Time Remaining: {minutes:02d}:{seconds:02d}"
            )

            if remaining <= 0:

                score = sum(
                    1 for i, question in enumerate(questions)
                    if st.session_state.get(f"quiz_answer_{i}")
                    == question["answer"]
                )

                save_current_quiz_result(score)

                st.session_state.quiz_score = score
                st.session_state.quiz_submitted = True
                st.session_state.quiz_time_expired = True

                st.rerun()

        # ---------- QUIZ QUESTIONS ----------
        if not st.session_state.get("quiz_submitted", False):

            for i, question in enumerate(questions):

                st.markdown(
                    f"### Q{i + 1}. {question['question']}"
                )

                options = question["options"]

                st.radio(
                    "Choose your answer:",
                    options=list(options.keys()),
                    index=None,
                    format_func=lambda key, opts=options:
                        f"{key}. {opts[key]}",
                    key=f"quiz_answer_{i}"
                )

                st.divider()

            # ---------- SUBMIT ANSWERS ----------
            if st.button("Submit Answers", use_container_width=True):

                unanswered = [
                    i + 1
                    for i in range(total)
                    if st.session_state.get(f"quiz_answer_{i}") is None
                ]

                if unanswered:

                    st.warning(
                        "Please answer all questions. Unanswered: "
                        + ", ".join(map(str, unanswered))
                    )

                else:

                    score = sum(
                        1 for i, question in enumerate(questions)
                        if st.session_state.get(f"quiz_answer_{i}")
                        == question["answer"]
                    )

                    save_current_quiz_result(score)

                    st.session_state.quiz_score = score
                    st.session_state.quiz_submitted = True
                    st.session_state.quiz_time_expired = False

                    st.rerun()

        # ---------- QUIZ RESULT ----------
        if st.session_state.get("quiz_submitted", False):

            score = st.session_state.quiz_score
            incorrect = total - score
            percentage = (score / total) * 100

            st.divider()
            st.subheader("🏆 Your Quiz Result")

            if st.session_state.get("quiz_time_expired", False):
                st.warning(
                    "⏰ Time is up! Your quiz was automatically submitted."
                )

            col1, col2, col3 = st.columns(3)

            col1.metric("Your Score", f"{score}/{total}")
            col2.metric("Percentage", f"{percentage:.1f}%")
            col3.metric("Incorrect", incorrect)

            st.progress(percentage / 100)

            if percentage >= 80:
                st.success("🌟 Excellent! You have a strong understanding.")

            elif percentage >= 60:
                st.info("👏 Good job! Keep practicing to improve.")

            elif percentage >= 40:
                st.warning("📚 Average performance. Revise the concepts.")

            else:
                st.error("💪 Keep learning! Practice more to improve.")

            # ---------- ANSWER REVIEW ----------
            st.divider()
            st.subheader("📖 Answer Review")

            for i, question in enumerate(questions):

                selected = st.session_state.get(
                    f"quiz_answer_{i}"
                )

                correct = question["answer"]
                options = question["options"]

                is_correct = selected == correct

                st.markdown(f"### Question {i + 1}")
                st.markdown(f"**{question['question']}**")

                if selected is None:
                    st.warning("You did not attempt this question.")

                elif is_correct:
                    st.success(
                        f"✅ Your Answer: {selected}. {options[selected]}"
                    )

                else:
                    st.error(
                        f"❌ Your Answer: {selected}. {options[selected]}"
                    )

                st.success(
                    f"Correct Answer: {correct}. {options[correct]}"
                )

                explanation = question.get(
                    "explanation",
                    "Explanation is not available for this question."
                )

                st.markdown("**💡 Explanation:**")
                st.info(explanation)

                st.divider()

            # ---------- RETAKE QUIZ ----------
            if st.button("🔄 Retake Quiz", use_container_width=True):

                for i in range(total):
                    st.session_state.pop(
                        f"quiz_answer_{i}",
                        None
                    )

                st.session_state.quiz_submitted = False
                st.session_state.quiz_score = 0
                st.session_state.quiz_time_expired = False
                st.session_state.quiz_result_saved = False

                if st.session_state.quiz_mode == "Exam Mode":
                    st.session_state.quiz_deadline = (
                        time.time() + (total * 60)
                    )

                st.rerun()


# ---------- LEARNING ROADMAP ----------
elif menu == "Learning Roadmap":

    st.title("🗺️ Learning Roadmap")
    st.write("Your personalized learning journey.")

    roadmap = [
        "Python Fundamentals",
        "Data Structures",
        "Database Management",
        "Machine Learning",
        "AI Projects"
    ]

    for i, item in enumerate(roadmap, 1):
        st.checkbox(f"Step {i}: {item}")




# ---------- PROGRESS ANALYTICS ----------
elif menu == "Progress Analytics":

    st.title("📊 Progress Analytics")
    st.write("Track your actual learning progress and quiz performance.")

    # Fetch logged-in student's quiz history
    email = st.session_state.student_email
    history = get_quiz_history(email)

    if history:

        total_quizzes = len(history)

        scores = [row[6] for row in history]
        average_score = sum(scores) / total_quizzes
        best_score = max(scores)

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric(
            "Quizzes Completed",
            total_quizzes
        )

        metric2.metric(
            "Average Quiz Score",
            f"{average_score:.1f}%"
        )

        metric3.metric(
            "Best Quiz Score",
            f"{best_score:.1f}%"
        )

        st.divider()

        # Weekly Quiz Activity
        st.subheader("📅 Weekly Quiz Activity")

        from datetime import datetime, timedelta

        today = datetime.now().date()
        week_start = today - timedelta(days=today.weekday())

        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        daily_quizzes = [0] * 7

        for row in history:
            try:
                quiz_date = datetime.strptime(
                    row[8][:10], "%Y-%m-%d"
                ).date()

                if week_start <= quiz_date <= today:
                    daily_quizzes[quiz_date.weekday()] += 1

            except (ValueError, TypeError):
                continue

        progress_fig = go.Figure(
            data=[
                go.Bar(
                    x=days,
                    y=daily_quizzes,
                    marker_color="#8b5cf6"
                )
            ]
        )

        progress_fig.update_layout(
            paper_bgcolor="#18233b" if st.session_state.theme == "Dark" else "#ffffff",
            plot_bgcolor="#18233b" if st.session_state.theme == "Dark" else "#ffffff",
            font=dict(
                color="#e2e8f0" if st.session_state.theme == "Dark" else "#172033"
            ),
            yaxis_title="Quizzes Completed",
            xaxis_title="Day",
            yaxis=dict(rangemode="tozero"),
            margin=dict(l=20, r=20, t=30, b=20),
            height=350
        )

        st.plotly_chart(progress_fig, use_container_width=True)

        st.divider()

        # Quiz History
        st.subheader("📚 Recent Quiz History")

        for row in history[:10]:
            with st.expander(f"{row[2]} — {row[6]:.1f}%"):

                st.write(f"**Topic:** {row[2]}")
                st.write(f"**Difficulty:** {row[3]}")
                st.write(f"**Score:** {row[5]}/{row[4]}")
                st.write(f"**Percentage:** {row[6]:.1f}%")
                st.write(f"**Mode:** {row[7]}")
                st.write(f"**Completed:** {row[8]}")

    else:

        st.info(
            "No quiz records found yet. Complete your first quiz "
            "to see your real learning analytics here!"
        )

    st.caption(
        "Note: Learning hours are not tracked yet. "
        "Weekly activity currently shows completed quizzes."
    )


# ---------- PROFILE ----------
elif menu == "My Profile":

    st.title("👤 My Student Profile")

    st.text_input(
        "Student Name",
        value=st.session_state.student_name,
        disabled=True
    )

    st.text_input(
        "Email Address",
        value=st.session_state.student_email,
        disabled=True
    )


# ---------- FOOTER ----------
st.divider()

st.caption(
    "LearnWise AI | Intelligent Learning Platform"
)
