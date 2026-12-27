"""Builds twelve weeks of synthetic sign-in logs for the dashboard.

Writes
  raw/auth.log               OpenSSH log lines from six Linux servers
  raw/windows-security.csv   4624 and 4625 events from three Windows servers
  hosts.csv                  one row per server, used as a dimension in Power BI

All people, servers and sites are invented. Public addresses come only from
the documentation ranges 192.0.2.0/24, 198.51.100.0/24 and 203.0.113.0/24.

Run:  python3 generate_logs.py
"""
import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

random.seed(42)
HERE = Path(__file__).parent
START = date(2026, 10, 5)
END = date(2026, 12, 27)

HOSTS = [
    # host, site, os, role, criticality
    ("web01", "Nairobi HQ", "Linux", "Public web server", "High"),
    ("web02", "Nairobi HQ", "Linux", "Public web server", "High"),
    ("app01", "Nairobi HQ", "Linux", "Line of business application", "High"),
    ("db01", "Nairobi HQ", "Linux", "Database server", "Critical"),
    ("files01", "Mombasa office", "Linux", "File server", "Medium"),
    ("jump01", "Cloud", "Linux", "Administrator jump host", "Critical"),
    ("DC01", "Nairobi HQ", "Windows", "Domain controller", "Critical"),
    ("DC02", "Kisumu office", "Windows", "Domain controller", "Critical"),
    ("FS01", "Kisumu office", "Windows", "File server", "Medium"),
]
LINUX = [h[0] for h in HOSTS if h[2] == "Linux"]
WINDOWS = [h[0] for h in HOSTS if h[2] == "Windows"]
FIRST = ["akinyi", "kamau", "wanjiru", "otieno", "njeri", "mutua", "chebet", "barasa", "auma", "kiprop",
         "wairimu", "onyango", "nduta", "kipchoge", "atieno", "mwangi", "nekesa", "ruto", "moraa", "kariuki",
         "achieng", "omondi", "jepchirchir", "wekesa", "nyambura", "langat", "adhiambo", "maina", "cherono", "odhiambo"]
STAFF = FIRST
ADMINS = ["akinyi", "kamau", "otieno", "deploy"]
GUESS = ["root", "admin", "administrator", "test", "ubuntu", "oracle", "postgres", "user", "support", "guest", "backup", "ftp"]
DOC_NETS = ["192.0.2", "198.51.100", "203.0.113"]

lines = []
win_rows = []
pid = [1000]


def next_pid():
    pid[0] += 1
    return pid[0]


def syslog(ts, host, msg):
    return f"{ts.strftime('%b')} {ts.day:2d} {ts.strftime('%H:%M:%S')} {host} sshd[{next_pid()}]: {msg}"


def port():
    return random.randint(32768, 65000)


def ext_ip():
    return f"{random.choice(DOC_NETS)}.{random.randint(1, 254)}"


def int_ip(user):
    # each person tends to sit on the same subnet
    return f"10.10.{sum(map(ord, user)) % 6 + 1}.{random.randint(10, 250)}"


def linux_fail(ts, host, user, ip, known=True):
    who = user if known else f"invalid user {user}"
    lines.append((ts, syslog(ts, host, f"Failed password for {who} from {ip} port {port()} ssh2")))


def linux_ok(ts, host, user, ip, method="password"):
    tail = " ssh2" if method == "password" else " ssh2: ED25519 SHA256:sample"
    lines.append((ts, syslog(ts, host, f"Accepted {method} for {user} from {ip} port {port()}{tail}")))


def win(ts, host, event_id, user, ip, logon_type):
    win_rows.append([ts, host, event_id, user, ip, logon_type])


def work_time(day):
    minutes = int(random.triangular(7 * 60, 18 * 60, 9 * 60))
    return datetime.combine(day, datetime.min.time()) + timedelta(minutes=minutes, seconds=random.randint(0, 59))


