
<!DOCTYPE html>
<html lang="en">

<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>Sensor Hub | Raspberry Pi</title>

<style>

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Arial, sans-serif;
    background: #0b1220;
    color: #f1f5f9;
    min-height: 100vh;
}

/* HEADER */

header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 25px 8%;
    border-bottom: 1px solid #263449;
}

.logo {
    font-size: 25px;
    font-weight: bold;
    letter-spacing: 2px;
}

.logo span {
    color: #38bdf8;
}

.subtitle {
    color: #94a3b8;
    font-size: 12px;
    margin-top: 5px;
}

.connection {
    background: #123b32;
    color: #4ade80;
    padding: 10px 16px;
    border-radius: 30px;
    font-size: 13px;
}

/* MAIN */

.container {
    max-width: 1100px;
    margin: 45px auto;
    padding: 0 25px;
}

.section-title {
    font-size: 22px;
    margin-bottom: 10px;
}

.description {
    color: #94a3b8;
    margin-bottom: 30px;
    font-size: 14px;
}

/* SENSOR CARDS */

.sensor-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 25px;
}

.card {
    background: #141f32;
    border: 1px solid #263449;
    padding: 30px;
    border-radius: 18px;
    transition: 0.3s;
}

.card:hover {
    transform: translateY(-5px);
    border-color: #38bdf8;
}

.sensor-icon {
    font-size: 35px;
    margin-bottom: 20px;
}

.sensor-name {
    color: #94a3b8;
    font-size: 13px;
    letter-spacing: 1px;
}

.sensor-value {
    font-size: 28px;
    font-weight: bold;
    margin: 15px 0;
}

.safe {
    color: #4ade80;
}

.alert {
    color: #fb7185;
}

.sensor-pin {
    color: #64748b;
    font-size: 13px;
}

/* STATUS BADGE */

.status {
    display: inline-block;
    margin-top: 18px;
    padding: 7px 13px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: bold;
}

.normal {
    background: #123b32;
    color: #4ade80;
}

.danger {
    background: #451d2b;
    color: #fb7185;
}

/* SYSTEM PANEL */

.system-panel {
    margin-top: 30px;
    background: #141f32;
    border: 1px solid #263449;
    border-radius: 18px;
    padding: 25px;
}

.system-panel h3 {
    margin-bottom: 20px;
}

.info-row {
    display: flex;
    justify-content: space-between;
    padding: 13px 0;
    border-bottom: 1px solid #263449;
    color: #94a3b8;
    font-size: 14px;
}

.info-row:last-child {
    border-bottom: none;
}

.info-row span:last-child {
    color: #f1f5f9;
}

/* ACTIVITY */

.activity {
    margin-top: 30px;
    background: #141f32;
    padding: 25px;
    border-radius: 18px;
    border: 1px solid #263449;
}

.activity h3 {
    margin-bottom: 15px;
}

#log {
    color: #94a3b8;
    font-size: 13px;
    line-height: 2;
}

footer {
    text-align: center;
    color: #64748b;
    padding: 35px;
    font-size: 12px;
}

/* MOBILE */

@media(max-width: 650px) {

    header {
        padding: 20px;
    }

    .logo {
        font-size: 19px;
    }

    .sensor-grid {
        grid-template-columns: 1fr;
    }

    .container {
        margin: 30px auto;
    }

    .card {
        padding: 23px;
    }

}

</style>
</head>

<body>

<header>

    <div>
        <div class="logo">SENSOR<span>HUB</span></div>
        <div class="subtitle">RASPBERRY PI · IoT MONITORING</div>
    </div>

    <div class="connection" id="connection">
        ● CONNECTING
    </div>

</header>


