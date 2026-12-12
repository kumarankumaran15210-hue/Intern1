import time
from gpiozero import DigitalInputDevice


RAIN_DO_PIN = 22
GAS_DO_PIN = 268
# When specifying active_state, pull_up must be None
rain_sensor = DigitalInputDevice(RAIN_DO_PIN, pull_up=None, active_state=False)
gas_sensor = DigitalInputDevice(GAS_DO_PIN, pull_up=None, active_state=False)




def main():
    print("Monitoring rain and gas sensors... Press Ctrl+C to exit.")
    try:
        while True:
            rain_detected = rain_sensor.is_active
            gas_detected = gas_sensor.is_active


            rain_status = "RAIN DETECTED" if rain_detected else "Dry"
            gas_status = "GAS DETECTED" if gas_detected else "Normal"


            print(f"Rain: {rain_status:<14} | Gas: {gas_status}")
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        rain_sensor.close()
        gas_sensor.close()




if __name__ == "__main__":
    main()