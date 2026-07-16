# 🔥 AGNI-AI  
## Autonomous Guardian for Networked Intelligence & Incident Response

> An AI-powered real-time fire safety monitoring and emergency response system designed to detect hazards, analyze severity, and provide intelligent evacuation guidance before situations become critical.

---

## 🚨 Overview

AGNI-AI is an intelligent emergency monitoring system that combines **computer vision, AI reasoning, voice alerts, and real-time incident tracking** to improve fire safety response.

The system continuously monitors camera feeds, detects potential fire and smoke hazards, evaluates emergency severity, generates AI-powered evacuation instructions, and logs incidents for future analysis.

The goal of AGNI-AI is to act as an **early warning safety assistant** that helps reduce response time during emergencies.

---

# ✨ Features

## 🔥 Real-Time Hazard Detection
- Fire detection through camera monitoring
- Smoke detection
- Temperature-based emergency monitoring
- Continuous video stream analysis

## 🤖 AI Emergency Response
- Uses **Ollama Large Language Models** for intelligent reasoning
- Generates context-aware evacuation instructions
- Provides emergency action recommendations based on severity

## 🔊 Voice Alert System
- Real-time voice warnings using `pyttsx3`
- Announces emergency instructions
- Helps alert people even without checking the dashboard

## 📊 Incident Management
- Automatic incident logging
- SQLite database storage
- Tracks:
  - Time of incident
  - Severity level
  - Emergency details
  - AI-generated response

## 🎯 Severity Classification

| Level | Meaning |
|---|---|
| 🟢 Low | Minor abnormal activity detected |
| 🟠 Medium | Potential emergency requiring attention |
| 🔴 High | Critical situation requiring immediate evacuation |

---

# 🏗️ System Architecture


```
                 Camera Thread
                      |
                      ▼
              Video Stream (30 FPS)
                      |
                      ▼
              Detection Thread
              Every 10th Frame
                      |
                      ▼
          ┌────────────────────┐
          │ Fire / Smoke Check │
          └────────────────────┘
                      |
                      ▼
              Emergency Detected
                      |
                      ▼
             Background Thread
                      |
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
     Ollama        Voice        SQLite
   AI Analysis    Alerting     Logging
```


---

# 🧠 AI Workflow


1. Camera captures real-time video
2. Detection system analyzes frames
3. Fire/smoke patterns are identified
4. Emergency severity is calculated
5. AI generates evacuation instructions
6. Voice alert is triggered
7. Incident is stored in database
8. Dashboard updates automatically

---

# 🛠️ Tech Stack

## Backend
- Python
- Flask
- SQLite
- REST API

## Artificial Intelligence
- Ollama LLM
- AI-generated emergency guidance

## Computer Vision
- OpenCV
- Real-time camera processing

## Voice
- pyttsx3 Text-to-Speech

## Frontend Dashboard
- HTML
- CSS
- JavaScript

---

# 📂 Project Structure

```
AGNI-AI/
│
├── app.py                  # Flask backend
├── agni_incidents.db       # SQLite database
│
├── detection/
│   ├── fire_detection.py
│   └── smoke_detection.py
│
├── ai/
│   └── ollama_handler.py
│
├── voice/
│   └── alert_system.py
│
├── templates/
│   └── dashboard.html
│
├── static/
│   ├── style.css
│   └── script.js
│
└── README.md
```

---

# ⚙️ Installation

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/AGNI-AI.git

cd AGNI-AI
```

---

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 3. Install Ollama

Download Ollama:

https://ollama.com

Pull a model:

```bash
ollama pull llama3
```

---

### 4. Run Application

```bash
python app.py
```

Open:

```
http://localhost:5000
```

---

# 📡 API Endpoint

## Sensor Data API

```
POST /sensor-data
```

Example:

```json
{
 "temperature": 85,
 "smoke_detected": true,
 "fire_detected": true
}
```

Response:

```json
{
 "severity": "High",
 "status": "Emergency",
 "message": "Evacuate immediately"
}
```

---

# 🖥️ Dashboard

The dashboard provides:

✅ Live system status  
✅ Latest emergency incident  
✅ AI evacuation instructions  
✅ Incident history  
✅ Severity indicators  
✅ Monitoring status  

---

# 🔮 Future Improvements

- YOLO-based fire and smoke detection
- Multiple camera support
- Mobile emergency notification app
- Cloud deployment
- IoT sensor integration
- Automatic emergency service notification
- AI-powered crowd evacuation optimization

---

# 🌍 Real-World Impact

AGNI-AI aims to support:

🏫 Schools & Universities  
🏢 Offices & Buildings  
🏭 Industrial Facilities  
🏥 Hospitals  
🚉 Public Infrastructure  

By combining AI detection and intelligent response, AGNI-AI helps move from **reaction-based safety** to **prevention-based safety**.

---

# 👨‍💻 Author

**Nitheesha Reddy**

AI • Cloud • Full Stack Developer

---

⭐ If you find this project useful, consider giving it a star!