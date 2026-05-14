import streamlit as st
import json
import pandas as pd
from datetime import datetime

# Page title
st.title("📚 School Quiz Application")

# Load questions
with open("questions.json", "r") as file:
    questions = json.load(file)

# Student details
st.header("Student Information")
student_name = st.text_input("Enter Your Name")
student_class = st.text_input("Enter Your Class")

# Store answers
answers = []

# Show questions
st.header("Quiz Questions")

for i, q in enumerate(questions):
    answer = st.radio(
        f"Q{i+1}. {q['question']}",
        q["shuffled_options"],
        key=f"question_{i}"
    )
    answers.append(answer)

# Submit button
if st.button("Submit Quiz"):
    if not student_name or not student_class:
        st.warning("Please enter your name and class.")
    else:
        score = 0

        # Check answers
        for i, q in enumerate(questions):
            if answers[i] == q["answer"]:
                score += 1

        total_questions = len(questions)

        # Show result
        st.success(f"Your Score: {score}/{total_questions}")

        # Create result record
        result = {
            "Name": student_name,
            "Class": student_class,
            "Score": score,
            "Total": total_questions,
            "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # Save to CSV
        try:
            df = pd.read_csv("results.csv")
            df = pd.concat([df, pd.DataFrame([result])], ignore_index=True)
        except FileNotFoundError:
            df = pd.DataFrame([result])

        df.to_csv("results.csv", index=False)

        st.info("Result saved successfully.")