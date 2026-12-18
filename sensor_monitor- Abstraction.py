from abc import ABC, abstractmethod
from gpiozero import DigitalInputDevice
from time import sleep


# Task 1: Hardware abstraction
class HardwareComponent(ABC):

    @abstractmethod
    def cleanup(self):
        pass


# Task 2: Input sensor abstraction
class InputSensor(HardwareComponent):

    @abstractmethod
    def read(self):
        pass


# Actual rain sensor
class RainSensor(InputSensor):

    def __init__(self, pin):
        self.sensor = DigitalInputDevice(
            pin, pull_up=None, active_state=False
        )

    def read(self):
        return self.sensor.is_active

    def cleanup(self):
        self.sensor.close()
        print("Rain GPIO released")


# PIR smoke sensor
class PIRSensor(InputSensor):

    def __init__(self, pin):
        self.sensor = DigitalInputDevice(
            pin, pull_up=None, active_state=False
        )

    def read(self):
        return self.sensor.is_active

    def cleanup(self):
        self.sensor.close()
        print("PIR GPIO released")


rain = None
pir = None

try:
    rain = RainSensor(27)
    pir = PIRSensor(22)

    while True:

        print("Rain:", rain.read())
        print("Motion:", pir.read())

        sleep(1)

except KeyboardInterrupt:
    print("Program stopped")

finally:
    if rain is not None:
        rain.cleanup()

    if pir is not None:
        pir.cleanup()
