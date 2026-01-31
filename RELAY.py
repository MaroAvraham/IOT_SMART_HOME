import os
import sys
import PyQt5
import random
from PyQt5 import QtGui, QtCore, QtWidgets
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *
import paho.mqtt.client as mqtt
import datetime
from init import *

r = random.randrange(1, 10000000)
clientname = "Relay_Client_" + str(r)

class Mqtt_client(QObject):
    connected_signal = pyqtSignal()
    message_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.broker = ''
        self.port = 1883
        self.clientname = clientname

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.connected_signal.emit()

    def on_message(self, client, userdata, msg):
        m_decode = str(msg.payload.decode("utf-8", "ignore"))
        self.message_signal.emit(m_decode)
        payload = str(msg.payload.decode("utf-8"))
        if payload == "ON":
            self.status = "Active"

    def connect_to(self):
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, self.clientname)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.connect(self.broker, self.port)
        self.client.loop_start()

    def subscribe_to(self, topic):
        self.client.subscribe(topic)

class ConnectionDock(QDockWidget):
    def __init__(self, mc):
        QDockWidget.__init__(self)
        self.mc = mc
        
        self.eHostInput = QLineEdit(broker_ip)
        self.ePort = QLineEdit(str(port))
        self.eTopic = QLineEdit(comm_topic + "airconditioner/sub")
        
        self.eConnectbtn = QPushButton("Connect")
        self.eConnectbtn.clicked.connect(self.on_button_connect_click)
        
        # --- עיצוב מינימליסטי לסטטוס ---
        self.statusIndicator = QLabel()
        self.statusIndicator.setFixedSize(20, 20) # נורית קטנה
        self.statusIndicator.setStyleSheet("background-color: #333; border-radius: 10px;") # אפור כבוי
        
        self.statusText = QLabel("Device: OFF")
        self.statusText.setStyleSheet("font-weight: bold; color: #555;")

        statusLayout = QHBoxLayout()
        statusLayout.addWidget(self.statusIndicator)
        statusLayout.addWidget(self.statusText)
        statusLayout.addStretch()

        formLayout = QFormLayout()
        formLayout.addRow("Host:", self.eHostInput)
        formLayout.addRow("Topic:", self.eTopic)
        formLayout.addRow("", self.eConnectbtn)
        formLayout.addRow("Status:", statusLayout)

        widget = QWidget()
        widget.setLayout(formLayout)
        self.setWidget(widget)
        self.setWindowTitle("Relay Controller")

    def on_button_connect_click(self):
        self.mc.broker = self.eHostInput.text()
        self.mc.port = int(self.ePort.text())
        self.mc.connect_to()
        self.mc.subscribe_to(self.eTopic.text())
        self.eConnectbtn.setStyleSheet("background-color: #2ecc71; color: white;")

    def update_ui_state(self, text):
    # ננקה רווחים או תווים נסתרים מההודעה כדי למנוע טעויות
        command = text.strip().upper() 
        
        if command == "ON" or "SET" in command:
            self.statusIndicator.setStyleSheet("background-color: #e74c3c; border-radius: 10px;") # אדום דולק
            self.statusText.setText("Device: RUNNING")
            self.statusText.setStyleSheet("font-weight: bold; color: #e74c3c;")
        
        elif command == "OFF":
            self.statusIndicator.setStyleSheet("background-color: #333; border-radius: 10px;") # אפור כבוי
            self.statusText.setText("Device: OFF")
            self.statusText.setStyleSheet("font-weight: bold; color: #555;")
class MainWindow(QMainWindow):
    def __init__(self):
        QMainWindow.__init__(self)
        self.mc = Mqtt_client()
        self.mc.message_signal.connect(self.handle_message)
        self.setGeometry(400, 300, 300, 200)
        self.connectionDock = ConnectionDock(self.mc)
        self.addDockWidget(Qt.TopDockWidgetArea, self.connectionDock)
        self.setWindowTitle("RELAY")


    def handle_message(self, message):
        self.connectionDock.update_ui_state(message)

app = QApplication(sys.argv)
mainwin = MainWindow()
mainwin.show()
app.exec_()