"""
Database Manager
Handles data persistence for trading system
"""

import sqlite3
import os
import time
from typing import Dict, List, Optional, Tuple
from contextlib import contextmanager
from config.settings import Settings


class DatabaseManager:
    """Database manager for trading system data persistence"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or Settings.DATABASE_PATH
        self.connection = None
        
    def init_database(self):
        """Initialize database with required tables"""
        try:
            with self.get_connection() as conn:
                self._create_tables(conn)
            print(f"Database initialized successfully: {self.db_path}")
            return True
        except Exception as e:
            print(f"Failed to initialize database: {e}")
            return False
            
    @contextmanager 
    def get_connection(self):
        """Get database connection with automatic cleanup"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Enable dict-like row access
            yield conn
            conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()
                
    def _create_tables(self, conn: sqlite3.Connection):
        """Create required database tables"""
        
        # Market data table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS market_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                instrument_id TEXT NOT NULL,
                exchange_id TEXT,
                trading_day TEXT,
                update_time TEXT,
                update_millisec INTEGER,
                last_price REAL,
                volume INTEGER,
                turnover REAL,
                bid_price_1 REAL,
                bid_volume_1 INTEGER,
                ask_price_1 REAL, 
                ask_volume_1 INTEGER,
                open_price REAL,
                highest_price REAL,
                lowest_price REAL,
                pre_close_price REAL,
                open_interest INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(instrument_id, trading_day, update_time, update_millisec)
            )
        ''')
        
        # Orders table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                broker_id TEXT,
                investor_id TEXT,
                instrument_id TEXT,
                order_ref TEXT,
                direction TEXT,
                offset_flag TEXT,
                hedge_flag TEXT,
                limit_price REAL,
                volume_total_original INTEGER,
                time_condition TEXT,
                volume_condition TEXT,
                order_price_type TEXT,
                contingent_condition TEXT,
                force_close_reason TEXT,
                is_auto_suspend INTEGER,
                user_force_close INTEGER,
                order_status TEXT,
                volume_traded INTEGER,
                volume_total INTEGER,
                insert_date TEXT,
                insert_time TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Trades table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                broker_id TEXT,
                investor_id TEXT,
                instrument_id TEXT,
                order_ref TEXT,
                trade_id TEXT,
                direction TEXT,
                offset_flag TEXT,
                hedge_flag TEXT,
                price REAL,
                volume INTEGER,
                trade_date TEXT,
                trade_time TEXT,
                trade_type TEXT,
                commission REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Positions table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                broker_id TEXT,
                investor_id TEXT,
                instrument_id TEXT,
                position_direction TEXT,
                hedge_flag TEXT,
                position_date TEXT,
                yd_position INTEGER,
                position INTEGER,
                long_frozen INTEGER,
                short_frozen INTEGER,
                long_frozen_amount REAL,
                short_frozen_amount REAL,
                open_volume INTEGER,
                close_volume INTEGER,
                open_amount REAL,
                close_amount REAL,
                position_cost REAL,
                pre_margin REAL,
                use_margin REAL,
                frozen_margin REAL,
                frozen_cash REAL,
                frozen_commission REAL,
                cash_in REAL,
                commission REAL,
                close_profit REAL,
                position_profit REAL,
                pre_settlement_price REAL,
                settlement_price REAL,
                trading_day TEXT,
                settlement_id INTEGER,
                open_cost REAL,
                exchange_margin REAL,
                comb_position INTEGER,
                comb_long_frozen INTEGER,
                comb_short_frozen INTEGER,
                close_profit_by_date REAL,
                close_profit_by_trade REAL,
                today_position INTEGER,
                margin_rate_by_money REAL,
                margin_rate_by_volume REAL,
                strike_frozen INTEGER,
                strike_frozen_amount REAL,
                abandon_frozen INTEGER,
                exchange_id TEXT,
                yd_strike_frozen INTEGER,
                invest_unit_id TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(broker_id, investor_id, instrument_id, position_direction, hedge_flag, trading_day)
            )
        ''')
        
        # Account info table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS account_info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                broker_id TEXT,
                account_id TEXT,
                pre_balance REAL,
                curr_margin REAL,
                close_profit REAL,
                position_profit REAL,
                balance REAL,
                available REAL,
                withdraw_quota REAL,
                reserve REAL,
                trading_day TEXT,
                settlement_id INTEGER,
                credit REAL,
                mortgage REAL,
                exchange_margin REAL,
                delivery_margin REAL,
                exchange_delivery_margin REAL,
                reserve_balance REAL,
                currency_id TEXT,
                pre_fund_mortgage_in REAL,
                pre_fund_mortgage_out REAL,
                fund_mortgage_in REAL,
                fund_mortgage_out REAL,
                fund_mortgage_available REAL,
                mortgage_able_fund REAL,
                spec_product_margin REAL,
                spec_product_frozen_margin REAL,
                spec_product_commission REAL,
                spec_product_frozen_commission REAL,
                spec_product_position_profit REAL,
                spec_product_close_profit REAL,
                spec_product_position_profit_by_algorithm REAL,
                spec_product_exchange_margin REAL,
                biz_type TEXT,
                frozen_margin REAL,
                frozen_cash REAL,
                frozen_commission REAL,
                commission REAL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(broker_id, account_id, trading_day)
            )
        ''')
        
        # System log table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS system_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT,
                module TEXT,
                message TEXT,
                details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indices for better performance
        conn.execute('CREATE INDEX IF NOT EXISTS idx_market_data_instrument ON market_data(instrument_id)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_market_data_time ON market_data(trading_day, update_time)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_orders_investor ON orders(investor_id)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_trades_investor ON trades(investor_id)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_positions_investor ON positions(investor_id)')
        
    def insert_market_data(self, market_data: Dict) -> bool:
        """Insert market data record"""
        try:
            with self.get_connection() as conn:
                conn.execute('''
                    INSERT OR REPLACE INTO market_data (
                        instrument_id, exchange_id, trading_day, update_time, update_millisec,
                        last_price, volume, turnover, bid_price_1, bid_volume_1,
                        ask_price_1, ask_volume_1, open_price, highest_price, lowest_price,
                        pre_close_price, open_interest
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    market_data.get('InstrumentID'), market_data.get('ExchangeID'),
                    market_data.get('TradingDay'), market_data.get('UpdateTime'),
                    market_data.get('UpdateMillisec'), market_data.get('LastPrice'),
                    market_data.get('Volume'), market_data.get('Turnover'),
                    market_data.get('BidPrice1'), market_data.get('BidVolume1'),
                    market_data.get('AskPrice1'), market_data.get('AskVolume1'),
                    market_data.get('OpenPrice'), market_data.get('HighestPrice'),
                    market_data.get('LowestPrice'), market_data.get('PreClosePrice'),
                    market_data.get('OpenInterest')
                ))
            return True
        except Exception as e:
            print(f"Failed to insert market data: {e}")
            return False
            
    def insert_order(self, order_data: Dict) -> bool:
        """Insert order record"""
        try:
            with self.get_connection() as conn:
                conn.execute('''
                    INSERT INTO orders (
                        broker_id, investor_id, instrument_id, order_ref, direction,
                        offset_flag, hedge_flag, limit_price, volume_total_original,
                        time_condition, volume_condition, order_price_type,
                        contingent_condition, force_close_reason, is_auto_suspend,
                        user_force_close, order_status, volume_traded, volume_total,
                        insert_date, insert_time
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    order_data.get('BrokerID'), order_data.get('InvestorID'),
                    order_data.get('InstrumentID'), order_data.get('OrderRef'),
                    order_data.get('Direction'), order_data.get('CombOffsetFlag'),
                    order_data.get('CombHedgeFlag'), order_data.get('LimitPrice'),
                    order_data.get('VolumeTotalOriginal'), order_data.get('TimeCondition'),
                    order_data.get('VolumeCondition'), order_data.get('OrderPriceType'),
                    order_data.get('ContingentCondition'), order_data.get('ForceCloseReason'),
                    order_data.get('IsAutoSuspend'), order_data.get('UserForceClose'),
                    order_data.get('OrderStatus', 'Submitted'), order_data.get('VolumeTraded', 0),
                    order_data.get('VolumeTotal'), order_data.get('InsertDate'),
                    order_data.get('InsertTime')
                ))
            return True
        except Exception as e:
            print(f"Failed to insert order: {e}")
            return False
            
    def insert_trade(self, trade_data: Dict) -> bool:
        """Insert trade record"""
        try:
            with self.get_connection() as conn:
                conn.execute('''
                    INSERT INTO trades (
                        broker_id, investor_id, instrument_id, order_ref, trade_id,
                        direction, offset_flag, hedge_flag, price, volume,
                        trade_date, trade_time, trade_type, commission
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    trade_data.get('BrokerID'), trade_data.get('InvestorID'),
                    trade_data.get('InstrumentID'), trade_data.get('OrderRef'),
                    trade_data.get('TradeID'), trade_data.get('Direction'),
                    trade_data.get('OffsetFlag'), trade_data.get('HedgeFlag'),
                    trade_data.get('Price'), trade_data.get('Volume'),
                    trade_data.get('TradeDate'), trade_data.get('TradeTime'),
                    trade_data.get('TradeType'), trade_data.get('Commission', 0)
                ))
            return True
        except Exception as e:
            print(f"Failed to insert trade: {e}")
            return False
            
    def update_position(self, position_data: Dict) -> bool:
        """Update position record"""
        try:
            with self.get_connection() as conn:
                conn.execute('''
                    INSERT OR REPLACE INTO positions (
                        broker_id, investor_id, instrument_id, position_direction,
                        hedge_flag, position_date, yd_position, position,
                        long_frozen, short_frozen, open_amount, close_amount,
                        position_cost, use_margin, position_profit, trading_day
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    position_data.get('BrokerID'), position_data.get('InvestorID'),
                    position_data.get('InstrumentID'), position_data.get('PosiDirection'),
                    position_data.get('HedgeFlag'), position_data.get('PositionDate'),
                    position_data.get('YdPosition'), position_data.get('Position'),
                    position_data.get('LongFrozen'), position_data.get('ShortFrozen'),
                    position_data.get('OpenAmount'), position_data.get('CloseAmount'),
                    position_data.get('PositionCost'), position_data.get('UseMargin'),
                    position_data.get('PositionProfit'), position_data.get('TradingDay')
                ))
            return True
        except Exception as e:
            print(f"Failed to update position: {e}")
            return False
            
    def update_account(self, account_data: Dict) -> bool:
        """Update account record"""
        try:
            with self.get_connection() as conn:
                conn.execute('''
                    INSERT OR REPLACE INTO account_info (
                        broker_id, account_id, pre_balance, curr_margin, close_profit,
                        position_profit, balance, available, trading_day, commission
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    account_data.get('BrokerID'), account_data.get('AccountID'),
                    account_data.get('PreBalance'), account_data.get('CurrMargin'),
                    account_data.get('CloseProfit'), account_data.get('PositionProfit'),
                    account_data.get('Balance'), account_data.get('Available'),
                    account_data.get('TradingDay'), account_data.get('Commission')
                ))
            return True
        except Exception as e:
            print(f"Failed to update account: {e}")
            return False
            
    def get_latest_market_data(self, instrument_id: str) -> Optional[Dict]:
        """Get latest market data for instrument"""
        try:
            with self.get_connection() as conn:
                cursor = conn.execute('''
                    SELECT * FROM market_data 
                    WHERE instrument_id = ? 
                    ORDER BY trading_day DESC, update_time DESC, update_millisec DESC
                    LIMIT 1
                ''', (instrument_id,))
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            print(f"Failed to get market data: {e}")
            return None
            
    def get_orders(self, investor_id: str, trading_day: str = None) -> List[Dict]:
        """Get orders for investor"""
        try:
            with self.get_connection() as conn:
                if trading_day:
                    cursor = conn.execute('''
                        SELECT * FROM orders 
                        WHERE investor_id = ? AND insert_date = ?
                        ORDER BY created_at DESC
                    ''', (investor_id, trading_day))
                else:
                    cursor = conn.execute('''
                        SELECT * FROM orders 
                        WHERE investor_id = ?
                        ORDER BY created_at DESC
                    ''', (investor_id,))
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Failed to get orders: {e}")
            return []
            
    def get_positions(self, investor_id: str) -> List[Dict]:
        """Get positions for investor"""
        try:
            with self.get_connection() as conn:
                cursor = conn.execute('''
                    SELECT * FROM positions 
                    WHERE investor_id = ?
                    ORDER BY updated_at DESC
                ''', (investor_id,))
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Failed to get positions: {e}")
            return []
            
    def get_account_info(self, account_id: str) -> Optional[Dict]:
        """Get account information"""
        try:
            with self.get_connection() as conn:
                cursor = conn.execute('''
                    SELECT * FROM account_info 
                    WHERE account_id = ?
                    ORDER BY updated_at DESC
                    LIMIT 1
                ''', (account_id,))
                row = cursor.fetchone()
                return dict(row) if row else None
        except Exception as e:
            print(f"Failed to get account info: {e}")
            return None
            
    def log_system_event(self, level: str, module: str, message: str, details: str = ""):
        """Log system event"""
        try:
            with self.get_connection() as conn:
                conn.execute('''
                    INSERT INTO system_log (level, module, message, details)
                    VALUES (?, ?, ?, ?)
                ''', (level, module, message, details))
        except Exception as e:
            print(f"Failed to log system event: {e}")
            
    def cleanup_old_data(self, days: int = 30):
        """Clean up old data beyond specified days"""
        try:
            cutoff_date = time.strftime('%Y%m%d', time.localtime(time.time() - days * 24 * 3600))
            with self.get_connection() as conn:
                # Clean old market data
                conn.execute('DELETE FROM market_data WHERE trading_day < ?', (cutoff_date,))
                
                # Clean old system logs
                cutoff_timestamp = time.strftime('%Y-%m-%d', time.localtime(time.time() - days * 24 * 3600))
                conn.execute('DELETE FROM system_log WHERE created_at < ?', (cutoff_timestamp,))
                
            print(f"Cleaned up data older than {days} days")
        except Exception as e:
            print(f"Failed to cleanup old data: {e}")