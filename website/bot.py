from flask import Blueprint, render_template, request, redirect, url_for, session
from flask_login import login_required
import random
import re
from website.ai_evaluator import evaluate_answer
from website.questions import technical_questions
from website.questions import hr_questions
from website.questions import aptitude

bot = Blueprint('bot', __name__)

# START INTERVIEW
@bot.route("/start", methods=["GET","POST"])
@login_required
def home():

    if request.method == "POST":

        mode = request.form.get("mode")

        if mode == "technical":
            session["questions"] = random.sample(technical_questions, 5)

        elif mode == "hr":
            session["questions"] = random.sample(hr_questions, 5)

        elif mode == "aptitude":
            session["questions"] = random.sample(aptitude, 20)


        session["mode"] = mode
        session["question_no"] = 0
        session["score"] = 0
        session["answered"] = 0
        session["feedback_list"] = []
        
        
        return redirect(url_for("bot.interview"))

    return render_template("home.html")

# INTERVIEW PAGE
@bot.route("/interview", methods=["GET", "POST"])
@login_required
def interview():

    questions = session.get("questions")
    mode = session.get("mode")
    q_no = session.get("question_no", 0)

    if request.method == "POST":

        answer = request.form.get("answer")
        question = questions[q_no]

        # ----------------------
        # APTITUDE ROUND (MCQ)
        # ----------------------
        if mode == "aptitude":

            correct_answer = question["answer"]

            if answer == correct_answer:
                session["score"] = session.get("score", 0) + 1

            # No feedback for aptitude
            print("Aptitude score:", session["score"])

        # ----------------------
        # TECHNICAL / HR ROUND
        # ----------------------
        else:

            feedback = evaluate_answer(question, answer)

            feedback_list = session.get("feedback_list", [])
            feedback_list.append(feedback)
            session["feedback_list"] = feedback_list

            import re
            match = re.search(r"score\s*:\s*(\d+)", feedback, re.IGNORECASE)

            if match:
                score = int(match.group(1))
                session["score"] = session.get("score", 0) + score

            print("Total score:", session["score"])

        # Move to next question
        session["question_no"] += 1

        if session["question_no"] >= len(questions):
            return redirect(url_for("bot.result"))

        q_no = session["question_no"]

    # Current question
    question = questions[q_no]

    progress = int(((q_no + 1)/len(questions))*100)

    # ----------------------
    # APTITUDE QUESTIONS
    # ----------------------
    if mode == "aptitude":
        

        return render_template(
            "interview.html",
            question=question["question"],
            options=question["options"],
            q_no=q_no,
            total=len(questions),
            mode=mode,
            progress=progress
        )

    # ----------------------
    # TECHNICAL / HR
    # ----------------------
    else:

        return render_template(
            "interview.html",
            question=question,
            options=None,
            q_no=q_no,
            total=len(questions),
            mode=mode,
            progress=progress 
        )

# RESULT PAGE
@bot.route("/result")
@login_required
def result():

    score = session.get("score", 0)
    mode = session.get("mode")
    feedback_list = session.get("feedback_list", [])

    return render_template(
        "result.html",
        score=score,
        mode=mode,
        feedback_list=feedback_list
    )