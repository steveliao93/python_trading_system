"""
Trader API 
Handles SHFE trading operations and order management
"""

import time
import threading
import os
from typing import Dict, List, Optional
from PyQt6.QtCore import QObject, pyqtSignal
from config.settings import Settings
import ctp


class CTPTraderSPIBridge(ctp.CThostFtdcTraderSpi):
    """CTP SPI Bridge - Connects CTP callbacks to PyQt signals"""
    
    def __init__(self, qt_spi):
        super().__init__()
        self.qt_spi = qt_spi  # Reference to TraderSPI Qt object
        
    def OnFrontConnected(self):
        """CTP callback: Front server connected"""
        self.qt_spi.on_front_connected()
        
    def OnFrontDisconnected(self, nReason):
        """CTP callback: Front server disconnected"""
        self.qt_spi.on_front_disconnected(nReason)
        
    def OnHeartBeatWarning(self, nTimeLapse):
        """CTP callback: Heartbeat warning"""
        self.qt_spi.on_heartbeat_warning(nTimeLapse)
        
    def OnRspAuthenticate(self, pRspAuthenticateField, pRspInfo, nRequestID, bIsLast):
        """CTP callback: Authentication response"""
        auth_field = self._convert_struct_to_dict(pRspAuthenticateField)
        rsp_info = self._convert_struct_to_dict(pRspInfo)
        self.qt_spi.on_authenticate_response(auth_field, rsp_info, nRequestID, bIsLast)
        
    def OnRspUserLogin(self, pRspUserLogin, pRspInfo, nRequestID, bIsLast):
        """CTP callback: User login response"""
        login_field = self._convert_struct_to_dict(pRspUserLogin)
        rsp_info = self._convert_struct_to_dict(pRspInfo)
        self.qt_spi.on_user_login_response(login_field, rsp_info, nRequestID, bIsLast)
        
    def OnRspUserLogout(self, pUserLogout, pRspInfo, nRequestID, bIsLast):
        """CTP callback: User logout response"""
        logout_field = self._convert_struct_to_dict(pUserLogout)
        rsp_info = self._convert_struct_to_dict(pRspInfo)
        self.qt_spi.on_user_logout_response(logout_field, rsp_info, nRequestID, bIsLast)
        
    def OnRspError(self, pRspInfo, nRequestID, bIsLast):
        """CTP callback: Error response"""
        rsp_info = self._convert_struct_to_dict(pRspInfo)
        self.qt_spi.on_error_response(rsp_info, nRequestID, bIsLast)
        
    def OnRspOrderInsert(self, pInputOrder, pRspInfo, nRequestID, bIsLast):
        """CTP callback: Order insert response"""
        order_field = self._convert_struct_to_dict(pInputOrder)
        rsp_info = self._convert_struct_to_dict(pRspInfo)
        self.qt_spi.on_order_insert_response(order_field, rsp_info, nRequestID, bIsLast)
        
    def OnRtnTrade(self, pTrade):
        """CTP callback: Trade return"""
        trade_field = self._convert_struct_to_dict(pTrade)
        self.qt_spi.on_trade_response(trade_field)
        
    def OnRspQryInvestorPosition(self, pInvestorPosition, pRspInfo, nRequestID, bIsLast):
        """CTP callback: Position query response"""
        position_field = self._convert_struct_to_dict(pInvestorPosition)
        rsp_info = self._convert_struct_to_dict(pRspInfo)
        self.qt_spi.on_position_query_response(position_field, rsp_info, nRequestID, bIsLast)
        
    def OnRspQryTradingAccount(self, pTradingAccount, pRspInfo, nRequestID, bIsLast):
        """CTP callback: Account query response"""
        account_field = self._convert_struct_to_dict(pTradingAccount)
        rsp_info = self._convert_struct_to_dict(pRspInfo)
        self.qt_spi.on_account_query_response(account_field, rsp_info, nRequestID, bIsLast)
        
    def OnRspSettlementInfoConfirm(self, pSettlementInfoConfirm, pRspInfo, nRequestID, bIsLast):
        """CTP callback: Settlement info confirm response"""
        confirm_field = self._convert_struct_to_dict(pSettlementInfoConfirm)
        rsp_info = self._convert_struct_to_dict(pRspInfo)
        self.qt_spi.on_settlement_confirm_response(confirm_field, rsp_info, nRequestID, bIsLast)
        
    def _convert_struct_to_dict(self, struct):
        """Convert CTP struct to Python dictionary"""
        if struct is None:
            return {}
        
        result = {}
        # Get all attributes from the struct
        for attr_name in dir(struct):
            if not attr_name.startswith('_') and not callable(getattr(struct, attr_name)):
                try:
                    value = getattr(struct, attr_name)
                    # Convert bytes to string if needed
                    if isinstance(value, bytes):
                        value = value.decode('gbk', errors='ignore').strip('\x00')
                    result[attr_name] = value
                except:
                    pass
        return result


