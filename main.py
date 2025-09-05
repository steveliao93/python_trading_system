#!/usr/bin/env python3
"""
Python Trading System - Main Application Entry Point
"""

import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from gui.login_main import LoginMainWindow
from api.trader_api import TraderAPI
from api.md_api import MarketDataAPI
from core.database import DatabaseManager


def main():
    app = QApplication(sys.argv)
    
    # Create flow directory for SHFE API
    if not os.path.exists("flow"):
        os.makedirs("flow")
    
    # Initialize APIs
    trader_api = TraderAPI()
    md_api = MarketDataAPI()
    db_manager = DatabaseManager()
    
    # Initialize database
    db_manager.init_database()
    
    # Create main window
    main_window = LoginMainWindow(trader_api, md_api, db_manager)
    main_window.show()
    
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())