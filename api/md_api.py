"""
Market Data API
Handles SHFE market data subscription and callbacks
"""

import time
import threading
from typing import Dict, List, Optional, Callable
from PyQt6.QtCore import QObject, pyqtSignal
from config.settings import Settings


class MarketDataSPI(QObject):
    """Market Data SPI (Service Provider Interface) - Callback handler"""
    
    front_connected = pyqtSignal()
    front_disconnected = pyqtSignal(int)
    heartbeat_warning = pyqtSignal(int)
    login_response = pyqtSignal(dict, dict, int, bool)
    logout_response = pyqtSignal(dict, dict, int, bool)
    error_response = pyqtSignal(dict, int, bool)
    market_data_update = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.status = "disconnected"  # disconnected, connected, login_successful, login_failed
        
    def on_front_connected(self):
        """Called when connected to market data front server"""
        self.status = "connected"
        self.front_connected.emit()
        
    def on_front_disconnected(self, reason: int):
        """Called when disconnected from market data server"""
        self.status = "disconnected"
        self.front_disconnected.emit(reason)
        
    def on_heartbeat_warning(self, time_lapse: int):
        """Called when heartbeat timeout warning"""
        self.heartbeat_warning.emit(time_lapse)
        
    def on_user_login_response(self, login_field: Dict, rsp_info: Dict, request_id: int, is_last: bool):
        """Handle user login response"""
        if rsp_info and rsp_info.get('ErrorID', 0) == 0:
            self.status = "login_successful"
        else:
            self.status = "login_failed"
        self.login_response.emit(login_field, rsp_info, request_id, is_last)
        
    def on_user_logout_response(self, logout_field: Dict, rsp_info: Dict, request_id: int, is_last: bool):
        """Handle user logout response"""
        self.logout_response.emit(logout_field, rsp_info, request_id, is_last)
        
    def on_error_response(self, rsp_info: Dict, request_id: int, is_last: bool):
        """Handle error response"""
        self.error_response.emit(rsp_info, request_id, is_last)
        
    def on_market_data(self, market_data: Dict):
        """Handle market data update"""
        self.market_data_update.emit(market_data)


