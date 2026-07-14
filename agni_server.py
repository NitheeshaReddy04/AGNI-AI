import ollama
from flask import Flask, request, jsonify, render_template
import sqlite3
from datetime import datetime

app = Flask(__name__)

DATABASE = "agni_incidents.db"


# ----------------------------
# Create database if it doesn't exist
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
    ai_guide TEXT
)
    """)

    conn.commit()
    conn.close()


init_db()


# ----------------------------
# Receive alerts
# ----------------------------
def generate_evacuation_guide(room, smoke, temperature, flame):
    prompt = f"""
    You are an emergency evacuation assistant.

    Room: {room}
    Smoke Level: {smoke}
    Temperature: {temperature}°C
    Flame Detected: {"Yes" if flame else "No"}

    Give short evacuation instructions in under 70 words.
    """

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


@app.route("/sensor-data", methods=["POST"])
def sensor_data():

    data = request.json

    room = data.get("room")
    smoke = data.get("smoke_level")
    temperature = data.get("temperature")
    flame = data.get("flame")

    guide = generate_evacuation_guide(
    room,
    smoke,
    temperature,
    flame
)

    print("\n========== AI EVACUATION GUIDE ==========\n")
    print(guide)
    print("\n=========================================\n")

    print("\n========== AGNI-AI ALERT ==========")
    print(f"Room        : {room}")
    print(f"Smoke Level : {smoke}")
    print(f"Temperature : {temperature}")
    print(f"Flame       : {flame}")
    print("===================================\n")

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO incidents
    (timestamp, room, smoke_level, temperature, flame, ai_guide)
    VALUES (?, ?, ?, ?, ?, ?)
""", (
    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    room,
    smoke,
    temperature,
    flame,
    guide
))

    conn.commit()
    conn.close()

    return jsonify({
        "status": "success",
        "message": "Alert stored successfully."
    })


# ----------------------------
# View history
# ----------------------------
@app.route("/")
def dashboard():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM incidents ORDER BY id DESC")

    incidents = cursor.fetchall()

    conn.close()

    latest = {
    "room": "No Data",
    "smoke_level": "-",
    "temperature": "-",
    "flame": 0,
    "ai_guide": "No incidents yet.",
    "timestamp": "-"
}

    if incidents:
        row = incidents[0]

        latest = {
    "room": row[2],
    "smoke_level": row[3],
    "temperature": row[4],
    "flame": row[5],
    "ai_guide": row[6],
    "timestamp": row[1]
}

    return render_template(
        "dashboard.html",
        latest=latest,
        incidents=incidents
    )


@app.route("/incidents", methods=["GET"])
def incidents():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM incidents ORDER BY id DESC")

    rows = cursor.fetchall()

    conn.close()

    data = []

    for row in rows:
        data.append({
            "id": row[0],
            "timestamp": row[1],
            "room": row[2],
            "smoke_level": row[3],
            "temperature": row[4],
            "flame": row[5]
        })

    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True)