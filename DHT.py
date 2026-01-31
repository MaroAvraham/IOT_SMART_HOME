import os
import sys
import PyQt5
import random
from PyQt5 import QtGui, QtCore, QtWidgets
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *
import paho.mqtt.client as mqtt
import time
import datetime
from init import *

# הגדרות לקוח
r = random.randrange(1, 10000000)
clientname = "DHT_Emulator_" + str(r)
update_rate = 5000 # 5 שניות
global CONNECTED
CONNECTED = False

class Mqtt_client(QObject):
    connected_signal = pyqtSignal(bool)

    def __init__(self):
        super().__init__()
        self.broker = ''
        self.port = 1883
        self.clientname = clientname
        self.username = username
        self.password = password
        
    def on_connect(self, client, userdata, flags, rc):
        global CONNECTED
        if rc == 0:
            print("DHT Connected!")
            CONNECTED = True
            self.connected_signal.emit(True)
        else:
            print("Connection failed")
            CONNECTED = False

    def on_disconnect(self, client, userdata, flags, rc=0):
        global CONNECTED
        CONNECTED = False
        self.connected_signal.emit(False)

    def connect_to(self):
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, self.clientname)
        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        if self.username:
            self.client.username_pw_set(self.username, self.password)
        self.client.connect(self.broker, self.port)
        self.client.loop_start()
    
    def publish_to(self, topic, message):
        if CONNECTED:
            self.client.publish(topic, message)

class ConnectionDock(QDockWidget):
    def __init__(self, mc):
        QDockWidget.__init__(self)
        self.mc = mc
        
        # שדות הזנה לחיבור ושליחה
        self.eHostInput = QLineEdit(broker_ip)
        self.ePort = QLineEdit(str(port))
        self.eTopic = QLineEdit(comm_topic + "DHT-1/pub")
        
        self.eConnectbtn = QPushButton("Enable Sensor & Connect")
        self.eConnectbtn.clicked.connect(self.on_button_connect_click)
        self.eConnectbtn.setStyleSheet("height: 30px; font-weight: bold;")
        
        self.Temperature = QLineEdit()
        self.Temperature.setReadOnly(True)
        self.Humidity = QLineEdit()
        self.Humidity.setReadOnly(True)

        formLayout = QFormLayout()
        formLayout.addRow("Broker Host:", self.eHostInput)
        formLayout.addRow("Port:", self.ePort)
        formLayout.addRow("Pub Topic:", self.eTopic)
        formLayout.addRow("", self.eConnectbtn)
        formLayout.addRow("Current Temp:", self.Temperature)
        formLayout.addRow("Current Hum:", self.Humidity)

        widget = QWidget()
        widget.setLayout(formLayout)
        self.setWidget(widget)
        self.setWindowTitle("DHT Sensor Settings")

    def on_button_connect_click(self):
        self.mc.broker = self.eHostInput.text()
        self.mc.port = int(self.ePort.text())
        self.mc.connect_to()
        self.eConnectbtn.setStyleSheet("background-color: green; color: white;")
        self.eConnectbtn.setText("Sensor Active")

class MainWindow(QMainWindow):
    def __init__(self):
        QMainWindow.__init__(self)
        self.mc = Mqtt_client()
        
        # טיימר לשליחת נתונים אוטומטית
        self.timer = QtCore.QTimer(self)
        self.timer.timeout.connect(self.update_and_send)
        self.timer.start(update_rate)
        
        self.setGeometry(50, 50, 350, 300)
        self.setWindowTitle('DHT')
        
        self.connectionDock = ConnectionDock(self.mc)
        self.addDockWidget(Qt.TopDockWidgetArea, self.connectionDock)

    def update_and_send(self):
        if CONNECTED:
            # ייצור נתונים אקראיים
            temp = round(20 + random.uniform(1, 15), 2)
            hum = round(40 + random.uniform(1, 20), 2)
            
            # פורמט הודעה שה-Manager מצפה לו
            current_data = f"From: DHT-1 Temperature: {temp} Humidity: {hum}"
            
            # עדכון ה-UI
            self.connectionDock.Temperature.setText(str(temp))
            self.connectionDock.Humidity.setText(str(hum))
            
            # שליחה לטופיק שהוזן בתיבת הטקסט
            target_topic = self.connectionDock.eTopic.text()
            self.mc.publish_to(target_topic, current_data)
            print(f"Sent to {target_topic}: {current_data}")

app = QApplication(sys.argv)
mainwin = MainWindow()
mainwin.show()
app.exec_()