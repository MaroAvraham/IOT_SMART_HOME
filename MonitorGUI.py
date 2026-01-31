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
import data_acq as da 

r = random.randrange(1, 100000)
clientname = "Monitor_GUI_Client_" + str(r)

class Mqtt_client(QObject):
    # הגדרת הסיגנלים ברמת המחלקה (חובה עבור PyQt)
    status_signal = pyqtSignal(bool, float)
    alarm_signal = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.broker = ''
        self.port = 1883
        self.clientname = clientname
        self.is_auto_active = False 
        self.on_connected_to_form = None
        
    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print("Connected!")
            if self.on_connected_to_form: self.on_connected_to_form()
            
    def on_message(self, client, userdata, msg):
        topic = msg.topic
        m_decode = str(msg.payload.decode("utf-8", "ignore"))
        
        if "Temperature:" in m_decode:
            try:
                # חילוץ ערך הטמפרטורה
                temp_value = float(m_decode.split("Temperature: ")[1].split(" ")[0])
                
                # בדיקה האם הטמפרטורה תקינה (לפי Temp_max מקובץ init)
                is_safe = temp_value <= Temp_max
                
                # שידור האות לעדכון ה-GUI (הסטטוס הויזואלי)
                self.status_signal.emit(is_safe, temp_value)
                
                if not is_safe:
                    log_msg = f"!!! ALERT !!! High Temp: {temp_value}°C"
                    mainwin.subscribeDock.update_mess_win(log_msg)
                    
            except Exception as e:
                print(f"Error parsing temperature: {e}")

    def connect_to(self):
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, self.clientname)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.connect(self.broker, self.port)
    
    def start_listening(self): self.client.loop_start()
    def subscribe_to(self, topic): self.client.subscribe(topic)
    def publish_to(self, topic, message): self.client.publish(topic, message)

class ConnectionDock(QDockWidget):
    def __init__(self, mc):
        QDockWidget.__init__(self)
        self.mc = mc
        self.mc.on_connected_to_form = self.on_connected
        
        self.eHostInput = QLineEdit(broker_ip)
        self.ePort = QLineEdit(str(port))
        self.eTopic = QLineEdit(sub_topic)
        
        self.eConnectbtn = QPushButton("Connect to Broker")
        self.eConnectbtn.clicked.connect(self.on_button_connect_click)
        self.eConnectbtn.setStyleSheet("height: 30px; font-weight: bold;")

        formLayout = QFormLayout()
        formLayout.addRow("Broker IP:", self.eHostInput)
        formLayout.addRow("Port:", self.ePort)
        formLayout.addRow("Sub Topic:", self.eTopic)
        formLayout.addRow("", self.eConnectbtn)
        
        widget = QWidget()
        widget.setLayout(formLayout)
        self.setWidget(widget)
        self.setWindowTitle("1. Connection Settings")

    def on_connected(self):
        self.eConnectbtn.setStyleSheet("background-color: green; color: white;")
        self.eConnectbtn.setText("CONNECTED")

    def on_button_connect_click(self):
        self.mc.broker = self.eHostInput.text()
        self.mc.port = int(self.ePort.text())
        self.mc.connect_to()
        self.mc.start_listening()

class ControlDock(QDockWidget):
    def __init__(self, mc):
        QDockWidget.__init__(self)
        self.mc = mc
        
        # --- תצוגת סטטוס בריאות המערכת ---
        self.lblStatus = QLabel("SYSTEM STATUS: WAITING")
        self.lblStatus.setAlignment(Qt.AlignCenter)
        self.lblStatus.setStyleSheet("""
            background-color: #7f8c8d; 
            color: white; 
            font-weight: bold; 
            font-size: 14px;
            padding: 15px; 
            border-radius: 8px;
        """)
        
        # כפתורי שליטה ידנית
        self.btnAcOn = QPushButton("FORCE AC: ON")
        self.btnAcOff = QPushButton("FORCE AC: OFF")
        self.btnAcOn.setStyleSheet("height: 35px; background-color: #ecf0f1;")
        self.btnAcOff.setStyleSheet("height: 35px; background-color: #ecf0f1;")
        
        self.btnAcOn.clicked.connect(lambda: self.manual_ac_control("ON"))
        self.btnAcOff.clicked.connect(lambda: self.manual_ac_control("OFF"))
        
        # חיבור האות לעדכון הסטטוס
        self.mc.status_signal.connect(self.update_status_display)
        
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Server Room Health:"))
        layout.addWidget(self.lblStatus)
        layout.addSpacing(15)
        layout.addWidget(QLabel("Emergency Manual Control:"))
        layout.addWidget(self.btnAcOn)
        layout.addWidget(self.btnAcOff)
        layout.addStretch() 
        
        widget = QWidget()
        widget.setLayout(layout)
        self.setWidget(widget)
        self.setWindowTitle("2. Real-Time Monitor")

    def update_status_display(self, is_ok, val):
        if is_ok:
            self.lblStatus.setText(f"SYSTEM HEALTH: OK")
            self.lblStatus.setStyleSheet("background-color: #27ae60; color: white; font-weight: bold; font-size: 14px; padding: 15px; border-radius: 8px;")
        else:
            self.lblStatus.setText(f"SYSTEM HEALTH: DANGER!\nHigh Temperture")
            self.lblStatus.setStyleSheet("background-color: #c0392b; color: white; font-weight: bold; font-size: 14px; padding: 15px; border-radius: 8px; border: 3px solid #f1c40f;")

    def manual_ac_control(self, state):
        self.mc.publish_to(comm_topic + "airconditioner/sub", state)
        mainwin.subscribeDock.update_mess_win(f"MANUAL OVERRIDE: AC set to {state}")

class SubscribeDock(QDockWidget):
    def __init__(self, mc):
        QDockWidget.__init__(self)
        self.mc = mc
        self.eRecMess = QTextEdit()
        self.eRecMess.setReadOnly(True)
        self.eRecMess.setStyleSheet("background-color: #1e1e1e; color: #ff9900; font-family: 'Consolas';")
        
        self.btnSub = QPushButton("Start Monitoring")
        self.btnSub.clicked.connect(lambda: self.mc.subscribe_to(mainwin.connectionDock.eTopic.text()))

        layout = QVBoxLayout()
        layout.addWidget(self.btnSub)
        layout.addWidget(self.eRecMess)
        
        widget = QWidget()
        widget.setLayout(layout)
        self.setWidget(widget)
        self.setWindowTitle("3. Activity Log")

    def update_mess_win(self, text):
        now = datetime.datetime.now().strftime('%H:%M:%S')
        self.eRecMess.append(f"[{now}] {text}")

class MainWindow(QMainWindow):
    def __init__(self):
        QMainWindow.__init__(self)
        self.mc = Mqtt_client()
        self.setGeometry(100, 100, 600, 500)
        self.setWindowTitle('IoT Server Room - Advanced Monitoring GUI')

        self.connectionDock = ConnectionDock(self.mc)
        self.controlDock = ControlDock(self.mc)
        self.subscribeDock = SubscribeDock(self.mc)
        
        self.addDockWidget(Qt.LeftDockWidgetArea, self.connectionDock)
        self.addDockWidget(Qt.LeftDockWidgetArea, self.controlDock)
        self.addDockWidget(Qt.RightDockWidgetArea, self.subscribeDock)

app = QApplication(sys.argv)
mainwin = MainWindow()
mainwin.show()
app.exec_()