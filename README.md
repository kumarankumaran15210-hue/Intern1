# Raspberry Pi 4 Embedded Linux & Sensor Monitoring Internship (`Intern1`)

Embedded Linux, Python, and Embedded C projects developed for the **Raspberry Pi 4 (`BCM2711`)** during internship training. The repository progresses from basic GPIO sensor scripts and direct memory-mapped register (`MMIO`) C programs to production-style `systemd` background daemons and multithreaded CSV data loggers.

---

## Repository Structure & File Guide

```text
Intern1/
├── 01-systemd-sensor-monitor/
│   ├── monitor.py
│   ├── elang-sensor-monitor.service
│   └── sensor-ctl.sh
├── 02-multithreaded-csv-logger/
│   └── multithread_monitor.py
├── smoke & raindrop/
├── gassensor.py
├── pirsensor.py
├── rainwater.py
├── smoke_pinaddress.c
├── smoke_pinaddress
├── .gitignore
└── README.md
