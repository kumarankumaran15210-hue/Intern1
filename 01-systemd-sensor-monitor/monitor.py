#!/usr/bin/env python3
import signal
import subprocess
import sys
import time

CHIP = "gpiochip0"
SMOKE_PIN = "22"
RAIN_PIN = "27"
POLL_INTERVAL = 3.0

running = True


def handle_signal(signum, frame):
    global running
    running = False


signal.signal(signal.SIGTERM, handle_signal)
signal.signal(signal.SIGINT, handle_signal)


def parse_gpioget_output(raw_output: str) -> list[str]:
    tokens = raw_output.strip().split()
    values = []
    for token in tokens:
        if "=" in token:
            state = token.split("=")[-1].strip()
            values.append("0" if state in ("0", "inactive") else "1")
        else:
            values.append(token)
    return values


def main():
    print(f"Sensor monitor started (GPIO{SMOKE_PIN}=smoke, GPIO{RAIN_PIN}=rain via gpioget)", flush=True)

    while running:
        try:
            result = subprocess.run(
                ["gpioget", "-c", CHIP, SMOKE_PIN, RAIN_PIN],
                capture_output=True,
                text=True,
                check=True,
                timeout=2,
            )
            values = parse_gpioget_output(result.stdout)
            if len(values) != 2:
                raise ValueError(f"Unexpected gpioget output: {result.stdout.strip()}")

            smoke_raw, rain_raw = values[0], values[1]
            smoke_state = "DETECTED" if smoke_raw == "0" else "CLEAR"
            rain_state = "DETECTED" if rain_raw == "0" else "CLEAR"

            print(
                f"STATE=OK smoke={smoke_state} (raw={smoke_raw}) rain={rain_state} (raw={rain_raw})",
                flush=True,
            )

        except subprocess.CalledProcessError as e:
            print(f"STATE=ERROR msg={e}", flush=True)
        except Exception as e:
            print(f"STATE=ERROR msg={e}", flush=True)

        time.sleep(POLL_INTERVAL)

    print("Sensor monitor stopped cleanly.", flush=True)
    sys.exit(0)


if __name__ == "__main__":
    main()
