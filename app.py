"""
APP.PY - Flask Main Server
===========================
Run: python app.py
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from database import Database
import pickle
import pandas as pd
import numpy as np
from pathlib import Path
import os
from dotenv import load_dotenv
from rag import get_rag_coach

load_dotenv()

# ============================================
# FLASK APP INIT
# ============================================
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-in-production-123")

# ============================================
# DATABASE INIT
# ============================================
db = Database()

try:
    rag_coach = get_rag_coach()
    print("✅ RAG Coach ready!")
except Exception as e:
    print(f"⚠️ RAG Coach failed: {e}")
    rag_coach = None

# ============================================
# ML MODEL LOAD
# ============================================
BASE_DIR   = Path(r"C:\Users\Mohammad Huzaifa\Documents\phone addiction prediction")
MODELS_DIR = BASE_DIR / "models"

def load_model():
    with open(MODELS_DIR / "mlp_addiction_classifier.pkl", "rb") as f:
        model = pickle.load(f)
    with open(MODELS_DIR / "preprocessing_pipeline.pkl", "rb") as f:
        pipeline = pickle.load(f)
    return model, pipeline

model, pipeline = load_model()

# ============================================
# GROQ AI SETUP
# ============================================
groq_client = None
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

if GROQ_API_KEY:
    try:
        from groq import Groq
        groq_client = Groq(api_key=GROQ_API_KEY)
        print("✅ Groq AI ready!")
    except Exception as e:
        print(f"⚠️  Groq setup failed: {e}")
else:
    print("⚠️  GROQ_API_KEY not found in .env")

# ============================================
# AI HELPER FUNCTION
# ============================================
def ask_ai(prompt):
    """Groq se response lo"""
    if not groq_client:
        return None
    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=2048,
        temperature=0.7,
    )
    return response.choices[0].message.content

# ============================================
# PREDICTION HELPER
# ============================================
def predict_addiction(user_data):
    try:
        df = pd.DataFrame([user_data])

        feature_names    = pipeline["feature_names"]
        categorical_cols = pipeline["categorical_cols"]
        numerical_cols   = pipeline["numerical_cols"]

        for feat in feature_names:
            if feat not in df.columns:
                df[feat] = 0 if feat in numerical_cols else "Unknown"

        df = df[feature_names]

        if numerical_cols:
            df[numerical_cols] = pipeline["num_imputer"].transform(df[numerical_cols])
        if categorical_cols:
            df[categorical_cols] = pipeline["cat_imputer"].transform(df[categorical_cols])

        for col in categorical_cols:
            le = pipeline["label_encoders"][col]
            df[col] = df[col].apply(lambda x: x if x in le.classes_ else le.classes_[0])
            df[col] = le.transform(df[col])

        X_scaled      = pipeline["scaler"].transform(df)
        prediction    = model.predict(X_scaled)[0]
        probabilities = model.predict_proba(X_scaled)[0]

        pred_map = {0: "Low", 1: "Moderate", 2: "High"}
        return pred_map[prediction], probabilities.tolist()

    except Exception as e:
        print(f"Prediction error: {e}")
        return None, None

# ============================================
# ROUTES — AUTH
# ============================================

@app.route("/", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        action   = request.form.get("action", "login")

        if action == "login":
            user_id = db.verify_user(username, password)
            if user_id:
                session["user_id"]  = user_id
                session["username"] = username
                return redirect(url_for("dashboard"))
            else:
                error = "Invalid username or password"

        elif action == "register":
            email     = request.form.get("email", "").strip()
            password2 = request.form.get("password2", "").strip()
            if password != password2:
                error = "Passwords do not match"
            elif len(password) < 6:
                error = "Password must be at least 6 characters"
            else:
                user_id = db.create_user(username, password, email)
                if user_id:
                    session["user_id"]  = user_id
                    session["username"] = username
                    return redirect(url_for("dashboard"))
                else:
                    error = "Username already exists"

    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ============================================
# ROUTES — PAGES
# ============================================

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    history = db.get_user_history(session["user_id"], limit=10)
    return render_template("dashboard.html",
                           username=session["username"],
                           history=history)


@app.route("/assessment", methods=["GET", "POST"])
def assessment():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("assessment.html", username=session["username"])


@app.route("/recovery")
def recovery():
    if "user_id" not in session:
        return redirect(url_for("login"))

    # Session mein hai to use karo
    # Nahi hai to DB se latest load karo
    prediction = session.get("latest_prediction")
    user_data  = session.get("latest_user_data")

    if not prediction:
        # DB se latest assessment lo
        history = db.get_user_history(session["user_id"], limit=1)
        if history:
            latest = history[0]
            prediction = latest[0]
            user_data  = {
                "daily_total_screen_time_hours": latest[2],
                "app_unlocks_count": 0,
                "social_media_usage_hours": 0,
            }

    return render_template("recovery.html",
        session_has_assessment=bool(prediction),
        prediction=prediction or "",
        user_data=user_data or {},
        username=session.get("username", ""))


@app.route("/chat", methods=["GET"])
def chat_page():
    if "user_id" not in session:
        return redirect(url_for("login"))
    history = db.get_chat_history(session["user_id"])
    return render_template("chat.html",
        history=history,
        username=session.get("username", ""))


@app.route("/analytics")
def analytics():
    if "user_id" not in session:
        return redirect(url_for("login"))
    history = db.get_user_history(session["user_id"], limit=30)
    return render_template("analytics.html",
        history=history,
        username=session.get("username", ""))


# ============================================
# ROUTES — API ENDPOINTS
# ============================================

@app.route("/api/predict", methods=["POST"])
def api_predict():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in"}), 401

    data = request.get_json()

    user_data = {
        "daily_total_screen_time_hours": float(data.get("screen_time", 0)),
        "app_unlocks_count":             int(data.get("app_unlocks", 0)),
        "social_media_usage_hours":      float(data.get("social_media", 0)),
        "gaming_usage_hours":            float(data.get("gaming", 0)),
        "nighttime_usage_hours":         float(data.get("night_usage", 0)),
        "age_group":                     data.get("age_group", "18-25"),
        "gender":                        data.get("gender", "Male"),
        "employment_status":             data.get("employment", "Student"),
        "device_type":                   "Android",
        "sessions_per_day":              int(float(data.get("app_unlocks", 0)) * 0.6),
        "avg_session_duration_minutes":  (float(data.get("screen_time", 1)) * 60)
                                         / max(int(float(data.get("app_unlocks", 1)) * 0.6), 1),
    }

    prediction, probabilities = predict_addiction(user_data)
    if prediction is None:
        return jsonify({"error": "Prediction failed"}), 500

    assessment_id = db.save_assessment(
        session["user_id"], prediction, max(probabilities), user_data
    )

    session["latest_prediction"]    = prediction
    session["latest_assessment_id"] = assessment_id
    session["latest_user_data"]     = user_data

    if rag_coach:
        try:
            rag_coach.store_assessment(
                user_id=session["user_id"],
                prediction=prediction,
                user_data=user_data,
                assessment_id=assessment_id
            )
        except Exception as e:
            print(f"RAG store error: {e}")

    return jsonify({
        "prediction": prediction,
        "probabilities": {
            "Low":      round(probabilities[0] * 100, 1),
            "Moderate": round(probabilities[1] * 100, 1),
            "High":     round(probabilities[2] * 100, 1),
        },
        "assessment_id": assessment_id
    })



# @app.route("/generate_plan", methods=["POST"])
# def generate_plan():
#     if "user_id" not in session:
#         return jsonify({"error": "Not logged in"}), 401

#     if not groq_client:
#         return jsonify({"error": "AI not configured. Add GROQ_API_KEY to .env"}), 503

#     prediction = session.get("latest_prediction", "Moderate")
#     user_data  = session.get("latest_user_data", {})

#     prompt = f"""You are a professional digital wellness coach. Create a detailed 7-day recovery plan.

