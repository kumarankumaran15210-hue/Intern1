from pathlib import Path
import cv2
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent
# Use either a face .pt checkpoint or an exported *_ncnn_model folder on Pi 4
MODEL_PATH = BASE_DIR / "models" / "face_yolov8n.pt"
OUTPUT_PATH = BASE_DIR / "outputs" / "faces_pi.mp4"


def main() -> None:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Face model not found: {MODEL_PATH}")

    model = YOLO(str(MODEL_PATH))

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Could not open camera index 0.")
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 640
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 480
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 1.0 or fps > 60.0:
        fps = 20.0

    writer = cv2.VideoWriter(
        str(OUTPUT_PATH),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (w, h),
    )

    try:
        while True:
            ok, frame = cap.read()
            if not ok or frame is None:
                continue

            # Lower imgsz (e.g. 416 or 320) if Pi 4 CPU lags
            result = model.predict(source=frame, imgsz=640, conf=0.50, verbose=False)[0]
            count = 0

            if result.boxes is not None:
                for box in result.boxes:
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                    score = float(box.conf[0])
                    count += 1
                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv2.putText(
                        frame,
                        f"Face ({score:.2f})",
                        (x1, max(24, y1 - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.65,
                        (0, 255, 0),
                        2,
                        cv2.LINE_AA,
                    )

            cv2.putText(
                frame,
                f"Faces: {count} | q=quit",
                (12, 32),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (255, 255, 0),
                2,
                cv2.LINE_AA,
            )

            writer.write(frame)
            cv2.imshow("Pi Face Detection", frame)
            if (cv2.waitKey(1) & 0xFF) == ord("q"):
                break
    finally:
        cap.release()
        writer.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()