day = START
while day <= END:
    weekday = day.weekday() < 5
    # ordinary staff activity
    for user in STAFF:
        if not weekday and random.random() > 0.08:
            continue
        for _ in range(random.randint(1, 3)):
            ts = work_time(day)
            host = random.choice(WINDOWS)
            ip = int_ip(user)
            if random.random() < 0.07:
                win(ts, host, 4625, user, ip, 3)
                ts += timedelta(seconds=random.randint(8, 40))
            win(ts, host, 4624, user, ip, random.choice([2, 3, 3, 3, 10]))
    for user in ADMINS:
        if not weekday and random.random() > 0.2:
            continue
        for _ in range(random.randint(1, 4)):
            ts = work_time(day)
            host = random.choice(LINUX)
            ip = "192.0.2.10" if user == "deploy" else int_ip(user)
            method = "publickey" if user == "deploy" or random.random() < 0.6 else "password"
            if method == "password" and random.random() < 0.08:
                linux_fail(ts, host, user, ip)
                ts += timedelta(seconds=random.randint(5, 25))
            linux_ok(ts, host, user, ip, method)
    # occasional genuine late work
    if random.random() < 0.12:
        user = random.choice(ADMINS[:3])
        ts = datetime.combine(day, datetime.min.time()) + timedelta(hours=random.choice([5, 21, 22, 23]), minutes=random.randint(0, 59))
        linux_ok(ts, random.choice(LINUX), user, int_ip(user), "publickey")
    # background internet scanning against the public web servers
    for _ in range(random.randint(2, 9)):
        ts = datetime.combine(day, datetime.min.time()) + timedelta(seconds=random.randint(0, 86399))
        linux_fail(ts, random.choice(["web01", "web02"]), random.choice(GUESS), ext_ip(), known=False)
    day += timedelta(days=1)


def brute_force(start, host, ip, attempts, users, windows=False):
    ts = start
    for _ in range(attempts):
        user = random.choice(users)
        if windows:
            win(ts, host, 4625, user, ip, 10)
        else:
            linux_fail(ts, host, user, ip, known=user == "root")
        ts += timedelta(seconds=random.randint(3, 15))


def spray(start, host, ip, accounts):
    ts = start
    for user in accounts:
        linux_fail(ts, host, user, ip, known=user in STAFF)
        ts += timedelta(seconds=random.randint(60, 150))


# planned attack activity, a little heavier in the final month
d = START
while d <= END:
    if random.random() < (0.28 if d.month < 12 else 0.42):
        start = datetime.combine(d, datetime.min.time()) + timedelta(hours=random.randint(0, 23), minutes=random.randint(0, 59))
        if random.random() < 0.7:
            brute_force(start, random.choice(["web01", "web02", "jump01"]), ext_ip(), random.randint(14, 70), ["root", "admin", "ubuntu", "oracle"])
        else:
            brute_force(start, random.choice(WINDOWS[:2]), ext_ip(), random.randint(12, 40), ["administrator", "admin"], windows=True)
    if random.random() < 0.08:
        start = datetime.combine(d, datetime.min.time()) + timedelta(hours=random.randint(8, 18), minutes=random.randint(0, 59))
        spray(start, random.choice(["files01", "jump01"]), ext_ip(), random.sample(STAFF, 8) + random.sample(GUESS, 3))
    d += timedelta(days=1)

# three compromised-looking logins, the stories the dashboard should surface
for when, user, host in [(datetime(2026, 10, 29, 23, 41), "otieno", "jump01"),
                         (datetime(2026, 11, 26, 2, 17), "kamau", "app01"),
                         (datetime(2026, 12, 19, 22, 35), "akinyi", "jump01")]:
    ip = ext_ip()
    ts = when
    for _ in range(random.randint(6, 9)):
        linux_fail(ts, host, user, ip)
        ts += timedelta(seconds=random.randint(25, 70))
    linux_ok(ts, host, user, ip)

lines.sort(key=lambda x: x[0])
(HERE / "raw").mkdir(exist_ok=True)
(HERE / "raw" / "auth.log").write_text("\n".join(line for _, line in lines) + "\n")

win_rows.sort(key=lambda r: r[0])
with open(HERE / "raw" / "windows-security.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["TimeCreated", "Computer", "EventID", "TargetUserName", "IpAddress", "LogonType"])
    for r in win_rows:
        w.writerow([r[0].strftime("%Y-%m-%dT%H:%M:%S")] + r[1:])

with open(HERE / "hosts.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["host", "site", "os", "role", "criticality"])
    w.writerows(HOSTS)

print(f"Wrote {len(lines)} Linux lines, {len(win_rows)} Windows events, {len(HOSTS)} hosts")
