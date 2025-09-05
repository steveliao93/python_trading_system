# Python Trading System

This is a Python developed trading software for SHFE (Shanghai Futures Exchange). The system provides real-time market data, order management, and trading capabilities through a modern PyQt6 GUI.

## Features

- **User Authentication**: Secure login to SHFE trading servers

  <img width="630" height="394" alt="image" src="https://github.com/user-attachments/assets/f9218737-15c8-4a7f-a769-af3717e8b080" />

- **Real-time Market Data**: Live price feeds and market information

  <img width="791" height="624" alt="image" src="https://github.com/user-attachments/assets/91f2e0f7-b269-49cb-9328-70e550d16b2b" />

- **Order Management**: Place, modify, and cancel trading orders
- **Position Management**: Track positions and P&L
- **Data Persistence**: SQLite database for storing market data and trading records

## Architecture

### Core Components

1. **API Layer** (`api/`)
   - `trader_api.py`: Trading operations and order management
   - `md_api.py`: Market data subscription and handling

2. **GUI Layer** (`gui/`)
   - `login_dialog.py`: User authentication dialog
   - `login_main.py`: Main application window
   - `market_data_widget.py`: Real-time market data display and trading

3. **Core Services** (`core/`)
   - `database.py`: SQLite database management and data persistence

4. **Configuration** (`config/`)
   - `settings.py`: Application settings and server configurations

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd python_trading_system
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python main.py
   ```

## Configuration

### Server Settings

The system supports multiple SHFE server configurations in `config/settings.py`:

- **Server 1**: Primary production server (180.166.12.248)
- **Server 2**: Secondary server (101.230.185.213) 
- **Server 3**: Local testing server (127.0.0.1)

### Authentication

Configure your SHFE credentials in the login dialog:
- **Broker ID**: 4020 (default)
- **Auth Code**: L6HTO9EXQ83ASX36 (default)
- **App ID**: client_family_1.1 (default)

## Usage

1. **Launch Application**: Run `python main.py`

2. **Login Process**:
   - Click "Login" button in main window
   - Enter your SHFE user credentials
   - Select appropriate server
   - Click "Login" to authenticate

3. **Market Data**:
   - Access through "Trading" menu or toolbar
   - Subscribe to instruments (e.g., au2412, ag2412)
   - View real-time price updates

4. **Trading Operations**:
   - Use the market data widget for order placement
   - Configure buy/sell parameters
   - Monitor positions and P&L

## Database Schema

The system creates the following SQLite tables:

- `market_data`: Real-time price and volume data
- `orders`: Trading order records
- `trades`: Executed trade records  
- `positions`: Position holdings
- `account_info`: Account balance and margin information
- `system_log`: Application logs and events

## Development Notes

### Simulation Mode

The current implementation includes simulation mode for development and testing:
- Market data is generated with realistic price movements
- Orders are simulated with success responses
- No actual connection to SHFE servers required

### CTP Integration

To connect to actual SHFE servers, replace the simulation code with proper CTP API integration:

```python
# In api/trader_api.py and api/md_api.py
self.simulation_mode = False  # Set to False for production

# TODO: Initialize actual CTP API
# from ctpy import *
# self.api = CThostFtdcTraderApi.CreateFtdcTraderApi("flow/")
```
### Testing

The system includes comprehensive error handling and logging:

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Run with simulation mode for testing
python main.py
```

## Contributing

1. Follow Python PEP 8 style guidelines
2. Add docstrings to all public methods
3. Include unit tests for new features
4. Update this README for significant changes
