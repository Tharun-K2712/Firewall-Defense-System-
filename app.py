import streamlit as st
import pandas as pd
import auth_manager
import access_manager
import ai_security_engine
from datetime import datetime

# Set Page Config
st.set_page_config(page_title="AI IAM Security System", page_icon="🔐", layout="wide")

# Session State Initialization
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
    st.session_state["user_info"] = None

def login_ui():
    st.title("🔐 AI Identity & Access Management")
    st.markdown("---")
    
    col1, col2 = st.columns([1, 1])
    with col1:
        st.subheader("Login to your Workspace")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        
        if st.button("Login"):
            user, error = auth_manager.authenticate(username, password)
            if user:
                st.session_state["authenticated"] = True
                st.session_state["user_info"] = user
                access_manager.log_event(username, "login_portal", "login", "success")
                st.success(f"Welcome, {username}!")
                st.rerun()
            else:
                access_manager.log_event(username if username else "unknown", "login_portal", "login", "failed")
                st.error(error)
                
    with col2:
        st.image("https://img.icons8.com/clouds/200/000000/lock-landscape.png")
        st.info("System Administrators: Use your primary credentials. \n\nTemporary Users: Use the guest credentials provided by the admin.")

def admin_dashboard():
    st.sidebar.title(f"🛡️ Admin Panel")
    st.sidebar.write(f"Logged in as: **{st.session_state['user_info']['username']}**")
    if st.sidebar.button("Logout"):
        auth_manager.logout()
        
    st.title("System Administrator Dashboard")
    
    tab1, tab2, tab3, tab4 = st.tabs(["👥 User Management", "📋 Access Logs", "🤖 AI Security Insights", "🔑 Credential Vault"])
    
    with tab1:
        st.subheader("Regulate User Access")
        users = auth_manager.load_users()
        df_users = pd.DataFrame(users)
        st.table(df_users[["username", "role", "status", "access"]])
        
        col1, col2, col3 = st.columns(3)
        with col1:
            target_user = st.selectbox("Select User to Revoke Access", [u["username"] for u in users if u["role"] != "admin"])
            if st.button("🚫 Revoke Access", use_container_width=True):
                access_manager.revoke_user_access(target_user)
                st.warning(f"Access revoked for {target_user}")
                st.rerun()
        with col2:
            target_user_grant = st.selectbox("Select User to Grant Access", [u["username"] for u in users if u["role"] != "admin"])
            if st.button("✅ Grant Access", use_container_width=True):
                access_manager.grant_user_access(target_user_grant)
                st.success(f"Access granted for {target_user_grant}")
                st.rerun()
        with col3:
            st.write("---")
            if st.button("🔥 Panic: Block All Temp Users", type="primary"):
                for u in users:
                    if u["role"] == "temporary":
                        access_manager.revoke_user_access(u["username"])
                st.error("All temporary users blocked!")
                st.rerun()

    with tab2:
        st.subheader("Live System Audit Logs")
        logs = access_manager.get_logs()
        if logs:
            df_logs = pd.DataFrame(logs)
            st.dataframe(df_logs.sort_values(by="timestamp", ascending=False), use_container_width=True)
        else:
            st.info("No logs found.")

    with tab3:
        st.subheader("AI-Driven Security Analysis")
        logs = access_manager.get_logs()
        
        # Extra Feature: Visual Analytics
        if logs:
            st.write("### Login Activity Trends")
            df_chart = pd.DataFrame(logs)
            df_chart['date'] = pd.to_datetime(df_chart['timestamp']).dt.date
            chart_data = df_chart.groupby('date').size()
            st.line_chart(chart_data)

        alerts = ai_security_engine.analyze_logs(logs)
        if alerts:
            for alert in alerts:
                with st.expander(f"⚠️ {alert['severity']} Alert: {alert['pattern']} ({alert['user']})"):
                    st.write(f"**Description:** {alert['pattern']}")
                    st.write(f"**User:** {alert['user']}")
                    st.write(f"**Timestamp:** {alert['timestamp']}")
                    st.write(f"**Recommendation:** :blue[{alert['recommendation']}]")
        else:
            st.success("AI analysis complete: No suspicious patterns detected.")

    with tab4:
        st.subheader("Sensitive Credentials (Admin View)")
        st.write("Below are the credentials stored in the system:")
        credentials = {
            "Gmail SMTP": "smtp.gmail.com | User: admin@gmail.com | Token: XXXXX-XXXXX",
            "Database URL": "postgresql://db_admin:*********@localhost:5432/main",
            "AWS Secret Key": "AKIAXXXXXXXXXXXXXXXX"
        }
        st.json(credentials)

def user_dashboard():
    user = st.session_state["user_info"]
    # Check status again to handle real-time revocation
    if auth_manager.get_user_status(user["username"]) == "blocked":
        st.error("Your access has been revoked by the administrator.")
        if st.button("Logout"):
            auth_manager.logout()
        return

    st.sidebar.title(f"👤 User Panel")
    st.sidebar.write(f"Username: **{user['username']}**")
    st.sidebar.write(f"Role: **{user['role']}**")
    if st.sidebar.button("Logout"):
        auth_manager.logout()

    st.title(f"Welcome, {user['username']}")
    st.info(f"You have temporary access to the following resources until your session expires.")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Authorized Resources")
        for res in user["access"]:
            if st.button(f"Access {res.capitalize()}", use_container_width=True):
                access_manager.log_event(user["username"], res, "view", "success")
                st.success(f"Accessing {res}...")
                if res == "gmail":
                    st.code("Logged into Gmail. No new emails.")
                elif res == "server":
                    st.code("Connected to Internal Server. IP: 192.168.1.50")
    
    with col2:
        st.subheader("Session Info")
        st.write(f"**User Role:** {user['role']}")
        st.write(f"**Status:** {user['status']}")
        if "expiry" in user:
            st.write(f"**Expires on:** {user['expiry']}")
            # Simple countdown simulation
            st.progress(60, text="Session Time Remaining: 60%")
            
    st.markdown("---")
    st.subheader("Activity Feed (Your History)")
    logs = access_manager.get_logs()
    user_logs = [l for l in logs if l["username"] == user["username"]]
    if user_logs:
        st.dataframe(pd.DataFrame(user_logs).sort_values(by="timestamp", ascending=False))

# Main App Logic
if not st.session_state["authenticated"]:
    login_ui()
else:
    if st.session_state["user_info"]["role"] == "admin":
        admin_dashboard()
    else:
        user_dashboard()
