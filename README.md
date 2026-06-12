# Binance Futures Testnet Trading Bot

A simple Python Command Line Interface (CLI) trading bot to place `MARKET` and `LIMIT` orders on the Binance Futures Testnet (USDT-M) using direct HTTP REST requests.

---

## Project Structure
```
trading_bot/
│
├── bot/
│   ├── __init__.py
│   ├── client.py        # Binance REST API client (signs requests, logs payloads)
│   ├── orders.py        # Maps inputs to Binance Futures API order formats
│   ├── validators.py    # Local parameter validation logic
│   └── logging_config.py# Sets up file-based logging to logs/trading_bot.log
│
├── cli.py               # Main CLI script
├── README.md            # Setup and execution instructions
├── requirements.txt     # Dependencies
├── .env.example         # Template for environment credentials
└── logs/                # Log directory (auto-created)
```

---

## Setup & Installation

### 1. Prerequisites
- Python 3.x installed.
- A Binance Demo Trading / Futures Testnet account with API credentials. You can register and obtain your API credentials at [testnet.binancefuture.com](https://testnet.binancefuture.com).

### 2. Installation
Navigate to the `trading_bot/` directory and install the required packages:
```bash
pip install -r requirements.txt
```

### 3. Environment Variable Configuration
Copy the `.env.example` file to `.env` in the project root:
```bash
copy .env.example .env
```
Open `.env` and fill in your Binance Futures Testnet credentials:
```env
BINANCE_API_KEY=your_binance_testnet_api_key
BINANCE_SECRET_KEY=your_binance_testnet_secret_key
```

---

## Run Examples

### 1. Place a MARKET Order
Places a market order to buy `0.001` BTC:
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### 2. Place a LIMIT Order
Places a limit order to sell `0.002` BTC at a price of `68000.00`:
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.002 --price 68000.00
```

---
## Verification

The application was tested successfully against Binance Demo Trading using valid API credentials.

### MARKET Order Test

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Result:

```text
Success: Order placed!
orderId: 15022128742
status: NEW
executedQty: 0.0000
```

### LIMIT Order Test

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 200000
```

Result:

```text
Success: Order placed!
orderId: 15022244986
status: NEW
executedQty: 0.0000
```

Detailed request and response logs are available in the logs directory.

## Assumptions

1. **Direct REST Integration**: Direct REST requests via the `requests` library are used for signing and dispatching requests to `https://testnet.binancefuture.com` to avoid library versioning mismatches.
2. **One-Way Mode**: The bot assumes the target testnet account is configured in One-Way Mode (which is default). No `positionSide` parameter is passed, so the exchange defaults the order to `BOTH`.
3. **Time in Force**: Limit orders are submitted with `timeInForce=GTC` (Good 'Til Canceled) as it is required by the Binance exchange engine for standard limit orders.
4. **Security**: API Secret keys are never printed to the console or logged to the log file. Logging of API keys and signatures is obfuscated.
