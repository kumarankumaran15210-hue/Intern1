from pathlib import Path
import cv2
from ultralytics import YOLO


class FaceDetector:
    def __init__(self, model_path: Path, conf: float = 0.50):
        self.model_path = model_path      # Public attribute (direct access)
        self.__conf = 0.50                # Private attribute (protected)
        self.set_conf(conf)               # Validate on startup
        self.model = YOLO(str(model_path))

    def set_conf(self, value: float) -> None:
        if 0.0 <= value <= 1.0:
            self.__conf = value

    def get_conf(self) -> float:
        return self.__conf

    def detect_frame(self, frame):
        result = self.model.predict(frame, conf=self.__conf, verbose=False)[0]
        annotated = result.plot()
        count = len(result.boxes)
        cv2.putText(
            annotated,
            f"Faces: {count} (conf={self.__conf:.2f})",
            (15, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 0, 0),
            1,
        )
        return annotated, count


def main() -> None:
    model_path = Path(__file__).resolve().parent / "models" / "model.pt"
    detector = FaceDetector(model_path=model_path, conf=0.55)

    cap = cv2.VideoCapture(0)
    try:
        while cap.isOpened():
            ok, frame = cap.read()
            if not ok:

                break

            annotated, count = detector.detect_frame(frame)
            cv2.imshow("Face Detection", annotated)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            elif key == ord("+") or key == ord("="):
                detector.set_conf(round(detector.get_conf() + 0.05, 2))
            elif key == ord("-"):
                detector.set_conf(round(detector.get_conf() - 0.05, 2))
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()