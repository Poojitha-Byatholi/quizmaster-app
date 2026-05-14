import streamlit as st
import json
import pandas as pd
from datetime import datetime
import random
from reportlab.pdfgen import canvas

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="QuizMaster",
    page_icon="📚",
    layout="centered"
)

st.markdown(
    "<h1 style='text-align: center; margin-top: 10px;'>📚 QuizMaster</h1>",
    unsafe_allow_html=True
)

# -----------------------------
# Initialize Session State
# -----------------------------
if "step" not in st.session_state:
    st.session_state.step = "login"

if "student_name" not in st.session_state:
    st.session_state.student_name = ""

if "student_class" not in st.session_state:
    st.session_state.student_class = ""

if "answers" not in st.session_state:
    st.session_state.answers = {}

# -----------------------------
# Load Questions
# -----------------------------
with open("questions.json", "r", encoding="utf-8") as file:
    questions = json.load(file)

# Shuffle only once
if "shuffled_questions" not in st.session_state:
    shuffled_questions = questions.copy()
    random.shuffle(shuffled_questions)

    # Shuffle options once
    for q in shuffled_questions:
        shuffled_options = q["options"].copy()
        random.shuffle(shuffled_options)
        q["shuffled_options"] = shuffled_options

    st.session_state.shuffled_questions = shuffled_questions

questions = st.session_state.shuffled_questions

# Get subjects automatically
subjects = list(set(q["subject"] for q in questions))

# Group questions by subject
subject_questions = {
    subject: [q for q in questions if q.get("subject") == subject]
    for subject in subjects
}

# -----------------------------
# Navigation Function
# -----------------------------
def go_to(step_name):
    st.session_state.step = step_name
    st.rerun()

# -----------------------------
# Login Page
# -----------------------------
def show_login_page():
    st.header("👩‍🎓 Student Login")

    name = st.text_input(
        "Enter Your Name",
        value=st.session_state.student_name
    )

    student_class = st.text_input(
        "Enter Your Class",
        value=st.session_state.student_class
    )

    if st.button("Start Quiz", use_container_width=True):
        if not name.strip() or not student_class.strip():
            st.warning("Please enter both Name and Class.")
        else:
            st.session_state.student_name = name.strip()
            st.session_state.student_class = student_class.strip()
            go_to("English")

    st.divider()

    if st.button("👩‍🏫 Open Teacher Dashboard", use_container_width=True):
        go_to("teacher_dashboard")

# -----------------------------
# Subject Page
# -----------------------------
def show_subject_page(subject, next_step, previous_step=None):
    st.header(f"📘 {subject} Quiz")

    st.info(
        f"Student: {st.session_state.student_name} | "
        f"Class: {st.session_state.student_class}"
    )

    questions_for_subject = subject_questions.get(subject, [])

    if not questions_for_subject:
        st.warning(f"No questions found for {subject}.")
        return

    current_answers = []

    for i, q in enumerate(questions_for_subject):
        question_key = f"{subject}_{i}"

        saved_answer = st.session_state.answers.get(question_key)

        answer = st.radio(
            f"Q{i + 1}. {q['question']}",
            q["shuffled_options"],
            index=(
                q["shuffled_options"].index(saved_answer)
                if saved_answer in q["shuffled_options"]
                else None
            ),
            key=question_key
        )

        current_answers.append(answer)

    col1, col2 = st.columns(2)

    # Previous Button
    if previous_step:
        with col1:
            if st.button("⬅ Previous", use_container_width=True):
                for i, answer in enumerate(current_answers):
                    question_key = f"{subject}_{i}"
                    st.session_state.answers[question_key] = answer

                go_to(previous_step)

    # Next / Submit Button
    with col2:
        button_text = "Next ➡" if next_step != "results" else "Submit Quiz ✅"

        if st.button(button_text, use_container_width=True):
            if None in current_answers:
                st.warning("Please answer all questions before continuing.")
            else:
                for i, answer in enumerate(current_answers):
                    question_key = f"{subject}_{i}"
                    st.session_state.answers[question_key] = answer

                go_to(next_step)

# -----------------------------
# Generate Certificate
# -----------------------------
def generate_certificate(student_name, percentage):
    file_name = f"certificate_{student_name}.pdf"

    c = canvas.Canvas(file_name)

    # Title
    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(300, 750, "Certificate of Achievement")

    # Subtitle
    c.setFont("Helvetica", 16)
    c.drawCentredString(
        300,
        700,
        "This certificate is proudly awarded to"
    )

    # Student Name
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(300, 650, student_name)

    # Performance
    c.setFont("Helvetica", 16)
    c.drawCentredString(
        300,
        600,
        f"for scoring {percentage:.2f}% in the Smart Exam System"
    )

    # Appreciation
    c.drawCentredString(
        300,
        550,
        "Excellent Performance!"
    )

    # Footer
    c.setFont("Helvetica-Oblique", 12)
    c.drawCentredString(
        300,
        500,
        "Generated by Smart Exam System"
    )

    c.save()

    return file_name

