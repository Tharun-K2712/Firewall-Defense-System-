import win32evtlog
import json
from collections import Counter

SERVER = "localhost"
LOG_TYPE = "Security"
FAILED_LOGIN_EVENT = 4625

hand = win32evtlog.OpenEventLog(SERVER, LOG_TYPE)
flags = win32evtlog.EVENTLOG_BACKWARDS_READ | win32evtlog.EVENTLOG_SEQUENTIAL_READ

attacker_ips = []

while True:
    events = win32evtlog.ReadEventLog(hand, flags, 0)
    if not events:
        break

    for event in events:
        if event.EventID == FAILED_LOGIN_EVENT:
            if event.StringInserts:
                for field in event.StringInserts:
                    # Detect IP address pattern
                    if field.count(".") == 3:
                        attacker_ips.append(field)

# DEBUG: print what we found
print("Detected IPs:", attacker_ips)

if not attacker_ips:
    print("❌ No failed login attempts found")
    exit()

ip_counter = Counter(attacker_ips)
attacker_ip, attempts = ip_counter.most_common(1)[0]

log_data = {
    "source_ip": attacker_ip,
    "port": 445,  # File sharing (Logon Type 3)
    "failed_attempts": attempts,
    "packet_rate": attempts * 50,
    "protocol": "TCP"
}

with open("network_logs.json", "w") as f:
    json.dump(log_data, f, indent=4)

print("✅ Auto attacker log written:", log_data)
