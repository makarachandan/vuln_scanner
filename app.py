from flask import Flask, render_template, request, redirect, session
import sqlite3
import socket
import requests

app = Flask(__name__)
app.secret_key = "cyber_secret_key"

# ---------- DATABASE ----------
def get_db():
    return sqlite3.connect("database.db")

# ---------- SCANNERS ----------
def scan_ports(url):
    host = url.replace("https://", "").replace("http://", "").split("/")[0]
    common_ports = [21, 22, 23, 80, 443, 3306]
    open_ports = []

    for port in common_ports:
        try:
            s = socket.socket()
            s.settimeout(1)
            if s.connect_ex((host, port)) == 0:
                open_ports.append(port)
            s.close()
        except:
            pass
    return open_ports


def scan_headers(url):
    required = [
        "Content-Security-Policy",
        "X-Frame-Options",
        "X-Content-Type-Options",
        "Strict-Transport-Security",
        "Referrer-Policy"
    ]
    missing = []
    try:
        r = requests.get(url, timeout=5)
        for h in required:
            if h not in r.headers:
                missing.append(h)
    except:
        missing.append("Unable to fetch headers")
    return missing


def check_ssl(url):
    return url.startswith("https://")


def calculate_severity(ports, headers, ssl):
    score = len(ports) + len(headers)
    if not ssl:
        score += 3
    if score >= 7:
        return "HIGH"
    elif score >= 4:
        return "MEDIUM"
    return "LOW"


def generate_recommendations(headers, ssl, ports):
    rec = []
    if not ssl:
        rec.append("Enable HTTPS with a valid SSL/TLS certificate.")
    for h in headers:
        rec.append(f"Add missing security header: {h}")
    if ports:
        rec.append("Close unused open ports using firewall rules.")
    if not rec:
        rec.append("No critical issues detected.")
    return rec

# ---------- ROUTES ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u, p))
        user = cur.fetchone()
        db.close()

        if user:
            session["user"] = u
            return redirect("/dashboard")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        db = get_db()
        cur = db.cursor()
        try:
            cur.execute("INSERT INTO users (username, password) VALUES (?,?)", (u, p))
            db.commit()
        except:
            pass
        db.close()
        return redirect("/")

    return render_template("register.html")


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        url = request.form["url"]

        ports = scan_ports(url)
        headers = scan_headers(url)
        ssl = check_ssl(url)
        severity = calculate_severity(ports, headers, ssl)
        recommendations = generate_recommendations(headers, ssl, ports)

        return render_template(
            "result.html",
            url=url,
            ports=ports,
            headers=headers,
            ssl=ssl,
            severity=severity,
            recommendations=recommendations
        )

    return render_template("dashboard.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