# User Profile:
# - Addiction Level: {prediction}
# - Daily Screen Time: {user_data.get('daily_total_screen_time_hours', 'N/A')} hours
# - App Unlocks: {user_data.get('app_unlocks_count', 'N/A')} times/day
# - Social Media: {user_data.get('social_media_usage_hours', 'N/A')} hours/day
# - Age Group: {user_data.get('age_group', 'N/A')}
# - Employment: {user_data.get('employment_status', 'N/A')}

# Write a complete 7-day plan with:
# - Day-by-day breakdown (morning / afternoon / evening tasks)
# - Measurable daily goals
# - Quick tips for immediate action
# - Relapse prevention strategies

# Be specific, practical, and encouraging."""

#     try:
#         plan_text = ask_ai(prompt)
#         db.save_recovery_plan(
#             session["user_id"],
#             session.get("latest_assessment_id"),
#             plan_text
#         )
#         return jsonify({"plan": plan_text})

#     except Exception as e:
#         return jsonify({"error": str(e)}), 500



@app.route("/generate_plan", methods=["POST"])
def generate_plan():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in"}), 401

    if not rag_coach and not groq_client:
        return jsonify({"error": "AI not configured"}), 503

    prediction = session.get("latest_prediction", "Moderate")
    user_data  = session.get("latest_user_data", {})

    try:
        if rag_coach:
            plan_text = rag_coach.generate_recovery_plan(
                user_id=session["user_id"],
                prediction=prediction,
                user_data=user_data
            )
        else:
            prompt = f"Create a 7-day recovery plan for {prediction} phone addiction. Screen time: {user_data.get('daily_total_screen_time_hours')}h"
            plan_text = ask_ai(prompt)

        db.save_recovery_plan(
            session["user_id"],
            session.get("latest_assessment_id"),
            plan_text
        )

        if rag_coach:
            rag_coach.store_recovery_plan(
                session["user_id"],
                session.get("latest_assessment_id"),
                plan_text
            )

        return jsonify({"plan": plan_text})

    except Exception as e:
        return jsonify({"error": str(e)}), 500




