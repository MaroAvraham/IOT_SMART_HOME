# Smart Server Room Climate Monitoring & HVAC Control System 🌡️❄️

An IoT-based real-time environmental monitoring and remote HVAC (AC) control system designed for server room climate management. Built with Python, SQLite, MQTT protocol, and dynamic GUI control for telemetry acquisition, data logging, and remote relay actuation.

---

## 📸 Overview & Architecture
The system continuously samples climate data (Temperature & Humidity) from DHT sensors, logs telemetry into a local SQLite database, and broadcasts updates over **MQTT**. Authorized operators can monitor live server room metrics and remotely toggle air conditioning units (HVAC Relays) via a dedicated desktop GUI interface.

```text
[DHT Sensor & Manual Button] ---> [data_acq.py / DHT.py] ---> [MQTT Broker / SQLite DB]
                                                                     |
                                                                     v
[Relay Actuator (AC Control)] <--- [manager.py / RELAY.py] <--- [MonitorGUI.py]
