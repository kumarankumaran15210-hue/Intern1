from abc import ABC, abstractmethod

# 1. ABSTRACTION: Contract every sensor must follow
class InputDevice(ABC):
    def __init__(self, label: str):
        self.label = label
        self.__event_count = 0  # 2. ENCAPSULATION: Protected counter

    def record_trigger(self):
        self.__event_count += 1

    def get_event_count(self) -> int:
        return self.__event_count

    @abstractmethod
    def is_triggered(self, simulated_state: int) -> bool:
        pass


# 3. INHERITANCE + 4. POLYMORPHISM
class SmokeSensor(InputDevice):
    # Active-LOW sensor: 0 means smoke detected
    def is_triggered(self, simulated_state: int) -> bool:
        return simulated_state == 0


class MotionSensor(InputDevice):
    # Active-HIGH sensor: 1 means motion detected
    def is_triggered(self, simulated_state: int) -> bool:
        return simulated_state == 1


# Supporting class for COMPOSITION
class Buzzer:
    def alert(self, source: str):
        print(f"  >> BUZZER ON! Triggered by {source}")


class SafetyHub:
    def __init__(self, devices: list[InputDevice]):
        self.devices = devices        # AGGREGATION: sensors passed in from outside
        self.buzzer = Buzzer()        # COMPOSITION: buzzer owned inside SafetyHub

    def scan(self, states: list[int]):
        for device, state in zip(self.devices, states):
            if device.is_triggered(state):  # Polymorphic call
                device.record_trigger()
                print(f"[TRIGGERED] {device.label} (Total: {device.get_event_count()})")
                self.buzzer.alert(device.label)
            else:
                print(f"[CLEAR]     {device.label}")


# --- Test ---
smoke = SmokeSensor("MQ2-Smoke")
motion = MotionSensor("PIR-Motion")

hub = SafetyHub([smoke, motion])
hub.scan([0, 0])   # Smoke=0 (Active-LOW -> triggered), Motion=0 (Active-HIGH -> clear)
hub.scan([1, 1])   # Smoke=1 (clear), Motion=1 (triggered)