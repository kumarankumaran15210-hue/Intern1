import argparse
from pathlib import Path
import time
import cv2
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_MODEL = BASE_DIR / "models" / "helmet_baseline.pt"
NO_HELMET_KEYWORDS = ("without", "no_helmet", "no-helmet", "head")


class HelmetDetector:
    def __init__(self, model_path: Path, conf: float = 0.45):
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")
        self.model_path = model_path
        self.__conf = 0.45
        self.set_conf(conf)
        self.model = YOLO(str(model_path))
        self.names = self.model.names

    def set_conf(self, value: float) -> None:
        self.__conf = max(0.0, min(1.0, float(value)))

    def get_conf(self) -> float:
        return self.__conf

    def process_frame(self, frame):
        h, w = frame.shape[:2]
        result = self.model.predict(source=frame, conf=self.__conf, verbose=False)[0]

        with_helmet = 0
        without_helmet = 0

        for box in result.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            label = str(self.names.get(cls_id, cls_id)).strip()

            if any(k in label.lower() for k in NO_HELMET_KEYWORDS):
                without_helmet += 1
                color = (0, 0, 255)
            else:
                with_helmet += 1
                color = (0, 255, 0)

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

        cv2.putText(
            frame,
            f"Helmet: {with_helmet} | No Helmet: {without_helmet} | conf={self.__conf:.2f}",
            (12, 32),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            (255, 255, 0),
            2,
            cv2.LINE_AA,
        )
        return frame, with_helmet, without_helmet


def open_capture(source: str) -> cv2.VideoCapture:
    if source.isdigit():
        cap = cv2.VideoCapture(int(source))
    elif source.startswith(("rtsp://", "http://", "https://")):
        cap = cv2.VideoCapture(source, cv2.CAP_FFMPEG)
    else:
        cap = cv2.VideoCapture(source)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    return cap


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Live YOLO helmet detection.")
    parser.add_argument("--source", default="0", help="Webcam index, video path, or RTSP/HTTP URL")
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL, help="Path to helmet .pt weights")
    parser.add_argument("--conf", type=float, default=0.45, help="Initial confidence threshold")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    detector = HelmetDetector(model_path=args.model, conf=args.conf)
    print("Model classes:", detector.names)

    cap = open_capture(args.source)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open source: {args.source}")

    is_stream = args.source.startswith(("rtsp://", "http://", "https://"))

    try:
        while True:
            ok, frame = cap.read()
            if not ok or frame is None:
                if is_stream:
                    cap.release()
                    time.sleep(2.0)
                    cap = open_capture(args.source)
                    continue
                break

            annotated, ok_count, missing_count = detector.process_frame(frame)
            cv2.imshow("Live Helmet Detection", annotated)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key in (ord("+"), ord("=")):
                detector.set_conf(round(detector.get_conf() + 0.05, 2))
            elif key == ord("-"):
                detector.set_conf(round(detector.get_conf() - 0.05, 2))
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()