<div class="container">

    <h2 class="section-title">System Overview</h2>

    <p class="description">
        Real-time environmental sensor monitoring dashboard
    </p>


    <div class="sensor-grid">

        <!-- RAIN SENSOR -->

        <div class="card">

            <div class="sensor-icon">🌧️</div>

            <div class="sensor-name">RAIN SENSOR</div>

            <div class="sensor-value safe" id="rain">
                Loading...
            </div>

            <div class="sensor-pin">GPIO 22 · Digital Input</div>

            <div class="status normal" id="rainStatus">
                WAITING
            </div>

        </div>


        <!-- GAS SENSOR -->

        <div class="card">

            <div class="sensor-icon">💨</div>

            <div class="sensor-name">GAS / SMOKE SENSOR</div>

            <div class="sensor-value safe" id="gas">
                Loading...
            </div>

            <div class="sensor-pin">Digital Input</div>

            <div class="status normal" id="gasStatus">
                WAITING
            </div>

        </div>

    </div>


    <!-- SYSTEM INFORMATION -->

    <div class="system-panel">

        <h3>System Information</h3>

        <div class="info-row">
            <span>Device</span>
            <span>Raspberry Pi</span>
        </div>

        <div class="info-row">
            <span>Web Server</span>
            <span>Flask</span>
        </div>

        <div class="info-row">
            <span>Connection</span>
            <span id="serverStatus">Connecting...</span>
        </div>

        <div class="info-row">
            <span>Last Updated</span>
            <span id="lastUpdate">--</span>
        </div>

        <div class="info-row">
            <span>Refresh Interval</span>
            <span>1 Second</span>
        </div>

    </div>


    <!-- ACTIVITY LOG -->

    <div class="activity">

        <h3>Recent Activity</h3>

        <div id="log">
            Waiting for sensor data...
        </div>

    </div>

</div>


<footer>
    SENSORHUB | Raspberry Pi Environmental Monitoring System
</footer>


<script>

let previousRain = null;
let previousGas = null;

function updateSensors() {

    fetch('/data')
    .then(response => {

        if (!response.ok) {
            throw new Error("Server error");
        }

        return response.json();

    })

    .then(data => {

        const rain = document.getElementById("rain");
        const gas = document.getElementById("gas");

        const rainStatus = document.getElementById("rainStatus");
        const gasStatus = document.getElementById("gasStatus");

        // RAIN SENSOR

        rain.innerText = data.rain;

        rain.className = "sensor-value " +
            (data.rain_detected ? "alert" : "safe");

        rainStatus.innerText =
            data.rain_detected ? "RAIN DETECTED" : "NORMAL";

        rainStatus.className = "status " +
            (data.rain_detected ? "danger" : "normal");


        // GAS SENSOR

        gas.innerText = data.gas;

        gas.className = "sensor-value " +
            (data.gas_detected ? "alert" : "safe");

        gasStatus.innerText =
            data.gas_detected ? "GAS DETECTED" : "NORMAL";

        gasStatus.className = "status " +
            (data.gas_detected ? "danger" : "normal");


        // CONNECTION STATUS

        document.getElementById("connection").innerText =
            "● ONLINE";

        document.getElementById("serverStatus").innerText =
            "Connected";

        document.getElementById("lastUpdate").innerText =
            data.timestamp || new Date().toLocaleTimeString();


        // ACTIVITY LOG

        if (previousRain !== data.rain_detected) {

            addLog("Rain sensor: " + data.rain);

            previousRain = data.rain_detected;
        }

        if (previousGas !== data.gas_detected) {

            addLog("Gas sensor: " + data.gas);

            previousGas = data.gas_detected;
        }

    })

    .catch(error => {

        document.getElementById("connection").innerText =
            "● OFFLINE";

        document.getElementById("serverStatus").innerText =
            "Connection Failed";

    });

}


// ADD ACTIVITY LOG

function addLog(message) {

    const log = document.getElementById("log");

    const entry = document.createElement("div");

    entry.innerText =
        new Date().toLocaleTimeString() + " - " + message;

    log.prepend(entry);

    // Keep only latest 10 events

    while (log.children.length > 10) {
        log.removeChild(log.lastChild);
    }

}


// INITIAL UPDATE

updateSensors();


// AUTO UPDATE EVERY SECOND

setInterval(updateSensors, 1000);

</script>

</body>
</html>
