"""
DATABASE.PY - PostgreSQL Version
=================================
SQLite se PostgreSQL migration
Sirf ye file replace karni hai project mein
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import hashlib
import os
from dotenv import load_dotenv

load_dotenv()

# ============================================
# CONNECTION CONFIG
# ============================================
DB_CONFIG = {
    "host":     os.getenv("DB_HOST", "localhost"),
    "port":     os.getenv("DB_PORT", "5432"),
    "dbname":   os.getenv("DB_NAME", "phone_addiction_db"),
    "user":     os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
}


# ============================================
# DATABASE CLASS
# ============================================
class Database:
    """
    PostgreSQL database handler.
    SQLite se sirf 3 cheezein badli hain:
      1. sqlite3  ->  psycopg2
      2. ?        ->  %s  (placeholders)
      3. lastrowid -> RETURNING id
    Baaki sab same hai!
    """

    def __init__(self):
        self.config = DB_CONFIG
        self.init_db()

    def get_connection(self):
        """PostgreSQL connection return karo"""
        return psycopg2.connect(**self.config)

    def init_db(self):
        """Saari tables banao agar exist nahi karti"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id   SERIAL PRIMARY KEY,
                username  TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email     TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Assessments table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS assessments (
                assessment_id  SERIAL PRIMARY KEY,
                user_id        INTEGER REFERENCES users(user_id),
                prediction     TEXT NOT NULL,
                confidence     REAL,
                screen_time    REAL,
                app_unlocks    INTEGER,
                social_media_hours REAL,
                assessment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Recovery plans table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recovery_plans (
                plan_id       SERIAL PRIMARY KEY,
                user_id       INTEGER REFERENCES users(user_id),
                assessment_id INTEGER REFERENCES assessments(assessment_id),
                plan_text     TEXT,
                created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Progress tracking table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS progress (
                progress_id  SERIAL PRIMARY KEY,
                user_id      INTEGER REFERENCES users(user_id),
                date         DATE NOT NULL,
                screen_time  REAL,
                app_unlocks  INTEGER,
                goal_achieved BOOLEAN,
                notes        TEXT
            )
        """)

        # Chat history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                chat_id    SERIAL PRIMARY KEY,
                user_id    INTEGER REFERENCES users(user_id),
                message    TEXT,
                response   TEXT,
                timestamp  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Goals table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                goal_id      SERIAL PRIMARY KEY,
                user_id      INTEGER REFERENCES users(user_id),
                target_hours REAL NOT NULL,
                created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active    BOOLEAN DEFAULT TRUE
            )
        """)

        # Streaks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS streaks (
                streak_id    SERIAL PRIMARY KEY,
                user_id      INTEGER REFERENCES users(user_id),
                checkin_date DATE NOT NULL,
                screen_time  REAL,
                goal_met     BOOLEAN DEFAULT FALSE,
                UNIQUE(user_id, checkin_date)
            )
        """)

        conn.commit()  # ← ye pehle se hai

        conn.commit()
        cursor.close()
        conn.close()
        print("✅ PostgreSQL tables ready!")

    # ----------------------------------------
    # USER FUNCTIONS
    # ----------------------------------------
    def create_user(self, username, password, email=None):
        """Naya user banao. Success pe user_id return karo, duplicate pe None."""
        conn = self.get_connection()
        cursor = conn.cursor()
        password_hash = hashlib.sha256(password.encode()).hexdigest()

        try:
            # RETURNING id — PostgreSQL ka feature, SQLite mein nahi hota
            cursor.execute("""
                INSERT INTO users (username, password_hash, email)
                VALUES (%s, %s, %s)
                RETURNING user_id
            """, (username, password_hash, email))

            user_id = cursor.fetchone()[0]
            conn.commit()
            return user_id

        except psycopg2.errors.UniqueViolation:
            # Username already exists
            conn.rollback()
            return None

        finally:
            cursor.close()
            conn.close()

    def verify_user(self, username, password):
        """Username + password check karo. Sahi ho to user_id return karo."""
        conn = self.get_connection()
        cursor = conn.cursor()
        password_hash = hashlib.sha256(password.encode()).hexdigest()

        cursor.execute("""
            SELECT user_id FROM users
            WHERE username = %s AND password_hash = %s
        """, (username, password_hash))

        result = cursor.fetchone()
        cursor.close()
        conn.close()

        return result[0] if result else None

    # ----------------------------------------
    # ASSESSMENT FUNCTIONS
    # ----------------------------------------
    def save_assessment(self, user_id, prediction, confidence, user_data):
        """Assessment save karo aur naya assessment_id return karo."""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO assessments
                (user_id, prediction, confidence, screen_time, app_unlocks, social_media_hours)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING assessment_id
        """, (
            user_id,
            prediction,
            confidence,
            user_data.get("daily_total_screen_time_hours", 0),
            user_data.get("app_unlocks_count", 0),
            user_data.get("social_media_usage_hours", 0),
        ))

        assessment_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()

        return assessment_id

    def get_user_history(self, user_id, limit=10):
        """User ki assessment history nikalo (latest pehle)."""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT prediction, confidence, screen_time, assessment_date
            FROM assessments
            WHERE user_id = %s
            ORDER BY assessment_date DESC
            LIMIT %s
        """, (user_id, limit))

        results = cursor.fetchall()
        cursor.close()
        conn.close()

        return results

    # ----------------------------------------
    # RECOVERY PLAN FUNCTIONS
    # ----------------------------------------
    def save_recovery_plan(self, user_id, assessment_id, plan_text):
        """Recovery plan save karo."""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO recovery_plans (user_id, assessment_id, plan_text)
            VALUES (%s, %s, %s)
        """, (user_id, assessment_id, plan_text))

        conn.commit()
        cursor.close()
        conn.close()

    # ----------------------------------------
    # CHAT FUNCTIONS
    # ----------------------------------------
    def save_chat(self, user_id, message, response):
        """Chat message + response save karo."""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO chat_history (user_id, message, response)
            VALUES (%s, %s, %s)
        """, (user_id, message, response))

        conn.commit()
        cursor.close()
        conn.close()

    def get_chat_history(self, user_id, limit=20):
        """User ki chat history nikalo (oldest pehle for display)."""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT message, response, timestamp
            FROM chat_history
            WHERE user_id = %s
            ORDER BY timestamp DESC
            LIMIT %s
        """, (user_id, limit))

        results = cursor.fetchall()
        cursor.close()
        conn.close()

        return list(reversed(results))

    # ----------------------------------------
    # GOAL FUNCTIONS
    # ----------------------------------------
    def set_goal(self, user_id, target_hours):
        """User ka goal set karo"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Purana goal deactivate karo
        cursor.execute("""
            UPDATE goals SET is_active = FALSE
            WHERE user_id = %s
        """, (user_id,))

        # Naya goal set karo
        cursor.execute("""
            INSERT INTO goals (user_id, target_hours)
            VALUES (%s, %s)
            RETURNING goal_id
        """, (user_id, target_hours))

        goal_id = cursor.fetchone()[0]
        conn.commit()
        cursor.close()
        conn.close()
        return goal_id

    def get_active_goal(self, user_id):
        """User ka active goal nikalo"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT goal_id, target_hours, created_at
            FROM goals
            WHERE user_id = %s AND is_active = TRUE
            ORDER BY created_at DESC
            LIMIT 1
        """, (user_id,))

        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result

    # ----------------------------------------
    # STREAK FUNCTIONS
    # ----------------------------------------
    def save_checkin(self, user_id, screen_time, goal_met):
        """Daily check-in save karo"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO streaks (user_id, checkin_date, screen_time, goal_met)
            VALUES (%s, CURRENT_DATE, %s, %s)
            ON CONFLICT (user_id, checkin_date)
            DO UPDATE SET screen_time = %s, goal_met = %s
        """, (user_id, screen_time, goal_met, screen_time, goal_met))

        conn.commit()
        cursor.close()
        conn.close()

    def get_streak_data(self, user_id):
        """User ki streak data nikalo"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT checkin_date, screen_time, goal_met
            FROM streaks
            WHERE user_id = %s
            ORDER BY checkin_date DESC
            LIMIT 30
        """, (user_id,))

        results = cursor.fetchall()
        cursor.close()
        conn.close()
        return results

    def get_current_streak(self, user_id):
        """Kitne consecutive days goal meet kiya"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT checkin_date, goal_met
            FROM streaks
            WHERE user_id = %s
            ORDER BY checkin_date DESC
        """, (user_id,))

        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        # Consecutive streak count karo
        streak = 0
        from datetime import date, timedelta
        expected = date.today()

        for row in rows:
            if row[0] == expected and row[1]:
                streak += 1
                expected -= timedelta(days=1)
            else:
                break

        return streak


# ============================================
# CONNECTION TEST — seedha run karo: python database.py
# ============================================
if __name__ == "__main__":
    print("🔌 PostgreSQL connection test...")
    try:
        db = Database()
        print("✅ Connection successful!")
        print(f"   Host: {DB_CONFIG['host']}")
        print(f"   DB:   {DB_CONFIG['dbname']}")
        print("   Tables created/verified ✅")
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("\nCheck karo:")
        print("  1. PostgreSQL service chal raha hai?")
        print("  2. .env mein DB_PASSWORD sahi hai?")
        print("  3. phone_addiction_db database bana hai PgAdmin mein?")
