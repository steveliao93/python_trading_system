#!/usr/bin/env python3
"""
Test Script for Python Trading System
Tests basic functionality and system integration
"""

import sys
import os
import unittest
import tempfile
from PyQt6.QtWidgets import QApplication
from PyQt6.QtTest import QTest
from PyQt6.QtCore import Qt, QTimer

# Add the project directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api.trader_api import TraderAPI
from api.md_api import MarketDataAPI
from core.database import DatabaseManager
from gui.login_dialog import LoginDialog
from gui.login_main import LoginMainWindow
from gui.market_data_widget import MarketDataWidget


class TestTradingSystem(unittest.TestCase):
    """Test trading system components"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment"""
        cls.app = QApplication.instance()
        if cls.app is None:
            cls.app = QApplication([])
            
    def setUp(self):
        """Set up test fixtures"""
        # Use temporary database for testing
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.temp_db.close()
        
        self.db_manager = DatabaseManager(self.temp_db.name)
        self.trader_api = TraderAPI()
        self.md_api = MarketDataAPI()
        
    def tearDown(self):
        """Clean up test fixtures"""
        # Clean up temporary database
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
            
    def test_database_initialization(self):
        """Test database initialization"""
        result = self.db_manager.init_database()
        self.assertTrue(result, "Database initialization should succeed")
        
        # Verify tables were created
        with self.db_manager.get_connection() as conn:
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
        expected_tables = ['market_data', 'orders', 'trades', 'positions', 'account_info', 'system_log']
        for table in expected_tables:
            self.assertIn(table, tables, f"Table {table} should exist")
            
    def test_trader_api_initialization(self):
        """Test trader API initialization"""
        self.assertIsNotNone(self.trader_api, "Trader API should initialize")
        self.assertFalse(self.trader_api.is_connected(), "Should not be connected initially")
        
    def test_market_data_api_initialization(self):
        """Test market data API initialization"""
        self.assertIsNotNone(self.md_api, "Market data API should initialize")
        self.assertFalse(self.md_api.is_connected(), "Should not be connected initially")
        
    def test_market_data_insertion(self):
        """Test market data database operations"""
        self.db_manager.init_database()
        
        # Test data
        test_data = {
            'InstrumentID': 'au2412',
            'ExchangeID': 'SHFE',
            'TradingDay': '20231201',
            'UpdateTime': '10:30:00',
            'UpdateMillisec': 500,
            'LastPrice': 450.50,
            'Volume': 1000,
            'Turnover': 450500.0,
            'BidPrice1': 450.30,
            'BidVolume1': 10,
            'AskPrice1': 450.70,
            'AskVolume1': 15,
            'OpenPrice': 449.00,
            'HighestPrice': 452.00,
            'LowestPrice': 448.00,
            'PreClosePrice': 449.50,
            'OpenInterest': 50000
        }
        
        # Insert data
        result = self.db_manager.insert_market_data(test_data)
        self.assertTrue(result, "Market data insertion should succeed")
        
        # Retrieve data
        retrieved_data = self.db_manager.get_latest_market_data('au2412')
        self.assertIsNotNone(retrieved_data, "Should retrieve inserted data")
        self.assertEqual(retrieved_data['instrument_id'], 'au2412')
        self.assertEqual(retrieved_data['last_price'], 450.50)
        
    def test_order_insertion(self):
        """Test order database operations"""
        self.db_manager.init_database()
        
        # Test order data
        order_data = {
            'BrokerID': '4020',
            'InvestorID': '12345',
            'InstrumentID': 'au2412',
            'OrderRef': '000001',
            'Direction': '0',  # Buy
            'CombOffsetFlag': '0',  # Open
            'CombHedgeFlag': '1',  # Speculation
            'LimitPrice': 450.50,
            'VolumeTotalOriginal': 1,
            'TimeCondition': '3',  # IOC
            'VolumeCondition': '1',  # Any
            'OrderPriceType': '2',  # Limit
            'ContingentCondition': '1',  # Immediately
            'ForceCloseReason': '0',  # Not force close
            'IsAutoSuspend': 0,
            'UserForceClose': 0,
            'OrderStatus': 'Submitted',
            'VolumeTraded': 0,
            'VolumeTotal': 1,
            'InsertDate': '20231201',
            'InsertTime': '10:30:00'
        }
        
        # Insert order
        result = self.db_manager.insert_order(order_data)
        self.assertTrue(result, "Order insertion should succeed")
        
        # Retrieve orders
        orders = self.db_manager.get_orders('12345', '20231201')
        self.assertEqual(len(orders), 1, "Should retrieve one order")
        self.assertEqual(orders[0]['instrument_id'], 'au2412')
        
    def test_gui_components(self):
        """Test GUI component initialization"""
        # Test main window
        main_window = LoginMainWindow(self.trader_api, self.md_api, self.db_manager)
        self.assertIsNotNone(main_window, "Main window should initialize")
        
        # Test login dialog
        login_dialog = LoginDialog(self.trader_api, self.md_api)
        self.assertIsNotNone(login_dialog, "Login dialog should initialize")
        
        # Test market data widget
        md_widget = MarketDataWidget(self.md_api, self.db_manager)
        self.assertIsNotNone(md_widget, "Market data widget should initialize")
        
        # Clean up GUI components
        main_window.deleteLater()
        login_dialog.deleteLater()
        md_widget.deleteLater()


