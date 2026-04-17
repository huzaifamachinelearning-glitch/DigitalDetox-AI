<!-- # 📱 Phone Addiction Detection System

AI-powered system to detect phone addiction levels and generate personalized recovery plans.

![Python](https://img.shields.io/badge/Python-3.9-blue)
![ML](https://img.shields.io/badge/ML-Scikit--learn-orange)
![AI](https://img.shields.io/badge/AI-Google%20Gemini-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🎯 Features

- 🤖 **AI-Powered Detection**: MLP neural network with 87% accuracy
- 💬 **Intelligent Chatbot**: Conversational AI wellness coach
- 📊 **Progress Tracking**: Monitor improvement over time
- 🔐 **Secure Authentication**: User accounts with encrypted passwords
- 📋 **Personalized Plans**: 7-day recovery plans tailored to you
- 📈 **Analytics Dashboard**: Visualize your digital wellness journey

## 🚀 Quick Start
```bash
# Clone repository
git clone https://github.com/yourusername/phone-addiction-detector.git
cd phone-addiction-detector

# Install dependencies
pip install -r requirements.txt

# Set up API key
echo 'GEMINI_API_KEY="your_key"' > .streamlit/secrets.toml

# Run application
streamlit run production_app.py
```

## 📊 Demo

![Demo GIF](demo.gif)

## 🛠️ Tech Stack

- **Machine Learning**: Scikit-learn (MLP Classifier)
- **Backend**: Flask REST API
- **Frontend**: Streamlit
- **Database**: SQLite
- **AI**: Google Gemini API
- **Deployment**: Streamlit Cloud, Render

## 📖 Documentation

- [Setup Guide](SETUP.md)
- [API Documentation](API_DOCS.md)
- [Contributing Guidelines](CONTRIBUTING.md)

## 🎓 Key Metrics

- **Dataset**: 20,000 samples
- **Features**: 35 behavioral metrics
- **Accuracy**: 87.5%
- **F1-Score**: 0.86

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

## 👨‍💻 Author

**Your Name**
- GitHub: [MOHAMMAD HUZAIFA](https://github.com/yourusername)
- LinkedIn: [Your LinkedIn](https://linkedin.com/in/yourprofile)
- Email: mohammadhuzaifaansari92@gmail.com

## 🙏 Acknowledgments

- Google Gemini for AI capabilities
- Scikit-learn for ML framework
- Streamlit for amazing UI

---

⭐ **Star this repo if you find it helpful!** -->


# 📱 PhoneGuard AI — Phone Addiction Detection System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.9+-blue?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0-black?style=for-the-badge&logo=flask)
![LangChain](https://img.shields.io/badge/LangChain-RAG-green?style=for-the-badge)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-316192?style=for-the-badge&logo=postgresql)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-MLP-orange?style=for-the-badge&logo=scikit-learn)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

**An end-to-end AI-powered system to detect phone addiction levels and deliver personalized, context-aware recovery coaching.**

[Features](#-features) • [Tech Stack](#-tech-stack) • [Architecture](#-architecture) • [Setup](#-quick-start) • [API Docs](#-api-endpoints)

</div>

---

## 🎯 Project Overview

PhoneGuard AI is a **production-grade fullstack ML application** that combines a custom-trained neural network with a RAG-based conversational AI coach to help users understand and overcome smartphone addiction.

Unlike simple chatbot wrappers, this system:
- Trains a **custom MLP classifier** on 20,000 behavioral samples
- Uses **Retrieval-Augmented Generation (RAG)** to deliver coaching grounded in each user's actual data
- Stores and retrieves user history via **ChromaDB vector database**
- Runs on a **Flask REST API** with a professional HTML/CSS/JS frontend
- Persists all data in **PostgreSQL** with proper relational schema

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **ML Addiction Detection** | MLP neural network classifies addiction as Low / Moderate / High |
| 🧠 **RAG AI Coach** | LangChain + ChromaDB retrieves user history before generating responses |
| 📋 **Personalized Recovery Plans** | 7-day plans generated using user's actual behavioral data |
| 💬 **Context-aware Chat** | AI remembers previous assessments and references real numbers |
| 📊 **Analytics Dashboard** | Track screen time trends and risk distribution over time |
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
- **HTML5 / CSS3 / JavaScript** — Custom dark theme UI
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
│  87% accuracy │  │      ↓                            │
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
│  users  │  assessments  │  recovery_plans  │  chats   │
└───────────────────────────────────────────────────────┘
```

---

## 📊 Model Details

| Metric | Value |
|---|---|
| Algorithm | MLP Classifier (Neural Network) |
| Training Samples | 20,000 (synthetic, balanced) |
| Features | 35 behavioral metrics |
| Accuracy | **87.5%** |
| F1-Score | **0.86** |
| Optimization | GridSearchCV (5-fold CV) |
| Classes | Low / Moderate / High |

### Key Features Used
- Daily screen time, app unlocks, social media hours
- Gaming usage, night usage patterns
- Age group, employment status, gender
- Session duration, sessions per day, device type

---

## 🚀 Quick Start

### Prerequisites
```
Python 3.9+
PostgreSQL 14+
```

### 1. Clone & Install
```bash
git clone https://github.com/yourusername/phoneguard-ai.git
cd phoneguard-ai
pip install -r requirements.txt
```

### 2. Configure Environment
```bash
# Create .env file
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
# Open: http://127.0.0.1:5000
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/predict` | Run ML prediction on user data |
| `POST` | `/generate_plan` | Generate RAG-based 7-day recovery plan |
| `POST` | `/chat` | Context-aware AI coach chat |
| `GET` | `/dashboard` | User assessment history |
| `GET` | `/analytics` | Trend charts and risk distribution |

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
progress       → progress_id, user_id, date, screen_time, goal_achieved
chat_history   → chat_id, user_id, message, response, timestamp
```

---

## 📁 Project Structure

```
phoneguard-ai/
├── app.py                    # Flask server — all routes
├── database.py               # PostgreSQL handler
├── rag.py                    # RAG pipeline — LangChain + ChromaDB
├── .env                      # API keys (not committed)
├── requirements.txt
├── models/
│   ├── mlp_addiction_classifier.pkl
│   └── preprocessing_pipeline.pkl
├── templates/
│   ├── base.html             # Shared layout + sidebar
│   ├── login.html            # Auth page
│   ├── dashboard.html        # Overview + history
│   ├── assessment.html       # ML prediction form
│   ├── recovery.html         # AI recovery plan
│   ├── chat.html             # RAG coach chat
│   └── analytics.html        # Charts + trends
├── static/
│   └── (CSS + JS assets)
├── data/                     # Training dataset
├── chroma_db/                # Vector database (auto-generated)
├── Model_training.ipynb      # ML training notebook
└── ydataprofilling_EDA.ipynb # Exploratory data analysis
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

---

## 👨‍💻 Author

**Mohammad Huzaifa**
- GitHub: [github.com/yourusername](https://github.com/yourusername)
- LinkedIn: [linkedin.com/in/yourprofile](https://linkedin.com/in/yourprofile)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">
⭐ Star this repo if you find it helpful!
</div>