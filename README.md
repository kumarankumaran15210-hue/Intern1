# Intern1
Raspberry Pi 4-based multi-sensor IoT monitoring web app integrating PIR, Raindrop, and Gas sensors with a Python backend and HTML localhost dashboard. Developed during my Embedded &amp; IoT internship at Ruru Tek, Chennai.

# Multi-Sensor IoT Monitoring System (Raspberry Pi 4)

A lightweight embedded IoT web application developed during my internship at **Ruru Tek, Chennai** (an MNC specializing in Embedded Systems & IoT design and manufacturing). This project reads real-time environmental data from PIR, Raindrop, and Gas sensors connected to a Raspberry Pi 4 and serves live status updates through a localhost web interface.

## Hardware Components
* **Controller:** Raspberry Pi 4
* **Motion Detection:** PIR Sensor
* **Weather/Moisture Detection:** Raindrop Sensor
* **Air Quality/Safety:** Gas Sensor

## Project Files
This application runs using 3 core files executed locally on the Raspberry Pi 4:
1. **`app.py`**  – Main Python backend/server handling sensor polling and localhost routing.
2. **`index.html`**  – Frontend dashboard displaying live sensor readings in the browser.
3. **`gassensor.py`**  – Python script for interfacing with the Gas sensor GPIO pins.
4. **`pirsensor.py`**  – Python script for interfacing with the PIR sensor GPIO pins.
5. **`rainwater.py`**  – Python script for interfacing with the moisture sensor GPIO pins.

## How to Run (Localhost)
1. Clone the repository on your Raspberry Pi 4:
   ```bash
   git clone [https://github.com/](https://github.com/)kumarankumaran15210-hue/Intern1.git
   cd python3 app.py
