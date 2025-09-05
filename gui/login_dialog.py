"""
Login Dialog
Handles user authentication with SHFE servers
"""

import sys
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, 
                            QLineEdit, QPushButton, QLabel, QComboBox, 
                            QMessageBox, QTextEdit)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont
from config.settings import Settings


class LoginDialog(QDialog):
    login_success = pyqtSignal()
    
    def __init__(self, trader_api, md_api, parent=None):
        super().__init__(parent)
        self.trader_api = trader_api
        self.md_api = md_api
        self.request_id = 0
        self.front_id = 0
        self.session_id = 0
        self.user_id = ""
        
        self.setup_ui()
        self.setup_connections()
        
    def setup_ui(self):
        self.setWindowTitle("Trading System Login")
        self.setFixedSize(439, 374)
        self.setModal(True)
        
        # Main layout
        main_layout = QVBoxLayout()
        
        # Form layout for inputs
        form_layout = QFormLayout()
        
        # User ID input
        self.edt_user = QLineEdit()
        form_layout.addRow(QLabel("User ID:"), self.edt_user)
        
        # Password input
        self.edt_password = QLineEdit()
        self.edt_password.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow(QLabel("Password:"), self.edt_password)
        
        # Server selection
        self.combo_server = QComboBox()
        self.combo_server.addItem("1")
        self.combo_server.addItem("2") 
        self.combo_server.addItem("3")
        form_layout.addRow(QLabel("Server:"), self.combo_server)
        
        main_layout.addLayout(form_layout)
        
        # Login button
        button_layout = QHBoxLayout()
        self.btn_login = QPushButton("Login")
        button_layout.addStretch()
        button_layout.addWidget(self.btn_login)
        main_layout.addLayout(button_layout)
        
        # Status display
        self.lbl_status = QTextEdit()
        self.lbl_status.setMaximumHeight(120)
        self.lbl_status.setReadOnly(True)
        self.lbl_status.append("Ready to connect...")
        main_layout.addWidget(self.lbl_status)
        
        self.setLayout(main_layout)
        
    def setup_connections(self):
        self.btn_login.clicked.connect(self.on_login_clicked)
        
        # Connect to API callbacks
        self.trader_api.front_connected.connect(self.on_front_connected)
        self.trader_api.front_disconnected.connect(self.on_front_disconnected)
        self.trader_api.authenticate_response.connect(self.on_authenticate_response)
        self.trader_api.login_response.connect(self.on_login_response)
        
    def on_login_clicked(self):
        self.user_id = self.edt_user.text().strip()
        password = self.edt_password.text().strip()
        server_id = self.combo_server.currentText()
        
        if not self.user_id or not password:
            QMessageBox.warning(self, "Warning", "Please enter user ID and password")
            return
            
        if server_id not in Settings.SERVERS:
            QMessageBox.warning(self, "Warning", "Invalid server selection")
            return
            
        self.lbl_status.append(f"Connecting to server {server_id}...")
        
        # Get server configuration
        server_config = Settings.SERVERS[server_id]
        
        # Initialize APIs with server addresses
        try:
            self.trader_api.connect(server_config["trade_server"])
            self.md_api.connect(server_config["md_server"])
            self.lbl_status.append("Connecting to trading and market data servers...")
        except Exception as e:
            self.lbl_status.append(f"Connection error: {str(e)}")
            QMessageBox.critical(self, "Error", f"Failed to connect: {str(e)}")
            
    def on_front_connected(self):
        self.lbl_status.append("Connected to server successfully")
        self.authenticate_user()
        
    def on_front_disconnected(self, reason):
        self.lbl_status.append(f"Disconnected from server (reason: {reason})")
        
    def authenticate_user(self):
        self.lbl_status.append("Authenticating user...")
        self.lbl_status.append(f"BrokerID: {Settings.BROKER_ID}")
        self.lbl_status.append(f"AppID: {Settings.APP_ID}")
        self.lbl_status.append(f"UserID: {self.user_id}")
        
        auth_req = {
            'BrokerID': Settings.BROKER_ID,
            'UserID': self.user_id,
            'AuthCode': Settings.AUTH_CODE,
            'AppID': Settings.APP_ID,
            'UserProductInfo': 'PyTrader'  # Add explicit product info
        }
        
        try:
            result = self.trader_api.authenticate(auth_req, self.request_id)
            self.lbl_status.append(f"Authentication request sent, result: {result}")
            self.request_id += 1
        except Exception as e:
            self.lbl_status.append(f"Authentication error: {str(e)}")
            
    def on_authenticate_response(self, auth_field, rsp_info, request_id, is_last):
        if rsp_info and rsp_info.get('ErrorID', 0) == 0:
            self.lbl_status.append("Authentication successful")
            self.user_login()
        else:
            error_msg = rsp_info.get('ErrorMsg', 'Authentication failed') if rsp_info else 'Authentication failed'
            error_id = rsp_info.get('ErrorID', -1) if rsp_info else -1
            self.lbl_status.append(f"Authentication failed: {error_msg} (ID: {error_id})")
            
            # Show detailed error analysis
            from utils.ctp_validator import CTPValidator
            suggestions = CTPValidator.suggest_solutions(error_msg)
            self.lbl_status.append("--- Troubleshooting Suggestions ---")
            for suggestion in suggestions[:3]:  # Show first 3 suggestions
                self.lbl_status.append(suggestion)
            
            # For some errors, offer to try direct login (skip auth)
            if error_id in [-7, -8, -9]:  # Common auth-related error codes
                self.lbl_status.append("--- Attempting direct login (skip authentication) ---")
                self.user_login()  # Try login without authentication
            
    def user_login(self):
        self.lbl_status.append("Logging in...")
        
        login_req = {
            'BrokerID': Settings.BROKER_ID,
            'UserID': self.user_id,
            'Password': self.edt_password.text()
        }
        
        try:
            # Login to both APIs
            self.trader_api.user_login(login_req, self.request_id)
            self.md_api.user_login(login_req, self.request_id + 1)
            self.request_id += 2
        except Exception as e:
            self.lbl_status.append(f"Login error: {str(e)}")
            
    def on_login_response(self, login_field, rsp_info, request_id, is_last):
        if rsp_info and rsp_info.get('ErrorID', 0) == 0:
            if login_field:
                self.front_id = login_field.get('FrontID', 0)
                self.session_id = login_field.get('SessionID', 0)
                trading_day = login_field.get('TradingDay', '')
                
                self.lbl_status.append(f"Login successful!")
                self.lbl_status.append(f"Trading Day: {trading_day}")
                
                # Emit success signal and accept dialog
                self.login_success.emit()
                QTimer.singleShot(1000, self.accept)  # Close dialog after 1 second
        else:
            error_msg = rsp_info.get('ErrorMsg', 'Login failed') if rsp_info else 'Login failed'
            self.lbl_status.append(f"Login failed: {error_msg}")
            QMessageBox.critical(self, "Login Failed", error_msg)