# Embedded Linux & Sensor Monitoring Internship (`Intern1`)

Embedded Linux, Python, and Embedded C projects built for the **Raspberry Pi 4 (`BCM2711`)** during internship training—progressing from standalone sensor scripts and register-level Memory-Mapped I/O (`MMIO`) C programs to `systemd` background daemons and multithreaded CSV loggers.

## Repository Contents

| Folder / File | Purpose |
| :--- | :--- |
| **`01-systemd-sensor-monitor/`** | Linux `systemd` background service (`monitor.py`, `elang-sensor-monitor.service`, `sensor-ctl.sh`) that continuously polls the MQ-2 smoke sensor (`GPIO 22`) and raindrop sensor (`GPIO 27`) via `libgpiod` (`gpioget`) with auto-boot and crash recovery. |
| **`02-multithreaded-csv-logger/`** | Object-oriented multithreaded Python logger (`multithread_monitor.py`) running independent worker threads per sensor (`MQ2GasSensor`, `RaindropSensor`) with thread-safe CSV event logging (`sensor_log.csv`). |
| **`smoke & raindrop/`** | Early combined sensor test scripts verifying simultaneous smoke and raindrop detection. |
| **`gassensor.py`** | Standalone Python script for reading digital alerts from the MQ-2 gas/smoke sensor. |
| **`pirsensor.py`** | Standalone Python script for monitoring an HC-SR501 PIR motion sensor over digital GPIO. |
| **`rainwater.py`** | Standalone Python script for polling the MH-RD raindrop sensor module (`LM393` comparator digital output). |
| **`smoke_pinaddress.c`** | Embedded C program using direct `/dev/mem` `mmap()` register access at Raspberry Pi 4 base address `0xFE200000` (`GPFSEL`, `GPPUPPDN`, `GPLEV0`) without high-level GPIO libraries. |
| **`smoke_pinaddress`** | Cross-compiled ARM64 (`aarch64`) Linux executable built from `smoke_pinaddress.c` for Raspberry Pi 4. |

## Hardware Pin Summary (Raspberry Pi 4 `BCM2711`)

* **MQ-2 Gas / Smoke Sensor (`DO`):** `GPIO 17` / `GPIO 22` / `GPIO 26` (Active-LOW, 3.3V divider protected)
* **Raindrop Sensor (`MH-RD` `DO`):** `GPIO 17` / `GPIO 27` (Active-LOW)
* **PIR Motion Sensor (`OUT`):** `GPIO 27` (Active-HIGH)

## Quick Run Commands

```bash
# 1. Start and check the systemd background monitor
sudo cp 01-systemd-sensor-monitor/elang-sensor-monitor.service /etc/systemd/system/
sudo systemctl enable --now elang-sensor-monitor.service
./01-systemd-sensor-monitor/sensor-ctl.sh status

# 2. Run the multithreaded CSV sensor logger
python3 02-multithreaded-csv-logger/multithread_monitor.py

# 3. Run the direct register-address C binary
chmod +x smoke_pinaddress && sudo ./smoke_pinaddress
