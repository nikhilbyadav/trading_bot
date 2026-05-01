# Binance Futures Testnet Trading Bot

A simplified Python CLI trading bot for **Binance USDT-M Futures Testnet** (`https://testnet.binancefuture.com`) with reusable structure, validation, logging, and error handling.

## Features
- Place **MARKET** and **LIMIT** orders.
- Supports both sides: **BUY** and **SELL**.
- CLI validation for `symbol`, `side`, `type`, `quantity`, and `price` (for LIMIT).
- Structured layers:
  - `bot/client.py`: API client + signing + request handling
  - `bot/orders.py`: order request model and submit logic
  - `bot/validators.py`: input validation
  - `bot/logging_config.py`: file + console logging setup
  - `cli.py`: CLI entry point
- Logs API requests, responses, and errors to a log file.
- Graceful error messages for invalid inputs, API failures, and network problems.

## Project Structure
```text
trading_bot/
  bot/
    __init__.py
    client.py
    orders.py
    validators.py
    logging_config.py
  logs/
    market_order.log
    limit_order.log
  cli.py
  requirements.txt
  README.md
```

## Setup
1. Use Python 3.10+.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create Binance Futures Testnet API credentials.
4. Export credentials (or pass via CLI flags):
   ```bash
   export BINANCE_API_KEY="your_key"
   export BINANCE_API_SECRET="your_secret"
   ```

## Run Examples
### MARKET order
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### LIMIT order
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 80000
```

### Dry-run examples (no order is sent)
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run --log-file logs/market_order.log
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 80000 --dry-run --log-file logs/limit_order.log
```

## Notes / Assumptions
- Base URL is fixed to Binance Futures Testnet: `https://testnet.binancefuture.com`.
- LIMIT orders default to `timeInForce=GTC`.
- `avgPrice` may be `0.00000` or absent for unfilled/new LIMIT orders.
- Included sample logs (`logs/market_order.log`, `logs/limit_order.log`) were generated using dry-run mode; run real orders with valid testnet keys to produce API request/response logs.
