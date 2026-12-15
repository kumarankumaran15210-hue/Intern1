#!/usr/bin/env python3
import csv
import os
import signal
import subprocess
import threading
import time
from datetime import datetime

PRINT_LOCK = threading.Lock()


def safe_print(message: str):
    """Thread-safe print wrapper to prevent overlapping console lines."""
    with PRINT_LOCK:
        print(message, flush=True)


class CSVLogger:
    """Thread-safe CSV logger for recording sensor events with timestamps."""

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.lock = threading.Lock()
        self._init_file()

    def _init_file(self):
        file_exists = os.path.isfile(self.filepath)
        with self.lock:
            with open(self.filepath, mode="a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                if not file_exists or os.path.getsize(self.filepath) == 0:
                    writer.writerow([
                        "Date",
                        "Time",
                        "Sensor",
                        "GPIO_Pin",
                        "Raw_Value",
                        "Status",
                        "Detected_Event_Count",
                    ])

    def log(self, sensor_name: str, pin: int, raw_val: str, status: str, event_count: int):
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")
        with self.lock:
            try:
                with open(self.filepath, mode="a", newline="", encoding="utf-8") as f:
                    writer = csv.writer(f)
                    writer.writerow([
                        date_str,
                        time_str,
                        sensor_name,
                        pin,
                        raw_val,
                        status,
                        event_count,
                    ])
            except OSError as e:
                safe_print(f"[CSV ERROR] Failed to write log: {e}")


class BaseSensor(threading.Thread):
    """Base class for GPIO sensors running in their own dedicated thread."""

    def __init__(
        self,
        name: str,
        gpio_pin: int,
        logger: CSVLogger,
        stop_event: threading.Event,
        active_low: bool = True,
        chip: str = "gpiochip0",
        interval: float = 1.0,
    ):
        super().__init__(name=f"{name}-Thread", daemon=True)
        self.sensor_name = name
        self.gpio_pin = gpio_pin
        self.logger = logger
        self.stop_event = stop_event
        self.active_low = active_low
        self.chip = chip
        self.interval = interval

        self.event_count = 0
        self._last_detected = False
        self._count_lock = threading.Lock()

    def read_gpio(self) -> str:
        """Reads a single GPIO line using libgpiod's gpioget."""
        result = subprocess.run(
            ["gpioget", "-c", self.chip, str(self.gpio_pin)],
            capture_output=True,
            text=True,
            check=True,
            timeout=2,
        )
        output = result.stdout.strip()
        if "=" in output:
            state_part = output.split("=")[-1].strip()
            return "0" if state_part in ("0", "inactive") else "1"
        return output

    def interpret_state(self, raw_val: str) -> tuple[bool, str]:
        """Determines whether the sensor is currently detecting an event."""
        if self.active_low:
            is_detected = raw_val == "0"
        else:
            is_detected = raw_val == "1"
        status_label = "DETECTED" if is_detected else "CLEAR"
        return is_detected, status_label

    def get_event_count(self) -> int:
        with self._count_lock:
            return self.event_count

    def run(self):
        safe_print(f"[{self.sensor_name}] Thread started on GPIO{self.gpio_pin} (active_low={self.active_low})")
        while not self.stop_event.is_set():
            loop_start = time.monotonic()
            try:
                raw_val = self.read_gpio()
                is_detected, status_label = self.interpret_state(raw_val)

                if is_detected and not self._last_detected:
                    with self._count_lock:
                        self.event_count += 1
                self._last_detected = is_detected

                current_count = self.get_event_count()
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                safe_print(
                    f"[{timestamp}] {self.sensor_name:<12} | GPIO{self.gpio_pin} | "
                    f"Raw={raw_val} | Status={status_label:<8} | Events={current_count}"
                )
                self.logger.log(
                    self.sensor_name,
                    self.gpio_pin,
                    raw_val,
                    status_label,
                    current_count,
                )

            except subprocess.CalledProcessError as e:
                err_msg = e.stderr.strip() if e.stderr else str(e)
                safe_print(f"[{self.sensor_name} ERROR] gpioget failed on GPIO{self.gpio_pin}: {err_msg}")
            except subprocess.TimeoutExpired:
                safe_print(f"[{self.sensor_name} ERROR] gpioget timed out on GPIO{self.gpio_pin}")
            except Exception as e:
                safe_print(f"[{self.sensor_name} ERROR] Unexpected error: {e}")

            elapsed = time.monotonic() - loop_start
            wait_time = max(0.0, self.interval - elapsed)
            self.stop_event.wait(wait_time)

        safe_print(f"[{self.sensor_name}] Thread stopped cleanly. Total events detected: {self.get_event_count()}")


class MQ2GasSensor(BaseSensor):
    """Dedicated class for the MQ2 Gas / Smoke Sensor."""

    def __init__(self, gpio_pin: int, logger: CSVLogger, stop_event: threading.Event, active_low: bool = True):
        super().__init__(
            name="MQ2_Gas",
            gpio_pin=gpio_pin,
            logger=logger,
            stop_event=stop_event,
            active_low=active_low,
        )


class RaindropSensor(BaseSensor):
    """Dedicated class for the Raindrop Sensor."""

    def __init__(self, gpio_pin: int, logger: CSVLogger, stop_event: threading.Event, active_low: bool = True):
        super().__init__(
            name="Raindrop",
            gpio_pin=gpio_pin,
            logger=logger,
            stop_event=stop_event,
            active_low=active_low,
        )


def main():
    csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sensor_log.csv")
    stop_event = threading.Event()

    def handle_shutdown(signum, frame):
        sig_name = signal.Signals(signum).name
        safe_print(f"\n[SYSTEM] Received {sig_name}. Stopping sensor threads gracefully...")
        stop_event.set()

    signal.signal(signal.SIGINT, handle_shutdown)
    signal.signal(signal.SIGTERM, handle_shutdown)

    logger = CSVLogger(csv_path)

    mq2_sensor = MQ2GasSensor(gpio_pin=22, logger=logger, stop_event=stop_event, active_low=True)
    rain_sensor = RaindropSensor(gpio_pin=27, logger=logger, stop_event=stop_event, active_low=True)

    sensors = [mq2_sensor, rain_sensor]

    safe_print(f"[SYSTEM] Starting multithreaded sensor monitoring. Logging to: {csv_path}")
    for sensor in sensors:
        sensor.start()

    try:
        while not stop_event.is_set():
            time.sleep(0.5)
    finally:
        stop_event.set()
        for sensor in sensors:
            sensor.join(timeout=3.0)

        safe_print("\n=== Final Session Summary ===")
        for sensor in sensors:
            safe_print(f"  {sensor.sensor_name} (GPIO{sensor.gpio_pin}): {sensor.get_event_count()} detected events")
        safe_print("[SYSTEM] Shutdown complete.")


if __name__ == "__main__":
    main()
