# Parent class (base state + encapsulation)
class Sensor:
    def __init__(self, name: str, pin: int, threshold: int):
        self.name = name
        self.pin = pin
        self.__threshold = threshold  # ENCAPSULATION: Private threshold

    def set_threshold(self, value: int):
        if value > 0:
            self.__threshold = value
        else:
            print(f"[{self.name}] Threshold must be > 0.")

    def get_threshold(self) -> int:
        return self.__threshold

    def check(self, reading: int) -> str:
        raise NotImplementedError("Child classes must override check()")


# INHERITANCE: Reuses name, pin, and threshold from Sensor
class GasSensor(Sensor):
    # POLYMORPHISM: Triggers when reading goes ABOVE threshold
    def check(self, reading: int) -> str:
        if reading >= self.get_threshold():
            return f"[ALERT] {self.name} (GPIO{self.pin}): Gas {reading} ppm >= {self.get_threshold()}"
        return f"[OK]    {self.name} (GPIO{self.pin}): Air normal ({reading} ppm)"


class RainSensor(Sensor):
    # POLYMORPHISM: Triggers when analog wetness reading drops BELOW threshold
    def check(self, reading: int) -> str:
        if reading <= self.get_threshold():
            return f"[ALERT] {self.name} (GPIO{self.pin}): Rain detected (ADC {reading})"
        return f"[OK]    {self.name} (GPIO{self.pin}): Dry (ADC {reading})"


# --- Test ---
gas = GasSensor("MQ2-Gas", pin=22, threshold=400)
rain = RainSensor("MH-Rain", pin=27, threshold=500)

gas.set_threshold(-10)  # Blocked by encapsulation

# Same .check() call on different objects -> different logic
readings = [(gas, 520), (rain, 850)]
for sensor, value in readings:
    print(sensor.check(value))