# @app.route("/chat", methods=["POST"])
# def chat():
#     if "user_id" not in session:
#         return jsonify({"error": "Not logged in"}), 401

#     if not groq_client:
#         return jsonify({"error": "AI not configured. Add GROQ_API_KEY to .env"}), 503

#     message   = request.json.get("message", "").strip()
#     addiction = session.get("latest_prediction", "Moderate")

#     if not message:
#         return jsonify({"error": "Empty message"}), 400

#     prompt = f"""You are a compassionate digital wellness coach helping someone with {addiction} phone addiction.

# User says: {message}

# Respond in 2-3 short paragraphs. Be empathetic, practical, and encouraging."""

#     try:
#         reply = ask_ai(prompt)
#         db.save_chat(session["user_id"], message, reply)
#         return jsonify({"reply": reply})

#     except Exception as e:
#         return jsonify({"error": str(e)}), 500


@app.route("/chat", methods=["POST"])
def chat():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in"}), 401
 
    if not rag_coach and not groq_client:
        return jsonify({"error": "AI not configured"}), 503
 
    message   = request.json.get("message", "").strip()
    addiction = session.get("latest_prediction", "Moderate")
 
    if not message:
        return jsonify({"error": "Empty message"}), 400
 
    try:
        # RAG chat — history-aware response
        if rag_coach:
            reply = rag_coach.chat(
                user_id=session["user_id"],
                message=message,
                addiction_level=addiction
            )
        else:
            # Fallback: normal Groq
            reply = ask_ai(f"Wellness coach helping with {addiction} addiction. User: {message}")
 
        db.save_chat(session["user_id"], message, reply)
        return jsonify({"reply": reply})
 
    except Exception as e:
        return jsonify({"error": str(e)}), 500


 # ----------------------------------------
# GOAL + STREAK ROUTES
# ----------------------------------------

@app.route("/progress")
def progress():
    if "user_id" not in session:
        return redirect(url_for("login"))
    
    goal        = db.get_active_goal(session["user_id"])
    streak_data = db.get_streak_data(session["user_id"])
    streak      = db.get_current_streak(session["user_id"])
    history     = db.get_user_history(session["user_id"], limit=7)

    return render_template("progress.html",
        username    = session.get("username", ""),
        goal        = goal,
        streak_data = streak_data,
        streak      = streak,
        history     = history)


@app.route("/set_goal", methods=["POST"])
def set_goal():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in"}), 401

    target = request.json.get("target_hours")
    if not target:
        return jsonify({"error": "Target required"}), 400

    db.set_goal(session["user_id"], float(target))
    return jsonify({"success": True, "target": target})


@app.route("/checkin", methods=["POST"])
def checkin():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in"}), 401

    screen_time = float(request.json.get("screen_time", 0))
    goal        = db.get_active_goal(session["user_id"])
    goal_met    = False

    if goal:
        goal_met = screen_time <= goal[1]

    db.save_checkin(session["user_id"], screen_time, goal_met)
    streak = db.get_current_streak(session["user_id"])

    return jsonify({
        "success":  True,
        "goal_met": goal_met,
        "streak":   streak
    })


# ============================================
# RUN
# ============================================
if __name__ == "__main__":
    import webbrowser
    print("🚀 Flask server starting...")
    print("   Open: http://127.0.0.1:5000")
    webbrowser.open("http://127.0.0.1:5000")
    app.run(debug=True, port=5000)