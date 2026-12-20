from abc import ABC, abstractmethod

# ABSTRACTION: Defines the required controls without hardware register details
class Actuator(ABC):
    @abstractmethod
    def set_speed(self, percent: int):
        pass

    @abstractmethod
    def stop(self):
        pass


class ExhaustFan(Actuator):
    def __init__(self, name: str):
        self.name = name
        self.__speed = 0  # ENCAPSULATION: Private state hidden from outside code

    def set_speed(self, percent: int):
        if 0 <= percent <= 100:
            self.__speed = percent
            print(f"[{self.name}] Speed safely set to {self.__speed}%")
        else:
            print(f"[{self.name}] Rejected invalid speed ({percent}%). Keeping {self.__speed}%.")

    def get_speed(self) -> int:
        return self.__speed

    def stop(self):
        self.__speed = 0
        print(f"[{self.name}] Stopped (0%).")


# --- Test ---
fan = ExhaustFan("Lab-Fan")
fan.set_speed(75)     # Valid -> updates to 75%
fan.set_speed(250)    # Invalid -> blocked by encapsulation
fan.stop()            # Simple abstracted control