class MarketDataAPI(QObject):
    """Market Data API Wrapper"""
    
    def __init__(self):
        super().__init__()
        self.spi = MarketDataSPI()
        self.api = None
        self.server_address = ""
        self.is_initialized = False
        self.subscribed_instruments = []
        
        # For simulation purposes (replace with actual CTP API when available)
        self.simulation_mode = True
        self.simulation_timer = None
        
    @property
    def front_connected(self):
        return self.spi.front_connected
        
    @property
    def front_disconnected(self):
        return self.spi.front_disconnected
        
    @property
    def login_response(self):
        return self.spi.login_response
        
    @property
    def market_data_update(self):
        return self.spi.market_data_update
        
    def connect(self, server_address: str):
        """Connect to market data server"""
        self.server_address = server_address
        
        if self.simulation_mode:
            # Simulate connection for development
            threading.Timer(1.0, self._simulate_connection).start()
        else:
            # TODO: Initialize actual CTP market data API
            # self.api = CThostFtdcMdApi.CreateFtdcMdApi()
            # self.api.RegisterSpi(self.spi)
            # self.api.RegisterFront(server_address)
            # self.api.Init()
            pass
            
    def _simulate_connection(self):
        """Simulate connection for development purposes"""
        self.spi.on_front_connected()
        
    def disconnect(self):
        """Disconnect from market data server"""
        if self.simulation_timer:
            self.simulation_timer.cancel()
            
        if self.api:
            # TODO: Implement actual disconnect
            # self.api.Release()
            pass
            
        self.is_initialized = False
        self.subscribed_instruments.clear()
        
    def user_login(self, login_req: Dict, request_id: int):
        """User login to market data server"""
        if self.simulation_mode:
            # Simulate login success
            login_field = {
                'TradingDay': time.strftime('%Y%m%d'),
                'LoginTime': time.strftime('%H:%M:%S'),
                'BrokerID': login_req.get('BrokerID', ''),
                'UserID': login_req.get('UserID', '')
            }
            rsp_info = {'ErrorID': 0, 'ErrorMsg': 'Success'}
            threading.Timer(0.5, lambda: self.spi.on_user_login_response(
                login_field, rsp_info, request_id, True)).start()
        else:
            # TODO: Implement actual login
            # self.api.ReqUserLogin(login_req, request_id)
            pass
            
    def user_logout(self, request_id: int):
        """User logout from market data server"""
        logout_req = {}
        if self.simulation_mode:
            rsp_info = {'ErrorID': 0, 'ErrorMsg': 'Success'}
            self.spi.on_user_logout_response(logout_req, rsp_info, request_id, True)
        else:
            # TODO: Implement actual logout  
            # self.api.ReqUserLogout(logout_req, request_id)
            pass
            
    def subscribe_market_data(self, instruments: List[str]):
        """Subscribe to market data for specified instruments"""
        self.subscribed_instruments.extend(instruments)
        
        if self.simulation_mode:
            # Start simulated market data
            if not self.simulation_timer:
                self._start_simulation_timer()
        else:
            # TODO: Implement actual subscription
            # instrument_ids = [inst.encode('utf-8') for inst in instruments]
            # self.api.SubscribeMarketData(instrument_ids, len(instrument_ids))
            pass
            
    def unsubscribe_market_data(self, instruments: List[str]):
        """Unsubscribe from market data for specified instruments"""
        for inst in instruments:
            if inst in self.subscribed_instruments:
                self.subscribed_instruments.remove(inst)
                
        if self.simulation_mode and not self.subscribed_instruments:
            if self.simulation_timer:
                self.simulation_timer.cancel()
                self.simulation_timer = None
        else:
            # TODO: Implement actual unsubscription
            # instrument_ids = [inst.encode('utf-8') for inst in instruments]
            # self.api.UnSubscribeMarketData(instrument_ids, len(instrument_ids))
            pass
            
    def _start_simulation_timer(self):
        """Start timer for simulated market data"""
        def send_simulated_data():
            if self.subscribed_instruments and self.spi.status == "login_successful":
                # Send simulated market data for each subscribed instrument
                for instrument in self.subscribed_instruments:
                    market_data = self._generate_simulated_data(instrument)
                    self.spi.on_market_data(market_data)
                    
            # Schedule next update
            self.simulation_timer = threading.Timer(1.0, send_simulated_data)
            self.simulation_timer.start()
            
        self.simulation_timer = threading.Timer(2.0, send_simulated_data)
        self.simulation_timer.start()
        
    def _generate_simulated_data(self, instrument: str) -> Dict:
        """Generate simulated market data"""
        import random
        base_price = 3000 + hash(instrument) % 1000
        
        return {
            'InstrumentID': instrument,
            'ExchangeID': 'SHFE',
            'TradingDay': time.strftime('%Y%m%d'),
            'UpdateTime': time.strftime('%H:%M:%S'),
            'UpdateMillisec': random.randint(0, 999),
            'LastPrice': base_price + random.uniform(-50, 50),
            'Volume': random.randint(1000, 10000),
            'Turnover': random.uniform(1000000, 10000000),
            'BidPrice1': base_price + random.uniform(-52, 48),
            'BidVolume1': random.randint(1, 100),
            'AskPrice1': base_price + random.uniform(-48, 52),
            'AskVolume1': random.randint(1, 100),
            'OpenPrice': base_price + random.uniform(-30, 30),
            'HighestPrice': base_price + random.uniform(20, 80),
            'LowestPrice': base_price + random.uniform(-80, -20),
            'PreClosePrice': base_price,
            'OpenInterest': random.randint(10000, 100000)
        }
        
    def is_connected(self) -> bool:
        """Check if connected to market data server"""
        return self.spi.status in ["connected", "login_successful"]
        
    def is_logged_in(self) -> bool:
        """Check if logged in to market data server"""
        return self.spi.status == "login_successful"
        
    def get_trading_day(self) -> str:
        """Get current trading day"""
        return time.strftime('%Y%m%d')
        
    def get_api_version(self) -> str:
        """Get API version"""
        if self.simulation_mode:
            return "Python Simulation 1.0"
        else:
            # TODO: Return actual API version
            # return self.api.GetApiVersion()
            return "CTP API Python Wrapper 1.0"