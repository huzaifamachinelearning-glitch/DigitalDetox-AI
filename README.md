# 🧠 DigitalDetox AI — Phone Addiction Detection System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.9+-blue?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0-black?style=for-the-badge&logo=flask)
![LangChain](https://img.shields.io/badge/LangChain-RAG-green?style=for-the-badge)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-316192?style=for-the-badge&logo=postgresql)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-MLP-orange?style=for-the-badge&logo=scikit-learn)
![Groq](https://img.shields.io/badge/Groq-Llama3.3-purple?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

**An end-to-end AI-powered system to detect phone addiction levels and deliver personalized, context-aware recovery coaching.**

[Features](#-features) • [Tech Stack](#-tech-stack) • [Architecture](#-architecture) • [Setup](#-quick-start) • [API Docs](#-api-endpoints)

</div>

---

## 🎯 Project Overview

DigitalDetox AI is a **production-grade fullstack ML application** that combines a custom-trained neural network with a RAG-based conversational AI coach to help users understand and overcome smartphone addiction.

Unlike simple chatbot wrappers, this system:
- Trains a **custom MLP classifier** on 20,000 behavioral samples with **98.95% accuracy**
- Uses **Retrieval-Augmented Generation (RAG)** to deliver coaching grounded in each user's actual data
- Stores and retrieves user history via **ChromaDB vector database**
- Runs on a **Flask REST API** with a professional HTML/CSS/JS frontend
- Persists all data in **PostgreSQL** with proper relational schema
- Tracks user **goals and streaks** for long-term behavioral improvement

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **ML Addiction Detection** | MLP neural network classifies addiction as Low / Moderate / High |
| 🧠 **RAG AI Coach** | LangChain + ChromaDB retrieves user history before generating responses |
| 📋 **Personalized Recovery Plans** | 7-day plans generated using user's actual behavioral data |
| 💬 **Context-aware Chat** | AI remembers previous assessments and references real numbers |
| 🎯 **Goal Setting & Streaks** | Set daily screen time targets and track consistency |
| 📊 **Analytics Dashboard** | Track screen time trends and risk distribution over time |
| 📈 **Progress Tracking** | 30-day activity heatmap with goal vs actual comparison |
| 🔐 **Secure Authentication** | SHA-256 hashed passwords, Flask session management |
| 🗄️ **PostgreSQL Backend** | Production-grade relational database with foreign key constraints |

---

## 🛠️ Tech Stack

### Machine Learning
- **Scikit-learn** — MLP Classifier with GridSearchCV hyperparameter tuning
- **Pandas / NumPy** — Feature engineering and preprocessing
- **Custom Pipeline** — LabelEncoder, SimpleImputer, StandardScaler

### AI / LLM
- **LangChain** — RAG pipeline orchestration
- **Groq API (Llama 3.3-70B)** — Fast LLM inference
- **ChromaDB** — Vector database for semantic search
- **HuggingFace Embeddings** — `all-MiniLM-L6-v2` for document embedding

### Backend
- **Flask** — REST API with session management
- **PostgreSQL** — Primary database (psycopg2)
- **python-dotenv** — Environment configuration

### Frontend
- **HTML5 / CSS3 / JavaScript** — Custom dark purple theme UI
- **Google Fonts (Syne + DM Sans)** — Typography
- **Chart.js** — Analytics visualizations

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Browser (Client)                  │
│          HTML / CSS / JS — Dark Purple UI            │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP / fetch()
┌──────────────────────▼──────────────────────────────┐
│                  Flask REST API                      │
│                    app.py                            │
│   /api/predict  /generate_plan  /chat  /dashboard   │
└────────┬─────────────┬──────────────────────────────┘
         │             │
┌────────▼──────┐  ┌───▼──────────────────────────────┐
│  ML Pipeline  │  │         RAG Pipeline              │
│               │  │                                   │
│  MLP Model    │  │  User Query                       │
│  98.95% acc   │  │      ↓                            │
│  35 features  │  │  ChromaDB Similarity Search       │
│  20K samples  │  │      ↓                            │
└────────┬──────┘  │  Retrieved User History           │
         │         │      ↓                            │
         │         │  LangChain Prompt Template        │
         │         │      ↓                            │
         │         │  Groq (Llama 3.3-70B)             │
         │         │      ↓                            │
         │         │  Personalized Response            │
         │         └───────────────────────────────────┘
         │
┌────────▼──────────────────────────────────────────────┐
│                   PostgreSQL                           │
│  users │ assessments │ recovery_plans │ chat_history  │
│  goals │ streaks │ progress                           │
└───────────────────────────────────────────────────────┘
```

---

## 📊 Model Details

| Metric | Value |
|---|---|
| Algorithm | MLP Classifier (Neural Network) |
| Training Samples | 20,000 (synthetic, balanced) |
| Features | 35 behavioral metrics |
| Train Accuracy | **99.88%** |
| Test Accuracy | **98.95%** |
| F1-Score | **0.9895** |
| Precision | **0.9895** |
| Recall | **0.9895** |
| Optimization | GridSearchCV (3-fold CV) |
| Classes | Low / Moderate / High |

### Key Features Used
- Daily screen time, app unlocks, social media hours
- Gaming usage, night usage patterns
- Age group, employment status, gender
- Session duration, sessions per day, device type
- Productivity, entertainment, communication hours

---

## 🚀 Quick Start

### Prerequisites
```
Python 3.9+
PostgreSQL 14+
Groq API Key (free at console.groq.com)
```

### 1. Clone & Install
```bash
git clone https://github.com/huzaifamachinelearning-glitch/DigitalDetox-AI.git
cd DigitalDetox-AI
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
# Create .env file from example
cp .env.example .env
```

```env
# .env
GROQ_API_KEY=your_groq_api_key_here
DB_HOST=localhost
DB_PORT=5432
DB_NAME=phone_addiction_db
DB_USER=postgres
DB_PASSWORD=your_password
SECRET_KEY=your-secret-key
```

### 3. Setup Database
```bash
# Create PostgreSQL database
createdb phone_addiction_db

# Tables auto-created on first run
python database.py
```

### 4. Run
```bash
python app.py
# Opens automatically at: http://127.0.0.1:5000
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/predict` | Run ML prediction on user data |
| `POST` | `/generate_plan` | Generate RAG-based 7-day recovery plan |
| `POST` | `/chat` | Context-aware AI coach chat |
| `POST` | `/set_goal` | Set daily screen time goal |
| `POST` | `/checkin` | Daily check-in with actual screen time |
| `GET` | `/dashboard` | User assessment history |
| `GET` | `/analytics` | Trend charts and risk distribution |
| `GET` | `/progress` | Goals, streaks and 30-day heatmap |

### Example — Prediction Request
```json
POST /api/predict
{
  "screen_time": 8.5,
  "app_unlocks": 120,
  "social_media": 4.0,
  "gaming": 1.5,
  "night_usage": 2.0,
  "age_group": "18-25",
  "gender": "Male",
  "employment": "Student"
}
```

### Example — Prediction Response
```json
{
  "prediction": "High",
  "probabilities": {
    "Low": 5.2,
    "Moderate": 18.3,
    "High": 76.5
  },
  "assessment_id": 42
}
```

---

## 🗄️ Database Schema

```sql
users          → user_id, username, password_hash, email, created_at
assessments    → assessment_id, user_id, prediction, confidence, screen_time, ...
recovery_plans → plan_id, user_id, assessment_id, plan_text, created_at
chat_history   → chat_id, user_id, message, response, timestamp
goals          → goal_id, user_id, target_hours, created_at, is_active
streaks        → streak_id, user_id, checkin_date, screen_time, goal_met
progress       → progress_id, user_id, date, screen_time, goal_achieved
```

---

## 📁 Project Structure

```
DigitalDetox-AI/
├── app.py                     # Flask server — all routes
├── database.py                # PostgreSQL handler
├── rag.py                     # RAG pipeline — LangChain + ChromaDB
├── .env                       # API keys (not committed)
├── .env.example               # Environment template
├── requirements.txt           # Dependencies
├── README.md                  # Documentation
│
├── models/
│   ├── mlp_addiction_classifier.pkl
│   ├── preprocessing_pipeline.pkl
│   └── model_metadata.json
│
├── templates/
│   ├── base.html              # Shared layout + sidebar
│   ├── login.html             # Auth page
│   ├── dashboard.html         # Overview + history
│   ├── assessment.html        # ML prediction form
│   ├── recovery.html          # AI recovery plan
│   ├── chat.html              # RAG coach chat
│   ├── analytics.html         # Charts + trends
│   └── progress.html          # Goals + streaks + heatmap
│
├── static/                    # CSS/JS assets
├── data/                      # Training dataset
├── chroma_db/                 # Vector database (auto-generated)
├── reports/                   # Confusion matrix + evaluation
│
├── Model_training.ipynb       # ML training notebook
├── Dataset.ipynb              # Dataset creation
└── ydataprofilling_EDA.ipynb  # Exploratory data analysis
```

---

## 🎓 Key Implementation Highlights

### 1. RAG Pipeline
User assessments are embedded using `all-MiniLM-L6-v2` and stored in ChromaDB. On each chat request, semantically similar past assessments are retrieved and injected into the LLM prompt — enabling truly personalized responses grounded in the user's own data.

### 2. Custom ML Pipeline
Rather than using AutoML, the entire preprocessing pipeline (imputation, encoding, scaling) was built manually and serialized with the model — ensuring consistent inference between training and production.

### 3. SQLite → PostgreSQL Migration
Migrated from file-based SQLite to PostgreSQL with proper foreign key constraints, SERIAL primary keys, and RETURNING clauses — reflecting production database practices.

### 4. Streamlit → Flask Migration
Rebuilt the entire frontend from Streamlit to a custom Flask + HTML/CSS/JS stack — separating concerns between API layer and presentation layer.

### 5. Goal Setting & Streak System
Users can set daily screen time targets. Each daily check-in is tracked, and consecutive goal-met days build a streak — driving long-term behavioral change through gamification.

---

## 👨‍💻 Author

**Mohammad Huzaifa**
- GitHub: [huzaifamachinelearning-glitch](https://github.com/huzaifamachinelearning-glitch)
- Email: mohammadhuzaifaansari92@gmail.com

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">
⭐ Star this repo if you find it helpful!
</div>