class TraderSPI(QObject):
    """Trader SPI (Service Provider Interface) - Callback handler"""
    
    front_connected = pyqtSignal()
    front_disconnected = pyqtSignal(int)
    heartbeat_warning = pyqtSignal(int)
    authenticate_response = pyqtSignal(dict, dict, int, bool)
    login_response = pyqtSignal(dict, dict, int, bool)
    logout_response = pyqtSignal(dict, dict, int, bool)
    error_response = pyqtSignal(dict, int, bool)
    order_response = pyqtSignal(dict, dict, int, bool)
    trade_response = pyqtSignal(dict)
    position_response = pyqtSignal(dict, dict, int, bool)
    account_response = pyqtSignal(dict, dict, int, bool)
    
    def __init__(self):
        super().__init__()
        self.status = "disconnected"  # disconnected, connected, authenticated, login_successful, login_failed
        self.front_id = 0
        self.session_id = 0
        self.trading_day = ""
        
    def on_front_connected(self):
        """Called when connected to trading front server"""
        self.status = "connected" 
        self.front_connected.emit()
        
    def on_front_disconnected(self, reason: int):
        """Called when disconnected from trading server"""
        self.status = "disconnected"
        self.front_disconnected.emit(reason)
        
    def on_heartbeat_warning(self, time_lapse: int):
        """Called when heartbeat timeout warning"""
        self.heartbeat_warning.emit(time_lapse)
        
    def on_authenticate_response(self, auth_field: Dict, rsp_info: Dict, request_id: int, is_last: bool):
        """Handle authentication response"""
        if rsp_info and rsp_info.get('ErrorID', 0) == 0:
            self.status = "authenticated"
        self.authenticate_response.emit(auth_field, rsp_info, request_id, is_last)
        
    def on_user_login_response(self, login_field: Dict, rsp_info: Dict, request_id: int, is_last: bool):
        """Handle user login response"""
        if rsp_info and rsp_info.get('ErrorID', 0) == 0:
            self.status = "login_successful"
            if login_field:
                self.front_id = login_field.get('FrontID', 0)
                self.session_id = login_field.get('SessionID', 0)
                self.trading_day = login_field.get('TradingDay', '')
        else:
            self.status = "login_failed"
        self.login_response.emit(login_field, rsp_info, request_id, is_last)
        
    def on_user_logout_response(self, logout_field: Dict, rsp_info: Dict, request_id: int, is_last: bool):
        """Handle user logout response"""
        self.status = "connected"
        self.logout_response.emit(logout_field, rsp_info, request_id, is_last)
        
    def on_error_response(self, rsp_info: Dict, request_id: int, is_last: bool):
        """Handle error response"""
        self.error_response.emit(rsp_info, request_id, is_last)
        
    def on_order_insert_response(self, order_field: Dict, rsp_info: Dict, request_id: int, is_last: bool):
        """Handle order insert response"""
        self.order_response.emit(order_field, rsp_info, request_id, is_last)
        
    def on_settlement_confirm_response(self, confirm_field: Dict, rsp_info: Dict, request_id: int, is_last: bool):
        """Handle settlement confirm response"""
        # Add signal for settlement confirmation if needed
        pass
        
    def on_trade_response(self, trade_field: Dict):
        """Handle trade response"""
        self.trade_response.emit(trade_field)
        
    def on_position_query_response(self, position_field: Dict, rsp_info: Dict, request_id: int, is_last: bool):
        """Handle position query response"""
        self.position_response.emit(position_field, rsp_info, request_id, is_last)
        
    def on_account_query_response(self, account_field: Dict, rsp_info: Dict, request_id: int, is_last: bool):
        """Handle account query response"""
        self.account_response.emit(account_field, rsp_info, request_id, is_last)


