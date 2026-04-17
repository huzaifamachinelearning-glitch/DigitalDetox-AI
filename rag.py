"""
RAG.PY - Retrieval Augmented Generation
========================================
Ye file chatbot ko smart banati hai:
  1. User ki history ChromaDB mein store hoti hai
  2. Jab user chat kare — pehle relevant history dhundhte hain
  3. Phir us context ke saath Llama3 se response lete hain

Normal Chatbot:  User sawaal → AI jawab
RAG Chatbot:     User sawaal → DB se context nikalo → AI ko context + sawaal do → Smart jawab
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# LangChain imports
from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate
from langchain.schema import Document
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

load_dotenv()

# ============================================
# CONFIG
# ============================================
CHROMA_DIR = Path("chroma_db")   # vector database yahan store hogi
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# ============================================
# RAG CLASS
# ============================================
class RAGCoach:
    """
    RAG-based AI Wellness Coach
    
    Kaise kaam karta hai:
    1. User ki assessment history → ChromaDB mein store
    2. User sawaal kare → relevant docs dhundho
    3. Context + sawaal → Llama3 ko do
    4. Smart, personalized jawab milta hai
    """

    def __init__(self):
        # LLM setup — Groq + Llama3
        self.llm = ChatGroq(
            api_key=GROQ_API_KEY,
            model_name="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=1024,
        )

        # Embeddings — text ko numbers mein convert karta hai
        # HuggingFace ka free model use kar rahe hain
        print("⏳ Loading embedding model (first time takes 1-2 min)...")
        self.embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
            model_kwargs={"device": "cpu"},
        )
        print("✅ Embeddings ready!")

        # ChromaDB — vector database
        self.vectorstore = Chroma(
            collection_name="user_wellness_data",
            embedding_function=self.embeddings,
            persist_directory=str(CHROMA_DIR),
        )

        print("✅ RAG Coach initialized!")

    # ----------------------------------------
    # USER DATA STORE KARO
    # ----------------------------------------
    def store_assessment(self, user_id: int, prediction: str, user_data: dict, assessment_id: int):
        """
        Naya assessment ChromaDB mein store karo.
        Ye baad mein context ke liye use hoga.
        """
        # Document banao — ye ChromaDB mein jayega
        content = f"""
Assessment ID: {assessment_id}
Risk Level: {prediction}
Daily Screen Time: {user_data.get('daily_total_screen_time_hours', 'N/A')} hours
App Unlocks: {user_data.get('app_unlocks_count', 'N/A')} per day
Social Media: {user_data.get('social_media_usage_hours', 'N/A')} hours
Gaming: {user_data.get('gaming_usage_hours', 'N/A')} hours
Night Usage: {user_data.get('nighttime_usage_hours', 'N/A')} hours
Age Group: {user_data.get('age_group', 'N/A')}
Employment: {user_data.get('employment_status', 'N/A')}
        """.strip()

        doc = Document(
            page_content=content,
            metadata={
                "user_id":       str(user_id),
                "assessment_id": str(assessment_id),
                "prediction":    prediction,
                "type":          "assessment",
            }
        )

        self.vectorstore.add_documents([doc])
        print(f"✅ Assessment {assessment_id} stored in ChromaDB")

    def store_recovery_plan(self, user_id: int, assessment_id: int, plan_text: str):
        """Recovery plan ChromaDB mein store karo"""
        doc = Document(
            page_content=f"Recovery Plan for Assessment {assessment_id}:\n{plan_text}",
            metadata={
                "user_id":       str(user_id),
                "assessment_id": str(assessment_id),
                "type":          "recovery_plan",
            }
        )
        self.vectorstore.add_documents([doc])

    # ----------------------------------------
    # RELEVANT CONTEXT DHUNDHO
    # ----------------------------------------
    def get_context(self, user_id: int, query: str, k: int = 3) -> str:
        """
        User ki history mein se query se related content nikalo.
        k = kitne documents chahiye
        """
        try:
            # Sirf is user ke documents dhundho
            results = self.vectorstore.similarity_search(
                query,
                k=k,
                filter={"user_id": str(user_id)},
            )

            if not results:
                return "No previous assessment data found for this user."

            context_parts = []
            for doc in results:
                context_parts.append(doc.page_content)

            return "\n\n---\n\n".join(context_parts)

        except Exception as e:
            print(f"Context retrieval error: {e}")
            return "Unable to retrieve user history."

    # ----------------------------------------
    # RAG CHAT
    # ----------------------------------------
    def chat(self, user_id: int, message: str, addiction_level: str = "Moderate") -> str:
        """
        RAG-based chat:
        1. User history se context nikalo
        2. Context + message → Llama3
        3. Personalized response
        """

        # Step 1: Context retrieve karo
        context = self.get_context(user_id, message)

        # Step 2: Prompt banao with context
        prompt_template = ChatPromptTemplate.from_template("""
