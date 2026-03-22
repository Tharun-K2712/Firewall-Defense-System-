import json
from datetime import datetime
import os

KNOWLEDGE_FILE = "data/security_knowledge.json"

def load_knowledge():
    if not os.path.exists(KNOWLEDGE_FILE):
        return []
    with open(KNOWLEDGE_FILE, "r") as f:
        return json.load(f)

def analyze_logs(logs):
    alerts = []
    knowledge = load_knowledge()
    
    # Simple "Reasoning Engine" logic for demonstration
    for log in logs:
        # 1. Late Night Login (00:00 - 05:00)
        ts = datetime.strptime(log["timestamp"], "%Y-%m-%d %H:%M:%S")
        if 0 <= ts.hour <= 5:
            match = next((k for k in knowledge if k["pattern"] == "Late Night Login"), None)
            if match:
                alerts.append({
                    "user": log["username"],
                    "pattern": match["pattern"],
                    "severity": match["severity"],
                    "recommendation": match["recommendation"],
                    "timestamp": log["timestamp"]
                })
        
        # 2. Failed Access attempts
        if log["status"] == "failed":
            match = next((k for k in knowledge if k["pattern"] == "Multiple Failed Logins"), None)
            if match:
                alerts.append({
                    "user": log["username"],
                    "pattern": match["pattern"],
                    "severity": match["severity"],
                    "recommendation": match["recommendation"],
                    "timestamp": log["timestamp"]
                })
                
    return alerts