class TestAPISimulation(unittest.TestCase):
    """Test API simulation functionality"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment"""
        cls.app = QApplication.instance()
        if cls.app is None:
            cls.app = QApplication([])
            
    def setUp(self):
        """Set up test fixtures"""
        self.trader_api = TraderAPI()
        self.md_api = MarketDataAPI()
        
    def test_trader_api_connection_simulation(self):
        """Test trader API connection simulation"""
        # Connect should trigger simulation
        self.trader_api.connect("tcp://127.0.0.1:41205")
        
        # Wait for simulated connection
        QTest.qWait(1500)
        
        self.assertTrue(self.trader_api.is_connected(), "Should be connected in simulation mode")
        
    def test_market_data_api_connection_simulation(self):
        """Test market data API connection simulation"""
        # Connect should trigger simulation
        self.md_api.connect("tcp://127.0.0.1:41213")
        
        # Wait for simulated connection
        QTest.qWait(1500)
        
        self.assertTrue(self.md_api.is_connected(), "Should be connected in simulation mode")
        
    def test_authentication_simulation(self):
        """Test authentication simulation"""
        self.trader_api.connect("tcp://127.0.0.1:41205")
        QTest.qWait(1500)
        
        auth_req = {
            'BrokerID': '4020',
            'UserID': 'test_user',
            'AuthCode': 'test_auth',
            'AppID': 'test_app'
        }
        
        self.trader_api.authenticate(auth_req, 1)
        QTest.qWait(1000)
        
        self.assertTrue(self.trader_api.is_authenticated(), "Should be authenticated in simulation mode")
        
    def test_login_simulation(self):
        """Test login simulation"""
        self.trader_api.connect("tcp://127.0.0.1:41205")
        QTest.qWait(1500)
        
        # Simulate authentication first
        auth_req = {'BrokerID': '4020', 'UserID': 'test_user', 'AuthCode': 'test_auth', 'AppID': 'test_app'}
        self.trader_api.authenticate(auth_req, 1)
        QTest.qWait(1000)
        
        # Now test login
        login_req = {
            'BrokerID': '4020',
            'UserID': 'test_user',
            'Password': 'test_pass'
        }
        
        self.trader_api.user_login(login_req, 2)
        QTest.qWait(1500)
        
        self.assertTrue(self.trader_api.is_logged_in(), "Should be logged in in simulation mode")
        
    def test_market_data_subscription_simulation(self):
        """Test market data subscription simulation"""
        data_received = []
        
        def on_market_data(data):
            data_received.append(data)
            
        self.md_api.connect("tcp://127.0.0.1:41213")
        QTest.qWait(1500)
        
        # Login first
        login_req = {'BrokerID': '4020', 'UserID': 'test_user', 'Password': 'test_pass'}
        self.md_api.user_login(login_req, 1)
        QTest.qWait(1000)
        
        # Connect signal and subscribe
        self.md_api.market_data_update.connect(on_market_data)
        self.md_api.subscribe_market_data(['au2412'])
        
        # Wait for simulated data
        QTest.qWait(3000)
        
        self.assertGreater(len(data_received), 0, "Should receive simulated market data")
        
        if data_received:
            data = data_received[0]
            self.assertEqual(data['InstrumentID'], 'au2412')
            self.assertIn('LastPrice', data)
            self.assertIn('Volume', data)


