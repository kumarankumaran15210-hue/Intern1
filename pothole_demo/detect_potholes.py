from pathlib import Path
import cv2
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "best.pt"
SAMPLES_DIR = BASE_DIR / "samples"
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

model = YOLO(str(MODEL_PATH))

for img_path in sorted(SAMPLES_DIR.iterdir()):
    if not img_path.is_file() or img_path.suffix.lower() not in ALLOWED_EXTS:
        continue

    img = cv2.imread(str(img_path))
    if img is None:
        print(f"[SKIP] Could not read {img_path.name}")
        continue

    result = model.predict(source=img, conf=0.25, verbose=False)[0]
    boxes = result.boxes.xyxy

    for box in boxes:
        x1, y1, x2, y2 = map(int, box.tolist())
        cv2.rectangle(img, (x1, y1), (x2, y2), (0, 0, 255), 1)

    out_path = OUTPUTS_DIR / f"{img_path.stem}_detected.jpg"
    cv2.imwrite(str(out_path), img)
    print(f"{img_path.name}: {len(boxes)} pothole(s) detected -> saved {out_path.name}")
        
        
        