class TraderAPI(QObject):
    """Trading API Wrapper"""
    
    def __init__(self):
        super().__init__()
        self.spi = TraderSPI()
        self.api = None
        self.ctp_spi_bridge = None
        self.server_address = ""
        self.is_initialized = False
        self.flow_path = "flow/"
        
        # Request ID counter for CTP API calls
        self.request_id = 1
        
        # Create flow directory if it doesn't exist
        os.makedirs(self.flow_path, exist_ok=True)
        
    @property 
    def front_connected(self):
        return self.spi.front_connected
        
    @property
    def front_disconnected(self):
        return self.spi.front_disconnected
        
    @property
    def authenticate_response(self):
        return self.spi.authenticate_response
        
    @property
    def login_response(self):
        return self.spi.login_response
        
    @property
    def order_response(self):
        return self.spi.order_response
        
    @property
    def trade_response(self):
        return self.spi.trade_response
        
    def connect(self, server_address: str):
        """Connect to trading server"""
        try:
            self.server_address = server_address
            
            # Create CTP API instance
            self.api = ctp.CThostFtdcTraderApi.CreateFtdcTraderApi(self.flow_path)
            
            # Create and register SPI bridge
            self.ctp_spi_bridge = CTPTraderSPIBridge(self.spi)
            self.api.RegisterSpi(self.ctp_spi_bridge)
            
            # Subscribe to topics (THOST_TERT_QUICK = 0)
            self.api.SubscribePublicTopic(0)  # THOST_TERT_QUICK
            self.api.SubscribePrivateTopic(0)  # THOST_TERT_QUICK
            
            # Register trading front server
            self.api.RegisterFront(server_address)
            
            # Initialize API
            self.api.Init()
            self.is_initialized = True
            
        except Exception as e:
            print(f"Failed to connect to CTP server: {e}")
            self.is_initialized = False
            
    def get_next_request_id(self) -> int:
        """Get next request ID for CTP API calls"""
        self.request_id += 1
        return self.request_id
        
    def disconnect(self):
        """Disconnect from trading server"""
        if self.api:
            self.api.Release()
            self.api = None
            
        self.ctp_spi_bridge = None
        self.is_initialized = False
        
    def authenticate(self, auth_req: Dict, request_id: int = None):
        """Authenticate with trading server"""
        if not self.api or not self.is_initialized:
            return False
            
        if request_id is None:
            request_id = self.get_next_request_id()
            
        # Create CTP authentication request struct
        req = ctp.CThostFtdcReqAuthenticateField()
        req.BrokerID = auth_req.get('BrokerID', '')[:10]  # Max 11 chars
        req.UserID = auth_req.get('UserID', '')[:15]      # Max 16 chars
        req.AppID = auth_req.get('AppID', '')[:32]        # Max 33 chars
        req.AuthCode = auth_req.get('AuthCode', '')[:16]  # Max 17 chars
        req.UserProductInfo = auth_req.get('UserProductInfo', 'PyTrader')[:10]  # Max 11 chars
        
        return self.api.ReqAuthenticate(req, request_id) == 0
            
    def user_login(self, login_req: Dict, request_id: int = None):
        """User login to trading server"""
        if not self.api or not self.is_initialized:
            return False
            
        if request_id is None:
            request_id = self.get_next_request_id()
            
        # Create CTP login request struct
        req = ctp.CThostFtdcReqUserLoginField()
        req.BrokerID = login_req.get('BrokerID', '')[:10]    # Max 11 chars
        req.UserID = login_req.get('UserID', '')[:15]        # Max 16 chars
        req.Password = login_req.get('Password', '')[:40]     # Max 41 chars
        req.UserProductInfo = login_req.get('UserProductInfo', 'PyTrader')[:10]  # Max 11 chars
        
        return self.api.ReqUserLogin(req, request_id) == 0
            
    def logout(self, request_id: int = None):
        """User logout from trading server"""
        if not self.api or not self.is_initialized:
            return False
            
        if request_id is None:
            request_id = self.get_next_request_id()
            
        # Create CTP logout request struct
        req = ctp.CThostFtdcUserLogoutField()
        req.BrokerID = self.spi.front_id or ''
        req.UserID = ''
        
        return self.api.ReqUserLogout(req, request_id) == 0
            
    def insert_order(self, order_req: Dict, request_id: int = None):
        """Insert trading order"""
        if not self.api or not self.is_initialized:
            return False
            
        if request_id is None:
            request_id = self.get_next_request_id()
            
        # Create CTP order insert request struct
        req = ctp.CThostFtdcInputOrderField()
        req.BrokerID = order_req.get('BrokerID', '')
        req.InvestorID = order_req.get('InvestorID', '')
        req.InstrumentID = order_req.get('InstrumentID', '')
        req.OrderRef = order_req.get('OrderRef', '1')
        req.UserID = order_req.get('UserID', '')
        req.Direction = order_req.get('Direction', '0')
        req.CombOffsetFlag = order_req.get('CombOffsetFlag', '0')
        req.CombHedgeFlag = order_req.get('CombHedgeFlag', '1')
        req.LimitPrice = float(order_req.get('LimitPrice', 0))
        req.VolumeTotalOriginal = int(order_req.get('VolumeTotalOriginal', 1))
        req.TimeCondition = order_req.get('TimeCondition', '3')  # GFD
        req.VolumeCondition = order_req.get('VolumeCondition', '1')  # Any Volume
        req.OrderPriceType = order_req.get('OrderPriceType', '2')  # Limit Price
        req.ContingentCondition = order_req.get('ContingentCondition', '1')  # Immediately
        req.ForceCloseReason = order_req.get('ForceCloseReason', '0')  # Not Force Close
        req.IsAutoSuspend = int(order_req.get('IsAutoSuspend', 0))
        req.UserForceClose = int(order_req.get('UserForceClose', 0))
        
        return self.api.ReqOrderInsert(req, request_id) == 0
            
    def cancel_order(self, cancel_req: Dict, request_id: int = None):
        """Cancel trading order"""
        if not self.api or not self.is_initialized:
            return False
            
        if request_id is None:
            request_id = self.get_next_request_id()
            
        # Create CTP order action request struct
        req = ctp.CThostFtdcInputOrderActionField()
        req.BrokerID = cancel_req.get('BrokerID', '')
        req.InvestorID = cancel_req.get('InvestorID', '')
        req.OrderActionRef = int(cancel_req.get('OrderActionRef', 1))
        req.OrderRef = cancel_req.get('OrderRef', '')
        req.FrontID = int(cancel_req.get('FrontID', 1))
        req.SessionID = int(cancel_req.get('SessionID', 1))
        req.ExchangeID = cancel_req.get('ExchangeID', '')
        req.OrderSysID = cancel_req.get('OrderSysID', '')
        req.ActionFlag = cancel_req.get('ActionFlag', '0')  # Delete
        req.InstrumentID = cancel_req.get('InstrumentID', '')
        
        return self.api.ReqOrderAction(req, request_id) == 0
            
    def query_investor_position(self, query_req: Dict, request_id: int = None):
        """Query investor position"""
        if not self.api or not self.is_initialized:
            return False
            
        if request_id is None:
            request_id = self.get_next_request_id()
            
        # Create CTP position query request struct
        req = ctp.CThostFtdcQryInvestorPositionField()
        req.BrokerID = query_req.get('BrokerID', '')
        req.InvestorID = query_req.get('InvestorID', '')
        req.InstrumentID = query_req.get('InstrumentID', '')
        
        return self.api.ReqQryInvestorPosition(req, request_id) == 0
            
    def query_trading_account(self, query_req: Dict, request_id: int = None):
        """Query trading account"""
        if not self.api or not self.is_initialized:
            return False
            
        if request_id is None:
            request_id = self.get_next_request_id()
            
        # Create CTP account query request struct
        req = ctp.CThostFtdcQryTradingAccountField()
        req.BrokerID = query_req.get('BrokerID', '')
        req.InvestorID = query_req.get('InvestorID', '')
        req.CurrencyID = query_req.get('CurrencyID', 'CNY')
        
        return self.api.ReqQryTradingAccount(req, request_id) == 0
            
    def settlement_info_confirm(self, confirm_req: Dict, request_id: int = None):
        """Confirm settlement info"""
        if not self.api or not self.is_initialized:
            return False
            
        if request_id is None:
            request_id = self.get_next_request_id()
            
        # Create CTP settlement info confirm request struct
        req = ctp.CThostFtdcSettlementInfoConfirmField()
        req.BrokerID = confirm_req.get('BrokerID', '')
        req.InvestorID = confirm_req.get('InvestorID', '')
        
        return self.api.ReqSettlementInfoConfirm(req, request_id) == 0
        
    def query_instrument(self, query_req: Dict, request_id: int = None):
        """Query instrument information"""
        if not self.api or not self.is_initialized:
            return False
            
        if request_id is None:
            request_id = self.get_next_request_id()
            
        # Create CTP instrument query request struct
        req = ctp.CThostFtdcQryInstrumentField()
        req.InstrumentID = query_req.get('InstrumentID', '')
        req.ExchangeID = query_req.get('ExchangeID', '')
        req.ProductID = query_req.get('ProductID', '')
        
        return self.api.ReqQryInstrument(req, request_id) == 0
        
    def query_commission_rate(self, query_req: Dict, request_id: int = None):
        """Query instrument commission rate"""
        if not self.api or not self.is_initialized:
            return False
            
        if request_id is None:
            request_id = self.get_next_request_id()
            
        # Create CTP commission rate query request struct
        req = ctp.CThostFtdcQryInstrumentCommissionRateField()
        req.BrokerID = query_req.get('BrokerID', '')
        req.InvestorID = query_req.get('InvestorID', '')
        req.InstrumentID = query_req.get('InstrumentID', '')
        
        return self.api.ReqQryInstrumentCommissionRate(req, request_id) == 0
        
    def query_margin_rate(self, query_req: Dict, request_id: int = None):
        """Query instrument margin rate"""
        if not self.api or not self.is_initialized:
            return False
            
        if request_id is None:
            request_id = self.get_next_request_id()
            
        # Create CTP margin rate query request struct
        req = ctp.CThostFtdcQryInstrumentMarginRateField()
        req.BrokerID = query_req.get('BrokerID', '')
        req.InvestorID = query_req.get('InvestorID', '')
        req.InstrumentID = query_req.get('InstrumentID', '')
        req.HedgeFlag = query_req.get('HedgeFlag', '1')  # Speculation
        
        return self.api.ReqQryInstrumentMarginRate(req, request_id) == 0
            
    def is_connected(self) -> bool:
        """Check if connected to trading server"""
        return self.spi.status in ["connected", "authenticated", "login_successful"]
        
    def is_authenticated(self) -> bool:
        """Check if authenticated with trading server"""
        return self.spi.status in ["authenticated", "login_successful"]
        
    def is_logged_in(self) -> bool:
        """Check if logged in to trading server"""
        return self.spi.status == "login_successful"
        
    def wait_for_api(self):
        """Wait for API to finish processing"""
        if self.api:
            self.api.Join()
        
    def get_front_id(self) -> int:
        """Get front ID"""
        return self.spi.front_id
        
    def get_session_id(self) -> int:
        """Get session ID"""
        return self.spi.session_id
        
    def get_api_version(self) -> str:
        """Get API version"""
        return ctp.CThostFtdcTraderApi.GetApiVersion()
            
    def get_trading_day(self) -> str:
        """Get current trading day from API"""
        if self.api and self.is_initialized:
            return self.api.GetTradingDay()
        else:
            return time.strftime('%Y%m%d')