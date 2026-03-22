def decide_action(log, knowledge):
    if log["failed_attempts"] > 10 and log["port"] == 22:
        return {
            "decision": "BLOCK",
            "reason": knowledge["attack"]
        }
    return {
        "decision": "ALLOW",
        "reason": "Normal traffic"
    }
