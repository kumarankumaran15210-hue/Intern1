from collections import Counter
from pathlib import Path
import cv2
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "yolo26n.pt"
OUTPUT_VIDEO = BASE_DIR / "outputs" / "detections.mp4"


def main() -> None:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    model = YOLO(str(MODEL_PATH))
    names = model.names  # All 80 COCO classes

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Could not open webcam 0.")
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 640
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 480
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 1.0 or fps > 60.0:
        fps = 25.0

    writer = cv2.VideoWriter(
        str(OUTPUT_VIDEO),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (w, h),
    )

    try:
        while True:
            ok, frame = cap.read()
            if not ok or frame is None:
                continue

            # No `classes=` filter -> detects across all classes in yolo26n.pt
            result = model.predict(
                source=frame,
                imgsz=640,
                conf=0.40,
                verbose=False,
            )[0]

            annotated = result.plot()
            counts = Counter()
            if result.boxes is not None and result.boxes.cls is not None:
                for cls_id in result.boxes.cls.int().cpu().tolist():
                    counts[names.get(cls_id, str(cls_id))] += 1

            summary = ", ".join(f"{k}:{v}" for k, v in counts.most_common(4)) or "none"
            hud = f"Total: {sum(counts.values())} | {summary} | q=quit"
            cv2.putText(
                annotated,
                hud,
                (12, 32),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 0),
                2,
                cv2.LINE_AA,
            )

            writer.write(annotated)
            cv2.imshow("YOLO26 Detect All", annotated)
            if (cv2.waitKey(1) & 0xFF) == ord("q"):
                break
    finally:
        cap.release()
        writer.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()