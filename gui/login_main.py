"""
Main Login Window
Main application window with login integration
"""

from PyQt6.QtWidgets import (QMainWindow, QWidget, QPushButton, QLabel, 
                            QVBoxLayout, QHBoxLayout, QMenuBar, QStatusBar,
                            QToolBar, QMessageBox)
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtGui import QAction, QFont
from gui.login_dialog import LoginDialog
from gui.market_data_widget import MarketDataWidget
from config.settings import Settings


class LoginMainWindow(QMainWindow):
    def __init__(self, trader_api, md_api, db_manager, parent=None):
        super().__init__(parent)
        self.trader_api = trader_api
        self.md_api = md_api
        self.db_manager = db_manager
        
        self.login_dialog = None
        self.market_data_widget = None
        
        self.setup_ui()
        self.setup_menu()
        self.setup_toolbar()
        
    def setup_ui(self):
        self.setWindowTitle(Settings.WINDOW_TITLE)
        self.setGeometry(100, 100, 634, 368)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout()
        
        # Button layout
        button_layout = QHBoxLayout()
        
        # Login button
        self.btn_login = QPushButton("Login")
        self.btn_login.setFixedSize(75, 24)
        self.btn_login.clicked.connect(self.on_login_clicked)
        
        # Trading button
        self.btn_trading = QPushButton("Trading")
        self.btn_trading.setFixedSize(75, 24)
        self.btn_trading.setEnabled(False)  # Disabled until login
        self.btn_trading.clicked.connect(self.on_trading_clicked)
        
        button_layout.addWidget(self.btn_login)
        button_layout.addStretch()
        button_layout.addWidget(self.btn_trading)
        
        main_layout.addLayout(button_layout)
        
        # Status label
        self.lbl_status = QLabel("System Ready - Click Login to connect")
        font = QFont()
        font.setPointSize(Settings.DEFAULT_FONT_SIZE)
        self.lbl_status.setFont(font)
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_status.setStyleSheet("QLabel { color: blue; }")
        
        main_layout.addStretch()
        main_layout.addWidget(self.lbl_status)
        main_layout.addStretch()
        
        central_widget.setLayout(main_layout)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
    def setup_menu(self):
        menubar = self.menuBar()
        
        # System menu
        system_menu = menubar.addMenu("System")
        
        # Login action
        login_action = QAction("Login", self)
        login_action.triggered.connect(self.on_login_clicked)
        system_menu.addAction(login_action)
        
        # Logout action
        logout_action = QAction("Logout", self)
        logout_action.triggered.connect(self.on_logout_clicked)
        system_menu.addAction(logout_action)
        
        system_menu.addSeparator()
        
        # Exit action
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        system_menu.addAction(exit_action)
        
        # Trading menu
        trading_menu = menubar.addMenu("Trading")
        
        # Market data action
        md_action = QAction("Market Data", self)
        md_action.triggered.connect(self.on_market_data_clicked)
        trading_menu.addAction(md_action)
        
    def setup_toolbar(self):
        toolbar = QToolBar()
        self.addToolBar(toolbar)
        
        # Login toolbar button
        login_toolbar_action = QAction("Login", self)
        login_toolbar_action.triggered.connect(self.on_login_clicked)
        toolbar.addAction(login_toolbar_action)
        
        toolbar.addSeparator()
        
        # Market data toolbar button
        md_toolbar_action = QAction("Market Data", self)
        md_toolbar_action.triggered.connect(self.on_market_data_clicked)
        toolbar.addAction(md_toolbar_action)
        
    @pyqtSlot()
    def on_login_clicked(self):
        """Handle login button click"""
        if self.login_dialog is None:
            self.login_dialog = LoginDialog(self.trader_api, self.md_api, self)
            self.login_dialog.login_success.connect(self.on_login_successful)
            
        self.lbl_status.setText("Opening login dialog...")
        self.status_bar.showMessage("Connecting...")
        
        result = self.login_dialog.exec()
        
    @pyqtSlot()
    def on_login_successful(self):
        """Handle successful login"""
        self.lbl_status.setText("Login successful - System ready for trading")
        self.lbl_status.setStyleSheet("QLabel { color: green; }")
        self.status_bar.showMessage("Connected and logged in")
        
        # Enable trading functionality
        self.btn_trading.setEnabled(True)
        
        QMessageBox.information(self, "Success", "Login successful! System is ready for trading.")
        
    @pyqtSlot()
    def on_logout_clicked(self):
        """Handle logout"""
        try:
            self.trader_api.logout()
            self.md_api.logout()
            
            self.lbl_status.setText("Logged out - Click Login to reconnect")
            self.lbl_status.setStyleSheet("QLabel { color: blue; }")
            self.status_bar.showMessage("Disconnected")
            
            # Disable trading functionality
            self.btn_trading.setEnabled(False)
            
            # Close market data window if open
            if self.market_data_widget:
                self.market_data_widget.close()
                self.market_data_widget = None
                
        except Exception as e:
            QMessageBox.warning(self, "Logout Error", f"Error during logout: {str(e)}")
            
    @pyqtSlot()
    def on_trading_clicked(self):
        """Handle trading button click"""
        QMessageBox.information(self, "Trading", "Trading functionality will be implemented here")
        
    @pyqtSlot()
    def on_market_data_clicked(self):
        """Handle market data button click"""
        if not self.trader_api.is_connected():
            QMessageBox.warning(self, "Warning", "Please login first")
            return
            
        if self.market_data_widget is None:
            self.market_data_widget = MarketDataWidget(self.md_api, self.db_manager)
            
        self.market_data_widget.show()
        self.market_data_widget.raise_()
        self.market_data_widget.activateWindow()
        
    def closeEvent(self, event):
        """Handle application close event"""
        reply = QMessageBox.question(self, 'Exit', 
                                   'Are you sure you want to exit?',
                                   QMessageBox.StandardButton.Yes | 
                                   QMessageBox.StandardButton.No,
                                   QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            # Cleanup APIs
            try:
                self.trader_api.disconnect()
                self.md_api.disconnect()
            except:
                pass
            event.accept()
        else:
            event.ignore()