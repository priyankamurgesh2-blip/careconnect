






from flask import Flask, request, redirect, send_from_directory, session
from functools import wraps
import os
import sqlite3
from datetime import datetime
from urllib.parse import quote

app = Flask(__name__)
DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "careconnect.db")
app.secret_key = os.environ.get("SECRET_KEY", "careconnect-secret-change-this")
ADMIN_USERNAME = os.environ.get("CARECONNECT_USERNAME", "priya160206")
ADMIN_PASSWORD = os.environ.get("CARECONNECT_PASSWORD", "priyanka@nectcarehome")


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
