"""
Market Data Widget
Real-time market data display and trading interface
"""

import sys
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                            QTableView, QLabel, QLineEdit, QPushButton, 
                            QTimeEdit, QSpinBox, QCheckBox, QRadioButton,
                            QHeaderView, QAbstractItemView, QMessageBox)
from PyQt6.QtCore import (Qt, QAbstractTableModel, QVariant, QTimer, 
                         QTime, pyqtSlot, pyqtSignal)
from PyQt6.QtGui import QFont, QColor
from typing import Dict, List
import time


class MarketDataModel(QAbstractTableModel):
    """Table model for market data display"""
    
    def __init__(self):
        super().__init__()
        self.headers = ['Instrument', 'Last', 'Change', 'Volume', 'Bid', 'Ask', 'Time']
        self.market_data = []
        self.data_dict = {}  # instrument_id -> data index mapping
        
    def rowCount(self, parent=None):
        return len(self.market_data)
        
    def columnCount(self, parent=None):
        return len(self.headers)
        
    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if orientation == Qt.Orientation.Horizontal and role == Qt.ItemDataRole.DisplayRole:
            return self.headers[section]
        return QVariant()
        
    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or index.row() >= len(self.market_data):
            return QVariant()
            
        data_item = self.market_data[index.row()]
        column = index.column()
        
        if role == Qt.ItemDataRole.DisplayRole:
            if column == 0:  # Instrument
                return data_item.get('InstrumentID', '')
            elif column == 1:  # Last Price
                return f"{data_item.get('LastPrice', 0):.2f}"
            elif column == 2:  # Change
                last_price = data_item.get('LastPrice', 0)
                pre_close = data_item.get('PreClosePrice', 0)
                if pre_close > 0:
                    change = last_price - pre_close
                    return f"{change:+.2f}"
                return "0.00"
            elif column == 3:  # Volume
                return str(data_item.get('Volume', 0))
            elif column == 4:  # Bid
                return f"{data_item.get('BidPrice1', 0):.2f}"
            elif column == 5:  # Ask
                return f"{data_item.get('AskPrice1', 0):.2f}"
            elif column == 6:  # Time
                return data_item.get('UpdateTime', '')
                
        elif role == Qt.ItemDataRole.ForegroundRole:
            if column == 2:  # Color coding for change
                last_price = data_item.get('LastPrice', 0)
                pre_close = data_item.get('PreClosePrice', 0)
                if pre_close > 0:
                    change = last_price - pre_close
                    if change > 0:
                        return QColor(255, 0, 0)  # Red for up
                    elif change < 0:
                        return QColor(0, 128, 0)  # Green for down
                        
        return QVariant()
        
    def update_market_data(self, data: Dict):
        """Update market data for specific instrument"""
        instrument_id = data.get('InstrumentID', '')
        if not instrument_id:
            return
            
        if instrument_id in self.data_dict:
            # Update existing data
            row = self.data_dict[instrument_id]
            self.market_data[row] = data
            self.dataChanged.emit(self.index(row, 0), self.index(row, len(self.headers) - 1))
        else:
            # Add new data
            self.beginInsertRows(None, len(self.market_data), len(self.market_data))
            self.market_data.append(data)
            self.data_dict[instrument_id] = len(self.market_data) - 1
            self.endInsertRows()


