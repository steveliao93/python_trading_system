"""
Trading System Configuration Settings
"""

class Settings:
    # SHFE Server Configuration
    SERVERS = {
        "1": {
            "md_server": "tcp://180.166.12.248:42213",
            "trade_server": "tcp://180.166.12.248:42205",
            "name": "Primary Server"
        },
        "2": {
            "md_server": "tcp://101.230.185.213:43213", 
            "trade_server": "tcp://101.230.185.213:43205",
            "name": "Secondary Server"
        },
        "3": {
            "md_server": "tcp://127.0.0.1:41213",
            "trade_server": "tcp://127.0.0.1:41205",
            "name": "Local Server"
        }
    }
    
    # Authentication Configuration
    BROKER_ID = "4020"
    AUTH_CODE = "L6HTO9EXQ83ASX36"
    APP_ID = "client_family_1.1"
    
    # Database Configuration
    DATABASE_PATH = "trading_system.db"
    
    # UI Configuration
    DEFAULT_FONT_SIZE = 14
    WINDOW_TITLE = "Python Trading System"
    
    # Trading Configuration
    DEFAULT_TRADING_DAY = ""
    REQUEST_TIMEOUT = 5000  # milliseconds