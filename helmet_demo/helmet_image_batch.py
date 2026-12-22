from pathlib import Path
import cv2
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "helmet_baseline.pt"
SAMPLES_DIR = BASE_DIR / "samples"
OUTPUTS_DIR = BASE_DIR / "outputs"

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
NO_HELMET_KEYWORDS = ("without", "no_helmet", "no-helmet", "head")


def main() -> None:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    model = YOLO(str(MODEL_PATH))
    names = model.names
    print("Model classes:", names)

    conf_threshold = 0.45
    processed = 0

    for img_path in sorted(SAMPLES_DIR.iterdir()):
        if not img_path.is_file() or img_path.suffix.lower() not in IMAGE_EXTS:
            continue

        frame = cv2.imread(str(img_path))
        if frame is None:
            print(f"[SKIP] Unreadable image: {img_path.name}")
            continue

        h, w = frame.shape[:2]
        result = model.predict(source=frame, conf=conf_threshold, verbose=False)[0]

        with_helmet = 0
        without_helmet = 0

        for box in result.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            label = str(names.get(cls_id, cls_id)).strip()

            if any(k in label.lower() for k in NO_HELMET_KEYWORDS):
                without_helmet += 1
                color = (0, 0, 255)      # Red (BGR)
            else:
                with_helmet += 1
                color = (0, 255, 0)      # Green (BGR)

            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            x1, y1 = max(0, min(x1, w - 1)), max(0, min(y1, h - 1))
            x2, y2 = max(0, min(x2, w - 1)), max(0, min(y2, h - 1))

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(
                frame,
                f"{label} {conf:.2f}",
                (x1, max(20, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2,
                cv2.LINE_AA,
            )

        out_path = OUTPUTS_DIR / f"{img_path.stem}_helmet.jpg"
        cv2.imwrite(str(out_path), frame)
        processed += 1
        print(
            f"{img_path.name}: with_helmet={with_helmet}, "
            f"without_helmet={without_helmet} -> {out_path.name}"
        )

    if processed == 0:
        print(f"No images found in {SAMPLES_DIR}")


if __name__ == "__main__":
    main()