# init.py
import random

# Database settings
db_name = "server_room_data.db"
db_init = True  # True בפעם הראשונה, אחר כך False

# MQTT Settings
broker_ip = "broker.emqx.io"
port = 1883
broker_port = "1883" # עבור ה-GUI
username = ""
password = ""

# Topics - שמות שמתאימים לקוד ה-GUI וה-Manager שלך
base_topic = "server_room/monitor/"
pub_topic = base_topic + "status"
sub_topic = base_topic + "#"
comm_topic = base_topic # המנהל משתמש בזה כבסיס
manag_time = 5
conn_time = 0

# Thresholds
Water_max = 50.0
Elec_max = 1000.0
Temp_max = 28.0 # סף התראה לטמפרטורה