def run_integration_test():
    """Run a complete integration test"""
    print("Starting integration test...")
    
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    
    # Create temporary database
    temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
    temp_db.close()
    
    try:
        # Initialize components
        db_manager = DatabaseManager(temp_db.name)
        trader_api = TraderAPI()
        md_api = MarketDataAPI()
        
        print("✓ Components initialized")
        
        # Initialize database
        result = db_manager.init_database()
        if not result:
            print("✗ Database initialization failed")
            return False
        print("✓ Database initialized")
        
        # Create main window
        main_window = LoginMainWindow(trader_api, md_api, db_manager)
        print("✓ Main window created")
        
        # Test connection simulation
        trader_api.connect("tcp://127.0.0.1:41205")
        md_api.connect("tcp://127.0.0.1:41213")
        
        # Wait for connections
        QTest.qWait(2000)
        
        if not trader_api.is_connected() or not md_api.is_connected():
            print("✗ API connection simulation failed")
            return False
        print("✓ API connections established")
        
        # Test authentication and login
        auth_req = {'BrokerID': '4020', 'UserID': 'test_user', 'AuthCode': 'test_auth', 'AppID': 'test_app'}
        trader_api.authenticate(auth_req, 1)
        QTest.qWait(1000)
        
        login_req = {'BrokerID': '4020', 'UserID': 'test_user', 'Password': 'test_pass'}
        trader_api.user_login(login_req, 2)
        md_api.user_login(login_req, 3)
        QTest.qWait(2000)
        
        if not trader_api.is_logged_in() or not md_api.is_logged_in():
            print("✗ Login simulation failed")
            return False
        print("✓ Login successful")
        
        # Test market data subscription
        md_api.subscribe_market_data(['au2412', 'ag2412'])
        QTest.qWait(2000)
        print("✓ Market data subscription successful")
        
        # Test database operations
        test_data = {
            'InstrumentID': 'au2412',
            'ExchangeID': 'SHFE',
            'TradingDay': '20231201',
            'UpdateTime': '10:30:00',
            'UpdateMillisec': 500,
            'LastPrice': 450.50,
            'Volume': 1000,
            'Turnover': 450500.0,
            'BidPrice1': 450.30,
            'BidVolume1': 10,
            'AskPrice1': 450.70,
            'AskVolume1': 15,
            'OpenPrice': 449.00,
            'HighestPrice': 452.00,
            'LowestPrice': 448.00,
            'PreClosePrice': 449.50,
            'OpenInterest': 50000
        }
        
        result = db_manager.insert_market_data(test_data)
        if not result:
            print("✗ Database insert failed")
            return False
        print("✓ Database operations successful")
        
        # Clean up
        main_window.deleteLater()
        print("✓ Integration test completed successfully!")
        
        return True
        
    except Exception as e:
        print(f"✗ Integration test failed: {str(e)}")
        return False
        
    finally:
        # Clean up temporary database
        if os.path.exists(temp_db.name):
            os.unlink(temp_db.name)


if __name__ == '__main__':
    print("Python Trading System Test Suite")
    print("=" * 50)
    
    # Run integration test first
    integration_success = run_integration_test()
    
    print("\n" + "=" * 50)
    print("Running unit tests...")
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestTradingSystem))
    suite.addTests(loader.loadTestsFromTestCase(TestAPISimulation))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    
    if integration_success:
        print("✓ Integration Test: PASSED")
    else:
        print("✗ Integration Test: FAILED")
        
    print(f"Unit Tests Run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.wasSuccessful() and integration_success:
        print("\n🎉 ALL TESTS PASSED - System is ready for use!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed - Please check the output above")
        sys.exit(1)