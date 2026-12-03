
from flask import Flask, request, redirect, send_from_directory, session
from functools import wraps
import os
import sqlite3
from datetime import datetime
from urllib.parse import quote

app = Flask(__name__)
DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "careconnect.db")
app.secret_key = os.environ.get("SECRET_KEY", "careconnect-secret-change-this")
ADMIN_USERNAME = os.environ.get("CARECONNECT_USERNAME", "change-this-username")
ADMIN_PASSWORD = os.environ.get("CARECONNECT_PASSWORD", "change-this-password")


@app.route("/style.css")
def style():
    return send_from_directory(".", "style.css")


@app.route("/manifest.json")
def manifest():
    return send_from_directory(".", "manifest.json")


@app.route("/sw.js")
def service_worker():
    return send_from_directory(".", "sw.js")


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_database():
    conn = get_db()

    tables = [
        """
        CREATE TABLE IF NOT EXISTS residents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, age TEXT NOT NULL, gender TEXT NOT NULL,
            room TEXT NOT NULL, contact TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room TEXT NOT NULL, capacity TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, specialization TEXT NOT NULL,
            hospital TEXT NOT NULL, contact TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS hospitals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, address TEXT NOT NULL, contact TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resident TEXT NOT NULL, medicine TEXT NOT NULL,
            time TEXT NOT NULL, status TEXT NOT NULL, date_time TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS health (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resident TEXT NOT NULL, temperature TEXT NOT NULL,
            bp TEXT NOT NULL, pulse TEXT NOT NULL, oxygen TEXT NOT NULL,
            weight TEXT NOT NULL, condition TEXT NOT NULL,
            doctor TEXT NOT NULL, date_time TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS visitors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visitor TEXT NOT NULL, resident TEXT NOT NULL,
            relation TEXT NOT NULL, contact TEXT NOT NULL,
            date TEXT NOT NULL, time TEXT NOT NULL, purpose TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS caretakers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, contact TEXT NOT NULL,
            duty_time TEXT NOT NULL, duties TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resident TEXT NOT NULL, breakfast TEXT NOT NULL,
                lunch TEXT NOT NULL, dinner TEXT NOT NULL,
            water TEXT NOT NULL, notes TEXT NOT NULL, date_time TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS dailycare (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resident TEXT NOT NULL, food TEXT NOT NULL,
            water TEXT NOT NULL, activity TEXT NOT NULL,
            condition TEXT NOT NULL, date_time TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resident TEXT NOT NULL, doctor TEXT NOT NULL,
            hospital TEXT NOT NULL, date TEXT NOT NULL, time TEXT NOT NULL,
            reason TEXT NOT NULL, status TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS emergencies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resident TEXT NOT NULL, room TEXT NOT NULL,
            problem TEXT NOT NULL, date_time TEXT NOT NULL
        )
        """
    ]

    for table in tables:
        conn.execute(table)

    conn.commit()
    conn.close()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("staff_logged_in"):
            return redirect("/login")
        return view(*args, **kwargs)
    return wrapped


def e(value):
    from html import escape
    return escape("" if value is None else str(value))


def action_buttons(table_name, record_id):
    return f"""<div class="actions">
        <a href="/edit/{table_name}/{record_id}"><button type="button">✏️ Edit</button></a>
        <form method="POST" action="/delete/{table_name}/{record_id}" style="display:inline;" onsubmit="return confirm('Delete this record?');">
            <button type="submit" class="danger">🗑️ Delete</button>
        </form>
    </div>"""


def page(title, body, public=False):
    nav = ""
    if session.get("staff_logged_in"):
        nav = '<nav class="topnav"><a href="/dashboard">Dashboard</a><a href="/logout">Logout</a></nav>'
    elif public:
        nav = '<nav class="topnav public-nav"><div class="brand"><span class="brand-mark">🏠</span><span>NEST CARE HOME</span></div><div class="nav-links"><a href="/#about">About Us</a><a href="/#services">Services</a><a href="/#facilities">Facilities</a><a href="/#gallery">Gallery</a><a href="/#contact">Contact Us</a><a class="nav-login" href="/login">🔐 Staff Login</a></div></nav>'
    return f"""
    <!DOCTYPE html><html><head>
    <meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="theme-color" content="#2563eb">
    <meta name="description" content="CareConnect - Smart Care Management for Nest Care Home">
    <title>{e(title)} - CareConnect</title>
    <link rel="stylesheet" href="/style.css"><link rel="manifest" href="/manifest.json">
    <meta name="google-site-verification" content="SowZBg3LnShckUkkyD8yWZCV7caFlq7EZLy272dBAZM" />
</head><body>{nav}{body}
<script>if ("serviceWorker" in navigator) {{ window.addEventListener("load", function() {{ navigator.serviceWorker.register("/sw.js").catch(function(error) {{ console.log(error); }}); }}); }}</script>
    </body></html>"""


