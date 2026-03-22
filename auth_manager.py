import json
import streamlit as st
import os

USERS_FILE = "data/users.json"

def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

def authenticate(username, password):
    users = load_users()
    for user in users:
        if user["username"] == username and user["password"] == password:
            if user["status"] == "blocked":
                return None, "User is blocked"
            return user, None
    return None, "Invalid username or password"

def logout():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()

def get_user_status(username):
    users = load_users()
    for user in users:
        if user["username"] == username:
            return user["status"]
    return None
