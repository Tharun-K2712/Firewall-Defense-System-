def apply_firewall_rule(decision, ip):
    if decision == "BLOCK":
        return f"iptables -A INPUT -s {ip} -j DROP"
    return "No firewall action required"
