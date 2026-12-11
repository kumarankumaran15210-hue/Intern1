import json
import time
import cv2
import serial
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForImageClassification, pipeline

# ================= USER CONFIGURATION =================
# 1. Put your phone's IP address here (keep /video at the end)
PHONE_STREAM_URL = "http://10.56.80.235:8080/video"

# 2. Put your ESP32 COM port here (same one from Arduino IDE)
SERIAL_PORT = "COM3"
# ======================================================

# 1. Load Local Remedy Database
with open("remedies.json", "r") as f:
    REMEDY_DB = json.load(f)

# 2. Connect to ESP32 over USB Serial
try:
    esp32 = serial.Serial(SERIAL_PORT, 115200, timeout=1)
    time.sleep(2)
    print(f"[SUCCESS] Connected to ESP32 on {SERIAL_PORT}")
except Exception as e:
    print(f"[WARNING] ESP32 not connected ({e}). Running in display-only mode.")
    esp32 = None
# 3. Load Disease Classifier AI
print("[INFO] Loading Plant Disease AI model...")
model_name = "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"

# Load the official MobileNetV2 processor and the fine-tuned disease model
processor = AutoImageProcessor.from_pretrained("google/mobilenet_v2_1.0_224")
model = AutoModelForImageClassification.from_pretrained(model_name)

classifier = pipeline("image-classification", model=model, image_processor=processor)
print("[SUCCESS] AI Model Loaded.")
print("[SUCCESS] AI Model Loaded.")

# 4. Connect to Mobile Phone Video Stream
cap = cv2.VideoCapture(PHONE_STREAM_URL)
if not cap.isOpened():
    print(f"[ERROR] Cannot connect to phone camera stream at {PHONE_STREAM_URL}")
    print("Check: Are phone and laptop on the exact same Wi-Fi network?")
    exit()

# Variables for UI overlay
last_disease = "None (Point at leaf and press SPACE)"
last_severity_text = "N/A"
last_pesticide = "N/A"
last_organic = "N/A"
status_color = (255, 255, 255)

print("\n--- SYSTEM READY ---")
print("Align leaf in phone camera.")
print("Press SPACEBAR to scan and analyze.")
print("Press 'q' to quit.\n")

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    # Resize display frame for easy viewing
    frame = cv2.resize(frame, (800, 600))

    # --- On-Screen Diagnostic Card ---
    overlay = frame.copy()
    cv2.rectangle(overlay, (10, 10), (790, 160), (20, 20, 20), -1)
    frame = cv2.addWeighted(overlay, 0.7, frame, 0.3, 0)

    cv2.putText(frame, f"Condition: {last_disease}", (25, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, status_color, 2)
    cv2.putText(frame, f"Infection Severity: {last_severity_text}", (25, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
    cv2.putText(frame, f"Chemical Remedy: {last_pesticide}", (25, 105),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)
    cv2.putText(frame, f"Organic Remedy : {last_organic}", (25, 135),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 200, 200), 1)

    cv2.putText(frame, "SPACE: Scan Leaf | Q: Quit", (25, 580),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    cv2.imshow("Plant Doctor - Edge AI Diagnostic", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord(" "):
        print("\n[AI] Scanning current frame...")

        # Convert frame format for AI model
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb_frame)

        # AI Prediction
        predictions = classifier(pil_image)
        raw_label = predictions[0]["label"]
        confidence = predictions[0]["score"] * 100

        # Query Database
        data = REMEDY_DB.get(raw_label, {
            "crop": "Plant",
            "disease": raw_label.replace("___", " - "),
            "severity": 1 if "healthy" not in raw_label.lower() else 0,
            "chemical": "Broad-spectrum copper fungicide",
            "organic": "Neem oil solution (5ml/L)"
        })

        severity = data["severity"]
        last_disease = f"{data['crop']} - {data['disease']} ({confidence:.1f}%)"
        last_pesticide = data["chemical"]
        last_organic = data["organic"]

        if severity == 0:
            last_severity_text = "LEVEL 0: HEALTHY (0 LEDs)"
            status_color = (0, 255, 0)      # Green text
        elif severity == 1:
            last_severity_text = "LEVEL 1: MODERATE (1 LED ON)"
            status_color = (0, 255, 255)    # Yellow text
        else:
            last_severity_text = "LEVEL 2: SEVERE (2 LEDs ON)"
            status_color = (0, 0, 255)      # Red text

        # Send command to ESP32
        if esp32:
            packet = f"LEVEL:{severity}\n"
            esp32.write(packet.encode("utf-8"))

        print("--------------------------------------------------")
        print(f"DIAGNOSIS : {last_disease}")
        print(f"SEVERITY  : {last_severity_text}")
        print(f"CHEMICAL  : {last_pesticide}")
        print(f"ORGANIC   : {last_organic}")
        print("--------------------------------------------------")

    elif key == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
if esp32:
    esp32.close()