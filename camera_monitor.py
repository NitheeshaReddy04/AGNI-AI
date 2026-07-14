import cv2
import winsound
import numpy as np
import requests
import time

API_URL = "http://localhost:5000/sensor-data"
ROOM_NAME = "Room 101 (Camera 1)"
ALERT_COOLDOWN = 30
VIDEO_PATH = r"C:\Users\nithe\Downloads\fire_video.mp4"
import os

print("Current Folder:", os.getcwd())
print("Looking for:", os.path.abspath(VIDEO_PATH))

cap = cv2.VideoCapture(VIDEO_PATH)
last_alert_time = 0

print("AGNI-AI camera monitoring started (smoke + fire mode). Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Video ended.")
        break

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # --- Fire detection: orange/red, high saturation, high brightness ---
    lower_fire = np.array([0, 120, 200])
    upper_fire = np.array([35, 255, 255])
    fire_mask = cv2.inRange(hsv, lower_fire, upper_fire)
    fire_percentage = (cv2.countNonZero(fire_mask) / (frame.shape[0] * frame.shape[1])) * 100

    # --- Smoke detection: low saturation (grayish), mid-high brightness (hazy) ---
    lower_smoke = np.array([0, 0, 100])
    upper_smoke = np.array([180, 50, 220])
    smoke_mask = cv2.inRange(hsv, lower_smoke, upper_smoke)
    smoke_percentage = (cv2.countNonZero(smoke_mask) / (frame.shape[0] * frame.shape[1])) * 100

    fire_detected = fire_percentage > 1.5
    smoke_detected = smoke_percentage > 8.0  # smoke is subtler, needs a higher area % to avoid false triggers on walls/lighting

    early_warning = smoke_detected and not fire_detected  # this is your key "before it's too late" moment

    display_frame = frame.copy()
    if fire_detected:
        winsound.Beep(1200, 700)
        cv2.putText(display_frame, "FIRE DETECTED!", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
    elif early_warning:
        winsound.Beep(1000, 700)
        cv2.putText(display_frame, "EARLY SMOKE WARNING", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 3)

    cv2.putText(display_frame, f"Smoke: {smoke_percentage:.1f}%  Fire: {fire_percentage:.1f}%",
                (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    cv2.imshow('AGNI-AI Fire & Smoke Detection', display_frame)
    cv2.imshow('Fire Mask', fire_mask)
    cv2.imshow('Smoke Mask', smoke_mask)

    current_time = time.time()
    if (fire_detected or smoke_detected) and (current_time - last_alert_time > ALERT_COOLDOWN):
        payload = {
            "room": ROOM_NAME,
            "smoke_level": int(smoke_percentage * 40),
            "temperature": 50 if fire_detected else 30,
            "flame": 1 if fire_detected else 0
        }
        try:
            response = requests.post(API_URL, json=payload, timeout=120)
            print(f"Alert sent! Response: {response.json()}")
            last_alert_time = current_time
        except Exception as e:
            print(f"Failed to send alert: {e}")

    if cv2.waitKey(30) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()