from gpiozero import DigitalInputDevice
from time import sleep

# Parent class
class InputSensor:

    def read(self):
        return False

    def cleanup(self):
        self._device.close()


# Rain sensor child class
class RainSensor(InputSensor):

    def __init__(self, pin):
        self._device = DigitalInputDevice(
            pin,
            pull_up=True,
            active_state=False
        )

    def read(self):
        return self._device.is_active


# PIR motion sensor child class
class MotionSensor(InputSensor):

    def __init__(self, pin):
        self._device = DigitalInputDevice(
            pin,
            pull_up=False,
            active_state=True
        )

    def read(self):
        return self._device.is_active


# Creating sensor objects
rain = RainSensor(27)
motion = MotionSensor(22)

# Polymorphism
sensors = [rain, motion]

try:
    while True:

        for sensor in sensors:

            status = sensor.read()

            if sensor == rain:
                print("Rain:", "Detected" if status else "Dry")

            else:
                print("Motion:", "Detected" if status else "No Motion")

        print("-------------------------")
        sleep(1)

except KeyboardInterrupt:
    print("\nMonitoring stopped")

finally:
    for sensor in sensors:
        sensor.cleanup()