class MarketDataWidget(QWidget):
    """Market data display widget with trading capabilities"""
    
    order_signal = pyqtSignal(dict)  # Signal for order placement
    
    def __init__(self, md_api, db_manager, parent=None):
        super().__init__(parent)
        self.md_api = md_api
        self.db_manager = db_manager
        self.subscribed_instruments = []
        
        self.setup_ui()
        self.setup_connections()
        self.setup_timer()
        
        # Subscribe to some default instruments
        self.subscribe_default_instruments()
        
    def setup_ui(self):
        self.setWindowTitle("Market Data & Trading")
        self.setGeometry(100, 100, 800, 600)
        
        # Main layout
        main_layout = QHBoxLayout()
        
        # Left panel - Controls
        left_panel = self.create_left_panel()
        main_layout.addWidget(left_panel)
        
        # Right panel - Market data table
        right_panel = self.create_right_panel()
        main_layout.addWidget(right_panel)
        
        self.setLayout(main_layout)
        
    def create_left_panel(self):
        """Create left control panel"""
        panel = QWidget()
        panel.setMaximumWidth(300)
        layout = QVBoxLayout()
        
        # Time display
        self.time_edit = QTimeEdit()
        self.time_edit.setDisplayFormat("HH:mm:ss")
        self.time_edit.setReadOnly(True)
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        self.time_edit.setFont(font)
        layout.addWidget(self.time_edit)
        
        # Current price display
        self.current_price = QLineEdit("0")
        self.current_price.setReadOnly(True)
        self.current_price.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.current_price.setStyleSheet("background-color: yellow; color: red; font-size: 14pt; font-weight: bold;")
        layout.addWidget(self.current_price)
        
        # Profit display
        self.profit_display = QLineEdit("0")
        self.profit_display.setReadOnly(True)
        self.profit_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.profit_display.setStyleSheet("background-color: yellow; color: magenta; font-size: 20pt;")
        layout.addWidget(self.profit_display)
        
        # Trading controls
        trading_group = self.create_trading_controls()
        layout.addWidget(trading_group)
        
        # Instrument subscription
        subscription_group = self.create_subscription_controls()
        layout.addWidget(subscription_group)
        
        # Status label
        self.status_label = QLabel("Ready")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        panel.setLayout(layout)
        return panel
        
    def create_trading_controls(self):
        """Create trading control widgets"""
        widget = QWidget()
        layout = QGridLayout()
        
        # Buy/Sell indicators
        layout.addWidget(QLabel("S"), 0, 0)
        layout.addWidget(QLabel("2"), 0, 1) 
        layout.addWidget(QLabel("1"), 0, 2)
        
        layout.addWidget(QLabel("B"), 1, 0)
        layout.addWidget(QLabel("1"), 1, 1)
        layout.addWidget(QLabel("1"), 1, 2)
        
        # Auto trading checkboxes
        self.check_auto_sell = QCheckBox("A")
        self.check_auto_sell.setChecked(True)
        layout.addWidget(self.check_auto_sell, 0, 3)
        
        self.check_auto_buy = QCheckBox("B") 
        layout.addWidget(self.check_auto_buy, 1, 3)
        
        # Volume spinboxes
        layout.addWidget(QLabel("L"), 2, 1)
        self.spin_long_volume = QSpinBox()
        self.spin_long_volume.setMinimum(1)
        self.spin_long_volume.setValue(1)
        layout.addWidget(self.spin_long_volume, 2, 3)
        
        layout.addWidget(QLabel("R"), 3, 1)
        self.spin_short_volume = QSpinBox()
        self.spin_short_volume.setMinimum(1)
        self.spin_short_volume.setValue(2)
        layout.addWidget(self.spin_short_volume, 3, 3)
        
        # Open/Close radio button
        self.radio_open_close = QRadioButton("o/c")
        layout.addWidget(self.radio_open_close, 0, 6)
        
        widget.setLayout(layout)
        return widget
        
    def create_subscription_controls(self):
        """Create instrument subscription controls"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Instrument input
        self.instrument_input = QLineEdit()
        self.instrument_input.setPlaceholderText("Enter instrument (e.g., au2412)")
        layout.addWidget(self.instrument_input)
        
        # Subscribe button
        btn_subscribe = QPushButton("Subscribe")
        btn_subscribe.clicked.connect(self.on_subscribe_clicked)
        layout.addWidget(btn_subscribe)
        
        # Update button
        btn_update = QPushButton("Update")
        btn_update.clicked.connect(self.on_update_clicked)
        layout.addWidget(btn_update)
        
        widget.setLayout(layout)
        return widget
        
    def create_right_panel(self):
        """Create right market data panel"""
        panel = QWidget()
        layout = QVBoxLayout()
        
        # Market data table
        self.market_data_model = MarketDataModel()
        self.table_view = QTableView()
        self.table_view.setModel(self.market_data_model)
        
        # Table styling
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_view.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        
        # Header styling
        header = self.table_view.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        # Font for table
        font = QFont()
        font.setPointSize(10)
        font.setBold(True)
        self.table_view.setFont(font)
        
        layout.addWidget(self.table_view)
        
        panel.setLayout(layout)
        return panel
        
    def setup_connections(self):
        """Setup signal connections"""
        # Connect to market data API
        self.md_api.market_data_update.connect(self.on_market_data_update)
        
        # Connect checkboxes for mutual exclusivity
        self.check_auto_sell.clicked.connect(self.on_auto_sell_clicked)
        self.check_auto_buy.clicked.connect(self.on_auto_buy_clicked)
        
    def setup_timer(self):
        """Setup update timer"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_time_display)
        self.timer.start(1000)  # Update every second
        
    def subscribe_default_instruments(self):
        """Subscribe to default instruments"""
        default_instruments = ['au2512', 'ag2512', 'cu2512']
        self.md_api.subscribe_market_data(default_instruments)
        self.subscribed_instruments.extend(default_instruments)
        self.status_label.setText(f"Subscribed to {len(default_instruments)} instruments")
        
    @pyqtSlot()
    def update_time_display(self):
        """Update time display"""
        current_time = QTime.currentTime()
        self.time_edit.setTime(current_time)
        
    @pyqtSlot(dict)
    def on_market_data_update(self, market_data):
        """Handle market data update"""
        # Update table model
        self.market_data_model.update_market_data(market_data)
        
        # Update current price display if this is the selected instrument
        instrument_id = market_data.get('InstrumentID', '')
        if instrument_id == 'au2412':  # Default main instrument
            last_price = market_data.get('LastPrice', 0)
            self.current_price.setText(f"{last_price:.2f}")
            
        # Save to database
        self.db_manager.insert_market_data(market_data)
        
        # Update profit calculation (simplified)
        self.update_profit_display()
        
    def update_profit_display(self):
        """Update profit display (simplified calculation)"""
        # This would normally calculate based on positions
        # For now, show a simple random-like value
        import random
        profit = random.randint(-1000, 1000)
        self.profit_display.setText(str(profit))
        
    @pyqtSlot()
    def on_subscribe_clicked(self):
        """Handle subscribe button click"""
        instrument = self.instrument_input.text().strip().upper()
        if not instrument:
            QMessageBox.warning(self, "Warning", "Please enter an instrument ID")
            return
            
        if instrument not in self.subscribed_instruments:
            self.md_api.subscribe_market_data([instrument])
            self.subscribed_instruments.append(instrument)
            self.status_label.setText(f"Subscribed to {instrument}")
            self.instrument_input.clear()
        else:
            self.status_label.setText(f"{instrument} already subscribed")
            
    @pyqtSlot()
    def on_update_clicked(self):
        """Handle update button click"""
        self.status_label.setText("Market data updated")
        
    @pyqtSlot()
    def on_auto_sell_clicked(self):
        """Handle auto sell checkbox"""
        if self.check_auto_sell.isChecked():
            self.check_auto_buy.setChecked(False)
            
    @pyqtSlot()
    def on_auto_buy_clicked(self):
        """Handle auto buy checkbox"""
        if self.check_auto_buy.isChecked():
            self.check_auto_sell.setChecked(False)
            
    def place_order(self, direction: str, instrument: str = "au2412"):
        """Place a trading order"""
        order_data = {
            'InstrumentID': instrument,
            'Direction': direction,  # '0' for buy, '1' for sell
            'CombOffsetFlag': '0' if not self.radio_open_close.isChecked() else '1',  # '0' open, '1' close
            'LimitPrice': 3000.0,  # This should be calculated from market data
            'VolumeTotalOriginal': self.spin_long_volume.value() if direction == '0' else self.spin_short_volume.value()
        }
        
        self.order_signal.emit(order_data)
        self.status_label.setText(f"Order placed: {direction} {instrument}")
        
    def closeEvent(self, event):
        """Handle widget close event"""
        # Unsubscribe from market data
        if self.subscribed_instruments:
            self.md_api.unsubscribe_market_data(self.subscribed_instruments)
        event.accept()