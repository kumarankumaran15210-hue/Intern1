## File & Folder Descriptions

### Folders
- **`01-systemd-sensor-monitor/`** — Contains the background `systemd` daemon setup for continuous smoke (`GPIO22`) and rain (`GPIO27`) monitoring using `gpioget`. Includes `monitor.py`, the `elang-sensor-monitor.service` unit file (with automatic restart and boot recovery), and the `sensor-ctl.sh` management script for checking service status and viewing `journalctl` logs.
- **`02-multithreaded-csv-logger/`** — Houses the concurrent Python logger (`multithread_monitor.py`) that polls `MQ2_Gas` (`GPIO22`) and `Raindrop` (`GPIO27`) in separate threads every second and records timestamps and event counts to `sensor_log.csv` with clean console output and graceful shutdown handling.
- **`smoke & raindrop/`** — Combined multi-sensor project integrating smoke and raindrop detection for simultaneous real-time monitoring.

### C & Compiled Binary
- **`smoke_pinaddress.c`** — Low-level embedded C source code demonstrating direct memory-mapped GPIO register access on the Raspberry Pi 4 via `/dev/mem` to read smoke sensor input.
- **`smoke_pinaddress`** — Compiled ARM64 executable built from `smoke_pinaddress.c` (requires `sudo` to run due to `/dev/mem` access).

### Python OOP Sensor Scripts
- **`sensor_monitor- Abstraction.py`** — Demonstrates the OOP **Abstraction** pillar by hiding low-level Raspberry Pi GPIO handling behind clean, reusable sensor interfaces.
- **`sensor_monitor - Inheritance & Polymorphism.py`** — Demonstrates **Inheritance** and **Polymorphism** using `gpiozero` with a base `InputSensor` class inherited by `RainSensor` and `MotionSensor`, providing unified `read()` and `cleanup()` methods.

### Standalone Python Sensor Scripts
- **`pirsensor.py`** — Standalone script to test and read motion detection triggers from the PIR motion sensor.
- **`rainwater.py`** — Standalone script to detect wet/dry states from the MH-RD raindrop sensor via its digital output (`DO`) pin without an external ADC.
- **`gassensor.py`** — Standalone script to monitor digital smoke/gas threshold alerts from the MQ-2 gas sensor.

### Repository Configuration
- **`README.md`** — Project documentation covering hardware setup, repository structure, and usage instructions.
- **`.gitignore`** — Specifies temporary files, compiled artifacts, logs, or cache files excluded from Git version control.
