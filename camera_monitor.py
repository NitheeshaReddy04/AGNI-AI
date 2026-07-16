import cv2
import winsound
import threading
import numpy as np
import requests
import time
import os

# ----------------------------
# Configuration
# ----------------------------
API_URL = "http://localhost:5000/sensor-data"
ROOM_NAME = "Room 101 (Camera 1)"
ALERT_COOLDOWN = 30  # seconds
VIDEO_PATH = r"C:\Users\nithe\Downloads\fire_video.mp4"

print("Current Folder:", os.getcwd())
print("Looking for:", os.path.abspath(VIDEO_PATH))

# ----------------------------
# Background alert sender
# ----------------------------
def send_alert(payload):
    try:
        response = requests.post(API_URL, json=payload, timeout=120)
        print("Alert sent!", response.json())
    except Exception as e:
        print("Failed to send alert:", e)


# ----------------------------
# Open Video
# ----------------------------
cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print("Error: Unable to open video.")
    exit()

# Get actual video FPS
fps = cap.get(cv2.CAP_PROP_FPS)
if fps <= 0:
    fps = 30

frame_delay = int(1000 / fps)

last_alert_time = 0

print("AGNI-AI camera monitoring started.")
print("Press 'q' to quit.")

# ----------------------------
# Main Loop
# ----------------------------
while True:

    ret, frame = cap.read()

    if not ret:
        print("Video ended.")
        break

    # Resize for faster processing
    frame = cv2.resize(frame, (640, 480))

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # ----------------------------
    # Fire Detection
    # ----------------------------
    lower_fire = np.array([0, 120, 200])
    upper_fire = np.array([35, 255, 255])

    fire_mask = cv2.inRange(hsv, lower_fire, upper_fire)

    fire_percentage = (
        cv2.countNonZero(fire_mask)
        / (frame.shape[0] * frame.shape[1])
    ) * 100

    # ----------------------------
    # Smoke Detection
    # ----------------------------
    lower_smoke = np.array([0, 0, 100])
    upper_smoke = np.array([180, 50, 220])

    smoke_mask = cv2.inRange(hsv, lower_smoke, upper_smoke)

    smoke_percentage = (
        cv2.countNonZero(smoke_mask)
        / (frame.shape[0] * frame.shape[1])
    ) * 100

    fire_detected = fire_percentage > 1.5
    smoke_detected = smoke_percentage > 8.0

    early_warning = smoke_detected and not fire_detected

    display_frame = frame.copy()

    current_time = time.time()

    # ----------------------------
    # Fire Alert
    # ----------------------------
    if fire_detected:

        if current_time - last_alert_time > ALERT_COOLDOWN:

            threading.Thread(
                target=winsound.Beep,
                args=(1200, 700),
                daemon=True
            ).start()

        cv2.putText(
            display_frame,
            "FIRE DETECTED!",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 0, 255),
            3
        )

    # ----------------------------
    # Smoke Alert
    # ----------------------------
    elif early_warning:

        if current_time - last_alert_time > ALERT_COOLDOWN:

            threading.Thread(
                target=winsound.Beep,
                args=(1000, 700),
                daemon=True
            ).start()

        cv2.putText(
            display_frame,
            "EARLY SMOKE WARNING",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 165, 255),
            3
        )

    # ----------------------------
    # Display Info
    # ----------------------------
    cv2.putText(
        display_frame,
        f"Smoke: {smoke_percentage:.1f}%   Fire: {fire_percentage:.1f}%",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.imshow("AGNI-AI Fire & Smoke Detection", display_frame)
    cv2.imshow("Fire Mask", fire_mask)
    cv2.imshow("Smoke Mask", smoke_mask)

    # ----------------------------
    # Send Alert
    # ----------------------------
    if (
        (fire_detected or smoke_detected)
        and (current_time - last_alert_time > ALERT_COOLDOWN)
    ):

        payload = {
            "room": ROOM_NAME,
            "smoke_level": int(smoke_percentage * 40),
            "temperature": 50 if fire_detected else 30,
            "flame": 1 if fire_detected else 0
        }

        threading.Thread(
            target=send_alert,
            args=(payload,),
            daemon=True
        ).start()

        last_alert_time = current_time

    # ----------------------------
    # Exit
    # ----------------------------
    if cv2.waitKey(frame_delay) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()