# -----------------------------
# Results Page
# -----------------------------
def show_results_page():
    st.header("🏆 Quiz Results")

    st.success(
        f"Student: {st.session_state.student_name} | "
        f"Class: {st.session_state.student_class}"
    )

    score = 0
    total_questions = 0
    subject_scores = {}

    for subject in subjects:
        questions_for_subject = subject_questions.get(subject, [])

        subject_score = 0
        subject_total = len(questions_for_subject)

        for i, q in enumerate(questions_for_subject):
            total_questions += 1
            question_key = f"{subject}_{i}"

            selected_answer = st.session_state.answers.get(question_key)

            if selected_answer == q["answer"]:
                score += 1
                subject_score += 1

        subject_percentage = (
            (subject_score / subject_total) * 100
            if subject_total > 0 else 0
        )

        subject_scores[subject] = {
            "Score": subject_score,
            "Total": subject_total,
            "Percentage": round(subject_percentage, 2)
        }

    # Final Score
    st.metric("Final Score", f"{score}/{total_questions}")

    percentage = (
        (score / total_questions) * 100
        if total_questions > 0 else 0
    )

    st.metric("Percentage", f"{percentage:.2f}%")

    # Subject Wise Performance
    st.subheader("📘 Subject-Wise Performance")

    subject_df = pd.DataFrame(subject_scores).T
    st.dataframe(subject_df, use_container_width=True)

    # Save Results
    result = {
        "Name": st.session_state.student_name,
        "Class": st.session_state.student_class,
        "Score": score,
        "Total": total_questions,
        "Percentage": round(percentage, 2),
        "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    try:
        df = pd.read_csv("results.csv")
        df = pd.concat([df, pd.DataFrame([result])], ignore_index=True)

    except FileNotFoundError:
        df = pd.DataFrame([result])

    if "result_saved" not in st.session_state:
        df.to_csv("results.csv", index=False)
        st.session_state.result_saved = True

    st.info("Result saved successfully to results.csv")

    # Performance Summary
    st.subheader("📊 Performance Summary")

    if percentage >= 80:
        st.balloons()
        st.success("Outstanding Performance!")

        # Generate Certificate
        certificate_file = generate_certificate(
            st.session_state.student_name,
            percentage
        )

        # Download Button
        with open(certificate_file, "rb") as pdf_file:
            st.download_button(
                label="🏅 Download Certificate",
                data=pdf_file,
                file_name=certificate_file,
                mime="application/pdf",
                use_container_width=True
            )

    elif percentage >= 75:
        st.success("Very Good Job!")

    elif percentage >= 50:
        st.warning("Good Effort. Keep Practicing!")

    else:
        st.error("Keep Learning and Try Again!")

    # Restart Quiz
    if st.button("🔄 Take Quiz Again", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]

        st.rerun()

# -----------------------------
# Teacher Dashboard
# -----------------------------
def show_teacher_dashboard():
    st.header("👩‍🏫 Teacher Dashboard")

    try:
        df = pd.read_csv("results.csv")
    except FileNotFoundError:
        st.warning("No quiz results found yet.")

        if st.button("⬅ Back to Login", use_container_width=True):
            go_to("login")
        return

    # Summary Metrics
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Attempts", len(df))

    with col2:
        highest_percentage = df["Percentage"].max()
        st.metric("Highest Percentage", f"{highest_percentage:.2f}%")

    with col3:
        average_percentage = df["Percentage"].mean()
        st.metric("Average Percentage", f"{average_percentage:.2f}%")

    # Results Table
    st.subheader("📋 All Student Results")
    st.dataframe(df, use_container_width=True)

    # Download Button
    st.download_button(
        label="⬇️ Download Results CSV",
        data=df.to_csv(index=False),
        file_name="quiz_results.csv",
        mime="text/csv",
        use_container_width=True
    )

    # Leaderboard
    st.subheader("🏆 Top 10 Leaderboard")

    leaderboard = df.sort_values(
        by="Percentage",
        ascending=False
    ).head(10)

    leaderboard = leaderboard.reset_index(drop=True)
    leaderboard.index = leaderboard.index + 1

    st.dataframe(leaderboard, use_container_width=True)

    # Performance Chart
    st.subheader("📊 Student Performance Chart")

    chart_data = df[["Name", "Percentage"]].copy()
    chart_data = chart_data.set_index("Name")

    st.bar_chart(chart_data)

    # Back Button
    if st.button("⬅ Back to Login", use_container_width=True):
        go_to("login")

# -----------------------------
# Main Navigation
# -----------------------------
if st.session_state.step == "login":
    show_login_page()

elif st.session_state.step == "English":
    show_subject_page(
        subject="English",
        next_step="Mathematics"
    )

elif st.session_state.step == "Mathematics":
    show_subject_page(
        subject="Mathematics",
        next_step="General Knowledge",
        previous_step="English"
    )

elif st.session_state.step == "General Knowledge":
    show_subject_page(
        subject="General Knowledge",
        next_step="results",
        previous_step="Mathematics"
    )

elif st.session_state.step == "results":
    show_results_page()

elif st.session_state.step == "teacher_dashboard":
    show_teacher_dashboard()

# -----------------------------
# Responsive Styling
# -----------------------------
st.markdown("""
<style>

/* Main container */
.block-container {
    max-width: 900px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Mobile Responsive */
@media (max-width: 768px) {

    .block-container {
        padding-top: 1rem !important;
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    h1 {
        font-size: 2rem !important;
        text-align: center !important;
        margin-top: 0 !important;
        padding-top: 0 !important;
    }

    h2, h3 {
        font-size: 1.4rem !important;
    }

    p, label, div {
        font-size: 1rem !important;
    }

    button {
        width: 100% !important;
        min-height: 48px !important;
        font-size: 1rem !important;
        border-radius: 12px !important;
    }
}

/* Buttons */
button {
    border-radius: 12px !important;
    min-height: 44px !important;
}

/* Alerts */
[data-testid="stAlert"] {
    border-radius: 12px !important;
}

/* Radio Buttons */
div[role="radiogroup"] > label {
    padding: 0.4rem 0;
}

</style>
""", unsafe_allow_html=True)