@app.route("/")
def home():
    gallery_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "gallery")
    allowed_images = (".png", ".jpg", ".jpeg", ".webp", ".gif")
    gallery_files = sorted(
        [name for name in os.listdir(gallery_dir) if name.lower().endswith(allowed_images)]
    ) if os.path.isdir(gallery_dir) else []

    gallery_cards = "".join(
        f'<div class="gallery-photo-card"><img src="/static/gallery/{quote(name)}" alt="Nest Care Home"><div><strong>Nest Care Home</strong><span>Care • Comfort • Dignity</span></div></div>'
            body = f"""
    <header class="hero">
        <div class="hero-content">
            <span class="eyebrow">WELCOME TO NEST CARE HOME</span>
            <h1>Compassionate Care.<br><span>Comfortable Living.</span></h1>
            <p>A safe, loving and supportive home where every senior deserves respect, dignity and happiness.</p>
            <div class="hero-actions">
                <a class="primary-btn" href="/#contact">Contact Us</a>
                <a class="outline-btn" href="/login">Staff Login</a>
            </div>
        </div>
        <div class="hero-image"><div class="hero-image-inner">🏡</div></div>
    </header>

    <section id="about" class="section">
        <span class="eyebrow">ABOUT US</span>
        <h2>A Home Filled With Care</h2>
        <p class="section-intro">Nest Care Home is committed to providing a caring, comfortable and respectful environment for senior citizens. Our goal is to make every resident feel safe, valued and at home.</p>
    </section>

    <section id="services" class="section soft-bg">
        <span class="eyebrow">OUR SERVICES</span>
        <h2>Care That Makes a Difference</h2>
        <div class="feature-grid">
            <article class="feature-card"><div class="feature-icon">🩺</div><h3>Health Monitoring</h3><p>Regular health observations and medical coordination.</p></article>
            <article class="feature-card"><div class="feature-icon">💊</div><h3>Medicine Support</h3><p>Organized medicine schedules and reminders.</p></article>
            <article class="feature-card"><div class="feature-icon">🥗</div><h3>Nutritious Meals</h3><p>Daily meals and hydration support.</p></article>
            <article class="feature-card"><div class="feature-icon">🤝</div><h3>Personal Care</h3><p>Friendly assistance with everyday activities.</p></article>
        </div>
    </section>

    <section id="facilities" class="section">
        <span class="eyebrow">OUR FACILITIES</span>
        <h2>Comfort, Safety and Belonging</h2>
        <div class="feature-grid">
            <article class="feature-card"><div class="feature-icon">🛏️</div><h3>Comfortable Rooms</h3><p>A welcoming and peaceful living space.</p></article>
            <article class="feature-card"><div class="feature-icon">🌳</div><h3>Relaxing Environment</h3><p>Space to rest, relax and enjoy the day.</p></article>
            <article class="feature-card"><div class="feature-icon">👩‍⚕️</div><h3>Supportive Staff</h3><p>Kind assistance and attentive care.</p></article>
            <article class="feature-card"><div class="feature-icon">🚨</div><h3>Emergency Support</h3><p>A system to record and respond to urgent needs.</p></article>
        </div>
    </section>

    <section id="gallery" class="section soft-bg">
        <span class="eyebrow">OUR GALLERY</span>
        <h2>Glimpses of Our Home</h2>
        <div class="gallery-grid">{gallery_cards or '<p>Gallery photos will be added soon.</p>'}</div>
    </section>

    <section id="contact" class="section contact-section">
        <span class="eyebrow">GET IN TOUCH</span>
        <h2>We Are Here to Help</h2>
        <p>For enquiries about care, facilities and admissions, please contact our team.</p>
        <a class="primary-btn" href="/login">Staff Login</a>
    </section>
    <footer class="footer"><p>© 2026 Nest Care Home · Powered by CareConnect</p></footer>
    """
    return page("Home", body, public=True)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["staff_logged_in"] = True
            return redirect("/dashboard")
        error = '<p class="error">Invalid username or password. Please try again.</p>'

    body = f"""
    <main class="login-page">
        <div class="login-card">
            <div class="login-logo">🏠</div>
            <span class="eyebrow">CARECONNECT STAFF PORTAL</span>
            <h1>Welcome Back</h1>
            <p>Sign in to manage Nest Care Home</p>
            {error}
            <form method="POST">
                <label>Username</label>
                <input type="text" name="username" placeholder="Enter username" required>
                <label>Password</label>
                <input type="password" name="password" placeholder="Enter password" required>
                <button type="submit" class="primary-btn full-width">Login Securely</button>
            </form>
            <a class="back-home" href="/">← Back to home</a>
        </div>
    </main>
    """
    return page("Staff Login", body)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()
    counts = {}
    for table in ["residents", "rooms", "doctors", "hospitals", "medicines", "visitors", "caretakers", "appointments", "emergencies"]:
        counts[table] = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    conn.close()
    cards = [
        ("Residents", "residents", "👵", "Manage resident records"),
        ("Rooms", "rooms", "🛏️", "Room and capacity details"),
        ("Doctors", "doctors", "🩺", "Doctor information"),
        ("Hospitals", "hospitals", "🏥", "Hospital contacts"),
        ("Medicines", "medicines", "💊", "Medicine schedules"),
        ("Health Records", "health", "❤️", "Resident health details"),
        ("Visitors", "visitors", "👥", "Visitor register"),
        ("Caretakers", "caretakers", "🤝", "Staff and duties"),
        ("Meals", "meals", "🥗", "Meal plans"),
        ("Daily Care", "dailycare", "📋", "Daily care tracking"),
        ("Appointments", "appointments", "📅", "Doctor appointments"),
        ("Emergency Help", "emergencies", "🚨", "Emergency records"),
    ]
    card_html = "".join(
        f'<a class="dashboard-card" href="/records/{table}"><div class="dashboard-icon">{icon}</div><div><h3>{label}</h3><p>{description}</p><strong>{counts.get(table, 0)} Records</strong></div></a>'
        for label, table, icon, description in cards
    )
    body = f"""
    <main class="dashboard-page">
        <div class="dashboard-heading"><div><span class="eyebrow">CARECONNECT MANAGEMENT</span><h1>Dashboard</h1><p>Welcome back! Here is your care home overview.</p></div><a class="primary-btn" href="/logout">Logout</a></div>
        <div class="dashboard-grid">{card_html}</div>
    </main>
    """
    return page("Dashboard", body)
        for name in gallery_files
    )
