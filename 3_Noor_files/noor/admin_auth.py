"""Admin login  |  Owner: Noor

Admin class (encapsulation: the password hash is private) and the login screen.
Default login for the demo:  username = admin   password = admin123
"""
import hashlib

import streamlit as st


class Admin:
    def __init__(self, username, password_hash):
        self.username = username
        self.__password_hash = password_hash   # private: never exposed directly

    @staticmethod
    def hash_password(password):
        """Store/compare hashes, never the plain password."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def check_login(self, username, password):
        return (username == self.username
                and self.hash_password(password) == self.__password_hash)


DEFAULT_ADMIN = Admin("admin", Admin.hash_password("admin123"))


def render_login():
    """Show the login form. Returns True when the admin is logged in."""
    if st.session_state.get("admin_logged_in"):
        if st.sidebar.button("Log out"):
            st.session_state["admin_logged_in"] = False
            st.rerun()
        return True

    st.subheader("🔒 Admin login")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in")
    if submitted:
        if DEFAULT_ADMIN.check_login(username, password):
            st.session_state["admin_logged_in"] = True
            st.rerun()
        else:
            st.error("Wrong username or password.")
    return False
