import json
import os
from datetime import datetime
import streamlit as st

LOGS_FILE = "data/access_logs.json"
USERS_FILE = "data/users.json"

def log_event(username, resource, action, status="success"):
    if not os.path.exists(LOGS_FILE):
        with open(LOGS_FILE, "w") as f:
            json.dump([], f)
            
    with open(LOGS_FILE, "r") as f:
        logs = json.load(f)
        
    logs.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "username": username,
        "resource": resource,
        "action": action,
        "status": status
    })
    
    with open(LOGS_FILE, "w") as f:
        json.dump(logs, f, indent=4)

def get_logs():
    if not os.path.exists(LOGS_FILE):
        return []
    with open(LOGS_FILE, "r") as f:
        return json.load(f)

def revoke_user_access(username):
    from auth_manager import load_users, save_users
    users = load_users()
    for user in users:
        if user["username"] == username:
            user["status"] = "blocked"
            break
    save_users(users)
    log_event("admin", f"user:{username}", "revoke", "success")

def grant_user_access(username):
    from auth_manager import load_users, save_users
    users = load_users()
    for user in users:
        if user["username"] == username:
            user["status"] = "active"
            break
    save_users(users)
    log_event("admin", f"user:{username}", "grant", "success")

def delete_user(username):
    from auth_manager import load_users, save_users
    users = load_users()
    users = [u for u in users if u["username"] != username]
    save_users(users)
    log_event("admin", f"user:{username}", "delete", "success")