You are a compassionate digital wellness coach with access to the user's assessment history.

USER'S HISTORY & CONTEXT:
{context}

CURRENT ADDICTION LEVEL: {addiction_level}

USER'S MESSAGE: {message}

Instructions:
- Use the user's actual data from their history to give personalized advice
- If you see improvement in their data, acknowledge and celebrate it
- If data shows worsening, be gentle but motivating
- Give specific, actionable advice based on THEIR numbers
- Be warm, encouraging, and professional
- Keep response to 2-3 paragraphs

Response:""")

        # Step 3: LLM se response lo
        chain = prompt_template | self.llm

        response = chain.invoke({
            "context":        context,
            "addiction_level": addiction_level,
            "message":        message,
        })

        return response.content

    # ----------------------------------------
    # RAG RECOVERY PLAN
    # ----------------------------------------
    def generate_recovery_plan(self, user_id: int, prediction: str, user_data: dict) -> str:
        """
        RAG-based recovery plan:
        Previous plans + current data se personalized plan
        """

        # Previous plans se context nikalo
        context = self.get_context(user_id, "recovery plan screen time addiction", k=2)

        prompt_template = ChatPromptTemplate.from_template("""
You are a professional digital wellness coach creating a personalized 7-day recovery plan.

USER'S PREVIOUS DATA (if any):
{context}

CURRENT ASSESSMENT:
- Risk Level: {prediction}
- Daily Screen Time: {screen_time} hours
- App Unlocks: {app_unlocks} per day
- Social Media: {social_media} hours
- Age Group: {age_group}
- Employment: {employment}

Create a DETAILED 7-day recovery plan:
- Reference their specific numbers (screen time, app unlocks, etc.)
- If previous data exists, acknowledge their progress or setbacks
- Day-by-day breakdown with morning/afternoon/evening tasks
- Measurable daily goals with specific numbers
- Relapse prevention strategies
- Be encouraging and specific

Format it clearly with Day 1, Day 2, etc.""")

        chain = prompt_template | self.llm

        response = chain.invoke({
            "context":      context,
            "prediction":   prediction,
            "screen_time":  user_data.get("daily_total_screen_time_hours", "N/A"),
            "app_unlocks":  user_data.get("app_unlocks_count", "N/A"),
            "social_media": user_data.get("social_media_usage_hours", "N/A"),
            "age_group":    user_data.get("age_group", "N/A"),
            "employment":   user_data.get("employment_status", "N/A"),
        })

        return response.content


# ============================================
# SINGLETON — ek hi instance puri app mein
# ============================================
_rag_coach_instance = None

def get_rag_coach():
    """App mein sirf ek RAGCoach instance hoga"""
    global _rag_coach_instance
    if _rag_coach_instance is None:
        _rag_coach_instance = RAGCoach()
    return _rag_coach_instance


# ============================================
# TEST — python rag.py seedha run karo
# ============================================
if __name__ == "__main__":
    print("🧪 Testing RAG Coach...")

    coach = RAGCoach()

    # Test assessment store karo
    test_data = {
        "daily_total_screen_time_hours": 8,
        "app_unlocks_count": 120,
        "social_media_usage_hours": 4,
        "gaming_usage_hours": 1,
        "nighttime_usage_hours": 2,
        "age_group": "18-25",
        "employment_status": "Student",
    }

    coach.store_assessment(
        user_id=1,
        prediction="High",
        user_data=test_data,
        assessment_id=1
    )

    # Test chat
    print("\n💬 Testing RAG Chat...")
    response = coach.chat(
        user_id=1,
        message="How is my progress? What should I focus on?",
        addiction_level="High"
    )
    print(f"\nResponse:\n{response}")