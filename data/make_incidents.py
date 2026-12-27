"""Turns the analyzer's alerts.csv into a synthetic incidents.csv.

Every HIGH and MEDIUM alert becomes an incident handled by the service desk
or the security team. Response times and outcomes are invented but follow
a realistic pattern. Incidents raised in the last three days stay open.

Run after auth-log-analyzer has written alerts.csv:
  python3 make_incidents.py
"""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(7)
HERE = Path(__file__).parent
FMT = "%Y-%m-%d %H:%M:%S"
CUTOFF = datetime(2026, 12, 24)

RESOLUTIONS = {
    "BRUTE_FORCE": [("Source blocked at firewall", 0.7), ("Already blocked by fail2ban", 0.25), ("False positive", 0.05)],
    "PASSWORD_SPRAY": [("Source blocked and accounts checked", 0.8), ("Accounts locked and reset", 0.2)],
    "SUCCESS_AFTER_FAILURES": [("Account disabled, password reset and session revoked", 0.67), ("User confirmed sign-in, MFA enforced", 0.33)],
}


def pick(options):
    r = random.random()
    total = 0.0
    for name, weight in options:
        total += weight
        if r <= total:
            return name
    return options[-1][0]


rows = []
with open(HERE / "alerts.csv", newline="") as f:
    for i, a in enumerate(r for r in csv.DictReader(f) if r["severity"] in ("HIGH", "MEDIUM")):
        seen = datetime.strptime(a["last_seen"], FMT)
        high = a["severity"] == "HIGH"
        opened = seen + timedelta(minutes=random.randint(4, 25) if high else random.randint(10, 120))
        owner = "Security team" if high or a["type"] == "PASSWORD_SPRAY" else random.choice(["Service desk", "Security team"])
        if opened >= CUTOFF:
            closed, status, resolution = "", "Open", ""
        else:
            hours = random.uniform(1.5, 10) if high else random.uniform(0.5, 30)
            closed = (opened + timedelta(hours=hours)).strftime(FMT)
            status, resolution = "Closed", pick(RESOLUTIONS[a["type"]])
        rows.append([f"INC-{i + 1:04d}", a["alert_id"], opened.strftime(FMT), closed, status, owner, resolution])

with open(HERE / "incidents.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["incident_id", "alert_id", "opened", "closed", "status", "owner", "resolution"])
    w.writerows(rows)

print(f"Wrote {len(rows)} incidents")
