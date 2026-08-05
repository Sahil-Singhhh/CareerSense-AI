"""
Authentication Module for AI Resume Analyzer
Handles user registration, login authentication, password hashing,
password resets, and Streamlit session state authorization.
"""

import hashlib
import os
from typing import Optional, Dict, Any, Tuple
import streamlit as st
from database import Database


class AuthManager:
    """
    Handles user authentication operations, password hashing with salt,
    password recovery, and session state persistence in Streamlit.
    """

    def __init__(self, db: Optional[Database] = None):
        self.db = db if db else Database()

    @staticmethod
    def hash_password(password: str, salt: Optional[str] = None) -> str:
        """
        Hash password using SHA-256 with a unique per-user or deterministic salt.
        Returns format: salt$hash
        """
        if not salt:
            salt = os.urandom(16).hex()
        
        # Combine salt and password
        salted_pwd = (salt + password).encode('utf-8')
        pwd_hash = hashlib.sha256(salted_pwd).hexdigest()
        return f"{salt}${pwd_hash}"

    @staticmethod
    def verify_password(password: str, stored_hash: str) -> bool:
        """Verify candidate password against stored salt$hash format."""
        try:
            if "$" not in stored_hash:
                return False
            salt, orig_hash = stored_hash.split("$", 1)
            recalculated = AuthManager.hash_password(password, salt)
            return recalculated == stored_hash
        except Exception as e:
            print(f"Password verification error: {e}")
            return False

    def signup(self, username: str, email: str, password: str, confirm_password: str) -> Tuple[bool, str]:
        """Validate input and register a new user account."""
        username = username.strip()
        email = email.strip().lower()

        if not username or not email or not password:
            return False, "All fields are required!"

        if len(username) < 3:
            return False, "Username must be at least 3 characters long."

        if "@" not in email or "." not in email:
            return False, "Please enter a valid email address."

        if len(password) < 6:
            return False, "Password must be at least 6 characters long."

        if password != confirm_password:
            return False, "Passwords do not match!"

        # Check existing user
        if self.db.get_user_by_username(username):
            return False, "Username is already taken."

        if self.db.get_user_by_email(email):
            return False, "An account with this email already exists."

        # Hash password and store user
        hashed_pwd = self.hash_password(password)
        # First user is automatically assigned admin role for convenience
        all_users = self.db.get_all_users()
        role = "admin" if len(all_users) == 0 else "user"

        user_id = self.db.add_user(username=username, email=email, password_hash=hashed_pwd, role=role)

        if user_id:
            return True, f"Account created successfully! Log in to continue. ({'Admin Access Granted' if role == 'admin' else ''})"
        else:
            return False, "Database error during registration. Please try again."

    def login(self, username_or_email: str, password: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """Authenticate user login credentials."""
        identifier = username_or_email.strip()
        if not identifier or not password:
            return False, "Please enter both username/email and password.", None

        # Try fetching by username or email
        user = self.db.get_user_by_username(identifier)
        if not user:
            user = self.db.get_user_by_email(identifier)

        if not user:
            return False, "Invalid username/email or password.", None

        if self.verify_password(password, user["password_hash"]):
            # Set Streamlit session state
            st.session_state["logged_in"] = True
            st.session_state["user_id"] = user["id"]
            st.session_state["username"] = user["username"]
            st.session_state["email"] = user["email"]
            st.session_state["role"] = user["role"]
            st.session_state["user"] = user
            return True, f"Welcome back, {user['username']}!", user
        else:
            return False, "Invalid username/email or password.", None

    def reset_password(self, email: str, new_password: str, confirm_password: str) -> Tuple[bool, str]:
        """Reset forgotten password for an existing account."""
        email = email.strip().lower()
        if not email or not new_password:
            return False, "All fields are required."

        if len(new_password) < 6:
            return False, "New password must be at least 6 characters long."

        if new_password != confirm_password:
            return False, "New passwords do not match."

        user = self.db.get_user_by_email(email)
        if not user:
            return False, "No account found with this email address."

        new_hash = self.hash_password(new_password)
        success = self.db.update_user_password(user["id"], new_hash)

        if success:
            return True, "Password reset successfully! You can now log in with your new password."
        else:
            return False, "Failed to update password in database."

    @staticmethod
    def logout() -> None:
        """Clear user session state in Streamlit."""
        st.session_state["logged_in"] = False
        st.session_state["user_id"] = None
        st.session_state["username"] = None
        st.session_state["email"] = None
        st.session_state["role"] = None
        st.session_state["user"] = None

    @staticmethod
    def init_session_state() -> None:
        """Ensure default session state keys are initialized."""
        if "logged_in" not in st.session_state:
            st.session_state["logged_in"] = False
        if "user_id" not in st.session_state:
            st.session_state["user_id"] = None
        if "username" not in st.session_state:
            st.session_state["username"] = None
        if "email" not in st.session_state:
            st.session_state["email"] = None
        if "role" not in st.session_state:
            st.session_state["role"] = None
        if "user" not in st.session_state:
            st.session_state["user"] = None


if __name__ == "__main__":
    auth = AuthManager()
    print("AuthManager initialized successfully.")
