"""
Database Layer for AI Resume Analyzer
Provides SQLite database schema setup, user management, resume tracking,
analysis persistence, and admin analytics methods using OOP design.
"""

import os
import sqlite3
import json
from datetime import datetime
from typing import Optional, Dict, List, Any, Tuple


class Database:
    """
    SQLite Database Manager for AI Resume Analyzer.
    Handles user authentication storage, uploaded resume records,
    ATS/AI analysis results, and admin dashboard statistics.
    """

    def __init__(self, db_path: str = os.path.join("database", "resume_analyzer.db")):
        self.db_path = db_path
        # Ensure database directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        """Create and return a SQLite database connection with row factory enabled."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        """Initialize all database tables if they do not exist."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                # 1. Users Table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        email TEXT UNIQUE NOT NULL,
                        password_hash TEXT NOT NULL,
                        role TEXT DEFAULT 'user',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                # 2. Resumes Table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS resumes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        filename TEXT NOT NULL,
                        file_path TEXT NOT NULL,
                        file_type TEXT NOT NULL,
                        file_size INTEGER NOT NULL,
                        parsed_json TEXT,
                        upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                    )
                """)

                # 3. Analysis Results Table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS analysis_results (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        resume_id INTEGER NOT NULL,
                        user_id INTEGER NOT NULL,
                        target_role TEXT NOT NULL,
                        ats_score REAL NOT NULL,
                        breakdown_json TEXT,
                        ai_review_json TEXT,
                        recommendations_json TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (resume_id) REFERENCES resumes (id) ON DELETE CASCADE,
                        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                    )
                """)

                # 4. Admin Logs Table
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS admin_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        action TEXT NOT NULL,
                        details TEXT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                conn.commit()
        except sqlite3.Error as e:
            print(f"Database initialization error: {e}")
            raise

    # ================= USER OPERATIONS =================

    def add_user(self, username: str, email: str, password_hash: str, role: str = "user") -> Optional[int]:
        """Insert a new user into the database."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
                    (username.strip(), email.strip().lower(), password_hash, role)
                )
                conn.commit()
                return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None  # Username or Email already exists
        except sqlite3.Error as e:
            print(f"Error adding user: {e}")
            return None

    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Retrieve user details by username."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM users WHERE username = ?", (username.strip(),))
                row = cursor.fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"Error fetching user by username: {e}")
            return None

    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Retrieve user details by email."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),))
                row = cursor.fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"Error fetching user by email: {e}")
            return None

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve user details by user ID."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, username, email, role, created_at FROM users WHERE id = ?", (user_id,))
                row = cursor.fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"Error fetching user by id: {e}")
            return None

    def update_user_password(self, user_id: int, new_password_hash: str) -> bool:
        """Update password hash for a specific user."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_password_hash, user_id))
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Error updating password: {e}")
            return False

    def get_all_users(self) -> List[Dict[str, Any]]:
        """Retrieve list of all registered users (for Admin panel)."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT u.id, u.username, u.email, u.role, u.created_at, 
                           COUNT(r.id) as total_resumes
                    FROM users u
                    LEFT JOIN resumes r ON u.id = r.user_id
                    GROUP BY u.id
                    ORDER BY u.created_at DESC
                """)
                rows = cursor.fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"Error fetching all users: {e}")
            return []

    # ================= RESUME OPERATIONS =================

    def save_resume(self, user_id: int, filename: str, file_path: str, file_type: str, file_size: int, parsed_data: Dict[str, Any]) -> Optional[int]:
        """Save uploaded resume details and extracted JSON payload."""
        try:
            parsed_json_str = json.dumps(parsed_data, default=str)
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO resumes (user_id, filename, file_path, file_type, file_size, parsed_json)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (user_id, filename, file_path, file_type, file_size, parsed_json_str))
                conn.commit()
                return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Error saving resume: {e}")
            return None

    def get_resume_by_id(self, resume_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve resume record and parse JSON data."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM resumes WHERE id = ?", (resume_id,))
                row = cursor.fetchone()
                if row:
                    res = dict(row)
                    if res.get("parsed_json"):
                        try:
                            res["parsed_data"] = json.loads(res["parsed_json"])
                        except json.JSONDecodeError:
                            res["parsed_data"] = {}
                    return res
                return None
        except sqlite3.Error as e:
            print(f"Error fetching resume: {e}")
            return None

    def get_user_resumes(self, user_id: int) -> List[Dict[str, Any]]:
        """Fetch all resumes uploaded by a specific user."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT r.*, a.ats_score, a.target_role, a.created_at as analysis_time
                    FROM resumes r
                    LEFT JOIN analysis_results a ON r.id = a.resume_id
                    WHERE r.user_id = ?
                    ORDER BY r.upload_time DESC
                """, (user_id,))
                rows = cursor.fetchall()
                result = []
                for row in rows:
                    item = dict(row)
                    if item.get("parsed_json"):
                        try:
                            item["parsed_data"] = json.loads(item["parsed_json"])
                        except Exception:
                            item["parsed_data"] = {}
                    result.append(item)
                return result
        except sqlite3.Error as e:
            print(f"Error fetching user resumes: {e}")
            return []

    def get_all_resumes(self) -> List[Dict[str, Any]]:
        """Retrieve all resumes uploaded across system (Admin view)."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT r.id, r.filename, r.file_type, r.file_size, r.upload_time,
                           u.username, u.email, a.ats_score, a.target_role
                    FROM resumes r
                    JOIN users u ON r.user_id = u.id
                    LEFT JOIN analysis_results a ON r.id = a.resume_id
                    ORDER BY r.upload_time DESC
                """)
                return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            print(f"Error fetching all resumes: {e}")
            return []

    # ================= ANALYSIS RESULTS OPERATIONS =================

    def save_analysis(self, resume_id: int, user_id: int, target_role: str, ats_score: float, breakdown: Dict[str, Any], ai_review: Dict[str, Any], recommendations: Dict[str, Any]) -> Optional[int]:
        """Save calculated ATS analysis score and detailed breakdown dicts."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO analysis_results (resume_id, user_id, target_role, ats_score, breakdown_json, ai_review_json, recommendations_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    resume_id,
                    user_id,
                    target_role,
                    float(ats_score),
                    json.dumps(breakdown, default=str),
                    json.dumps(ai_review, default=str),
                    json.dumps(recommendations, default=str)
                ))
                conn.commit()
                return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Error saving analysis: {e}")
            return None

    def get_analysis_by_resume_id(self, resume_id: int) -> Optional[Dict[str, Any]]:
        """Get the analysis results corresponding to a resume."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM analysis_results WHERE resume_id = ? ORDER BY created_at DESC LIMIT 1", (resume_id,))
                row = cursor.fetchone()
                if row:
                    item = dict(row)
                    item["breakdown"] = json.loads(item.get("breakdown_json") or "{}")
                    item["ai_review"] = json.loads(item.get("ai_review_json") or "{}")
                    item["recommendations"] = json.loads(item.get("recommendations_json") or "{}")
                    return item
                return None
        except sqlite3.Error as e:
            print(f"Error fetching analysis: {e}")
            return None

    # ================= ADMIN ANALYTICS =================

    def get_admin_stats(self) -> Dict[str, Any]:
        """Generate high-level metrics for admin dashboard."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute("SELECT COUNT(*) FROM users")
                total_users = cursor.fetchone()[0]

                cursor.execute("SELECT COUNT(*) FROM resumes")
                total_uploads = cursor.fetchone()[0]

                cursor.execute("SELECT AVG(ats_score) FROM analysis_results")
                avg_ats_raw = cursor.fetchone()[0]
                avg_ats_score = round(avg_ats_raw, 1) if avg_ats_raw is not None else 0.0

                cursor.execute("""
                    SELECT target_role, COUNT(*) as count 
                    FROM analysis_results 
                    GROUP BY target_role 
                    ORDER BY count DESC 
                    LIMIT 5
                """)
                top_roles = [dict(row) for row in cursor.fetchall()]

                return {
                    "total_users": total_users,
                    "total_uploads": total_uploads,
                    "avg_ats_score": avg_ats_score,
                    "top_requested_roles": top_roles
                }
        except sqlite3.Error as e:
            print(f"Error fetching admin stats: {e}")
            return {"total_users": 0, "total_uploads": 0, "avg_ats_score": 0.0, "top_requested_roles": []}

    def log_admin_action(self, user_id: Optional[int], action: str, details: str = "") -> bool:
        """Log administrative or critical operations into audit log."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO admin_logs (user_id, action, details) VALUES (?, ?, ?)", (user_id, action, details))
                conn.commit()
                return True
        except sqlite3.Error as e:
            print(f"Error logging admin action: {e}")
            return False


if __name__ == "__main__":
    db = Database()
    print("Database initialized successfully at:", db.db_path)
