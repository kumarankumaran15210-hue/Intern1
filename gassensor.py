import RPi.GPIO as GPIO
import time

# Set up GPIO using BCM numbering
GAS_PIN = 27
GPIO.setmode(GPIO.BCM)
GPIO.setup(GAS_PIN, GPIO.IN)

print("Gas sensor warming up... Please wait 20 seconds.")
time.sleep(20)
print("Monitoring started. Press CTRL+C to exit.")

try:
    while True:
        # MQ sensors typically output LOW (0) when gas is detected
        if GPIO.input(GAS_PIN) == GPIO.LOW:
            print("ALERT: Gas or smoke detected!")
        else:
            print("Status: Air is clean.")

        time.sleep(1)

except KeyboardInterrupt:
    print("\nProgram stopped by user.")

finally:
    GPIO.cleanup()