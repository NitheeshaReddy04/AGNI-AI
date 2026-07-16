from flask import Flask, request, jsonify, render_template
import sqlite3
from datetime import datetime
import ollama
import pyttsx3
import threading

app = Flask(__name__)

DATABASE = "agni_incidents.db"

# ----------------------------
# Create Database
# ----------------------------
def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS incidents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        room TEXT,
        smoke_level INTEGER,
        temperature REAL,
        flame INTEGER,
        severity TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ----------------------------
# AI Evacuation Guide
# ----------------------------
def generate_evacuation_guide(room, smoke, temperature, flame):

    prompt = f"""
You are an emergency evacuation assistant.

Room: {room}
Smoke Level: {smoke}
Temperature: {temperature}°C
Flame Detected: {"Yes" if flame else "No"}

Give clear evacuation instructions in under 70 words.
"""

    try:
        response = ollama.chat(
            model="llama3.2:3b",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response["message"]["content"]

    except Exception as e:
        print("Ollama Error:", e)
        return "Evacuate calmly using the nearest safe exit. Avoid smoke. Call emergency services immediately."

# ----------------------------
# Voice Alert
# ----------------------------
def speak_alert(message):

    def speak():

        try:
            engine = pyttsx3.init()
            engine.setProperty("rate", 165)
            engine.say(message)
            engine.runAndWait()
            engine.stop()

        except Exception as e:
            print("Voice Error:", e)

    threading.Thread(target=speak, daemon=True).start()

# ----------------------------
# Receive Sensor Data
# ----------------------------
@app.route("/sensor-data", methods=["POST"])
def sensor_data():

    data = request.json

    room = data.get("room")
    smoke = data.get("smoke_level")
    temperature = data.get("temperature")
    flame = data.get("flame")

    # ----------------------------
    # Severity
    # ----------------------------
    if flame:
        severity = "High"

    elif smoke >= 1000:
        severity = "Medium"

    else:
        severity = "Low"

    # ----------------------------
    # Immediate Voice + Background AI Guide
    # ----------------------------
    if flame:
        speak_alert("Warning! Fire detected. Please evacuate immediately using the nearest safe exit.")
    elif smoke > 0:
        speak_alert("Warning! Smoke detected. Please remain calm and prepare to evacuate.")
    else:
        speak_alert("Alert received.")

    def ai_voice():
        guide = generate_evacuation_guide(room, smoke, temperature, flame)
        print("\n========== AI EVACUATION GUIDE ==========\n")
        print(guide)
        print("\n=========================================\n")
        speak_alert(guide)

    threading.Thread(target=ai_voice, daemon=True).start()

    print("\n========== AGNI-AI ALERT ==========")
    print("Room:", room)
    print("Smoke:", smoke)
    print("Temperature:", temperature)
    print("Flame:", flame)
    print("Severity:", severity)
    print("===================================\n")

    # ----------------------------
    # Save to Database
    # ----------------------------
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO incidents
    (timestamp, room, smoke_level, temperature, flame, severity)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        room,
        smoke,
        temperature,
        flame,
        severity
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "status": "success",
        "message": "Alert stored successfully."
    })

# ----------------------------
# Dashboard
# ----------------------------
@app.route("/")
def dashboard():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM incidents ORDER BY id DESC"
    )

    incidents = cursor.fetchall()

    conn.close()

    latest = {
        "room": "No Data",
        "smoke_level": "-",
        "temperature": "-",
        "flame": 0,
        "severity": "Low",
        "timestamp": "-",
        "ai_guide": "No incidents yet."
    }

    if incidents:

        row = incidents[0]

        latest = {
            "room": row[2],
            "smoke_level": row[3],
            "temperature": row[4],
            "flame": row[5],
            "severity": row[6],
            "timestamp": row[1],
            "ai_guide": generate_evacuation_guide(
                row[2],
                row[3],
                row[4],
                row[5]
            )
        }

    return render_template(
        "dashboard.html",
        latest=latest,
        incidents=incidents
    )

# ----------------------------
# REST API
# ----------------------------
@app.route("/incidents", methods=["GET"])
def incidents():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM incidents ORDER BY id DESC"
    )

    rows = cursor.fetchall()

    conn.close()

    result = []

    for row in rows:

        result.append({
            "id": row[0],
            "timestamp": row[1],
            "room": row[2],
            "smoke_level": row[3],
            "temperature": row[4],
            "flame": row[5],
            "severity": row[6]
        })

    return jsonify(result)

# ----------------------------
# Run Server
# ----------------------------
if __name__ == "__main__":
    app.run(debug=True)