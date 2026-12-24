# Embedded Sensors & OpenCV Vision Internship Repository

A workspace repository combining Linux/Raspberry Pi sensor scripts, C cross-compilation samples, Python OOP sensor monitors, and YOLO/OpenCV computer vision demos[cite: 4, 5].

## Repository Structure (File-by-File)

### Folders
- **`01-systemd-sensor-monitor/`** — Systemd-based sensor monitoring project directory (service/unit and runner files reside inside this folder)[cite: 5].
  - *Usage:* Inspect the unit/script files inside the folder, install/enable under `systemd` on Linux/Raspberry Pi, and check logs with `journalctl`.
- **`02-multithreaded-csv-logger/`** — Multithreaded sensor data logging directory that writes readings to CSV[cite: 5].
  - *Usage:* Run the logger entry script inside this folder with a configured output path and verify thread-safe CSV headers/rows.
- **`face_demo/`** — Webcam face detection demo[cite: 4, 5].
  - `detect_face_webcam.py` — Captures frames via OpenCV and runs face detection[cite: 4].
  - `model.pt` — Face detection checkpoint loaded by `detect_face_webcam.py`[cite: 4].
  - *Usage:* `python face_demo/detect_face_webcam.py` (press `q` to quit if configured).
- **`helmet_demo/`** — Safety helmet detection demo (commit notes reference YOLO11n weights)[cite: 4, 5].
  - `best.pt` — Trained helmet detection checkpoint[cite: 4].
  - `helmet_image_batch.py` — Batch image inference script for helmet checks[cite: 4].
  - `helmet_live_detector.py` — Live camera/video stream helmet detector[cite: 4].
  - *Usage:* Run `helmet_image_batch.py` for folder/image checks and `helmet_live_detector.py` for live feeds[cite: 4].
- **`pothole_demo/`** — Road-surface pothole detection demo[cite: 4, 5].
  - `best.pt` — Trained pothole detection checkpoint[cite: 4].
  - `detect_potholes.py` — Runs pothole inference with OpenCV/Ultralytics[cite: 4].
  - `requirements.txt` — Dependency list scoped to the pothole demo[cite: 4].
  - *Usage:* `pip install -r pothole_demo/requirements.txt && python pothole_demo/detect_potholes.py`[cite: 4].
- **`smoke & raindrop/`** — Additional internship project folder for smoke and raindrop sensor files (rename to `smoke_and_raindrop/` if you want cleaner shell/CLI paths without spaces)[cite: 5].

### Root Files
- **`.gitignore`** — Excludes build artifacts, caches, virtual environments, or temporary outputs from Git commits[cite: 5].
- **`README.md`** — Repository overview and usage guide[cite: 5].
- **`gassensor.py`** — Standalone gas sensor reading/monitoring script[cite: 5].
  - *Usage:* `python gassensor.py`
- **`pirsensor.py`** — Standalone PIR motion sensor script[cite: 5].
  - *Usage:* `python pirsensor.py`
- **`rainwater.py`** — Standalone raindrop/water sensor script[cite: 5].
  - *Usage:* `python rainwater.py`
- **`sensor_monitor- Abstraction.py`** — OOP study script demonstrating abstraction for sensor monitoring[cite: 5].
- **`sensor_monitor -Encapsulation`** — OOP study script/file demonstrating encapsulation (consider adding a `.py` extension if it is Python)[cite: 5].
- **`sensor_monitor-Composition`** — OOP study script/file demonstrating composition (consider adding a `.py` extension if it is Python)[cite: 5].
- **`sensor_monitor - Abstraction & Encapsulation.py`** — Combined OOP example (abstraction + encapsulation)[cite: 5].
- **`sensor_monitor - Inheritance & Polymorphism.py`** — Combined OOP example (inheritance + polymorphism)[cite: 5].
- **`sensor_monitor - Inheritance , Encapsulation & ...`** — Combined OOP example covering multiple pillars (filename appears truncated in the upload)[cite: 5].
- **`sensor_monitor - All 4 OOPS concepts.py`** — Reference script combining abstraction, encapsulation, inheritance, and polymorphism[cite: 5].
  - *Usage:* `python "sensor_monitor - All 4 OOPS concepts.py"` (or run the specific concept file you are reviewing).
- **`smoke_pinaddress.c`** — C source file defining/testing smoke sensor pin address mapping for cross-compilation[cite: 5].
- **`smoke_pinaddress`** — Compiled/cross-compiled binary or output artifact corresponding to `smoke_pinaddress.c` (verify whether binaries should stay tracked or move to Releases/Git LFS)[cite: 5].

## Additional Files Needed for the OpenCV Projects

Currently, the three OpenCV folders are minimal demos (`face_demo/` and `helmet_demo/` do not yet have their own `requirements.txt` or per-folder `README.md`, and none of them document export/runtime contracts)[cite: 4, 5]. Recommended additions:

1. **Per-project dependency manifests:**
   - `face_demo/requirements.txt` — Pin `ultralytics`, `opencv-python`, and `numpy` for PC `.pt` runs (plus `onnx`/`onnxslim` if exporting).
   - `helmet_demo/requirements.txt` — Pin PC `.pt` dependencies, and add a separate `requirements-pi-onnx.txt` (`onnxruntime`, `opencv-python`, `numpy`) for Raspberry Pi ONNX deployment.
2. **Per-project documentation & config:**
   - `face_demo/README.md`, `helmet_demo/README.md`, `pothole_demo/README.md` — Document camera index, `imgsz`, `conf` threshold, and class IDs (`model.names`)[cite: 4].
   - `config.yaml` (or `.env.example`) per demo — Avoid hardcoding camera IDs, RTSP URLs, or output paths inside `.py` files.
3. **Edge deployment & verification assets:**
   - `models/` / exported artifacts (`.onnx` or `*_ncnn_model/` with `metadata.yaml`) — Store edge-ready exports separately from training checkpoints, or manage large `.pt`/`.onnx` files via Git LFS / GitHub Releases.
   - `samples/` (small test images/clips) & `outputs/` (ignored in `.gitignore`) — Standardize input/output smoke tests.
   - `tests/smoke_check.py` — Quick script to verify `YOLO(weights).names` loads and a dummy frame runs without errors.
4. **Repo hygiene:**
   - Standardize filenames (remove spaces/missing `.py` extensions on root OOP scripts and `smoke & raindrop/`).
   - Decide whether compiled outputs like `smoke_pinaddress` belong in Git or behind a `Makefile` build target.

## Quick Setup
```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r pothole_demo/requirements.txt
