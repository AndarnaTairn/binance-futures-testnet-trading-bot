import os
import sys
import argparse
import logging
from dotenv import load_dotenv

# Add the project directory to sys.path to ensure absolute imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bot.logging_config import setup_logging
from bot.validators import validate_and_sanitize_inputs
from bot.client import BinanceFuturesClient, BinanceAPIError
from bot.orders import place_order

def main():
    # Setup structured logging to file
    setup_logging()
    logger = logging.getLogger("bot.cli")

    # Load environment variables
    load_dotenv()

    # Parse CLI Arguments
    parser = argparse.ArgumentParser(
        description="CLI tool to place orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair symbol (e.g. BTCUSDT)")
    parser.add_argument("--side", required=True, help="Order side (BUY/SELL)")
    parser.add_argument("--type", required=True, help="Order type (MARKET/LIMIT)")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Limit price (required for LIMIT orders)")

    args = parser.parse_args()

    # Fetch Credentials
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_SECRET_KEY")

    if not api_key or not api_secret:
        print("Error: Missing Binance Testnet Credentials.")
        print("Please configure BINANCE_API_KEY and BINANCE_SECRET_KEY in a .env file.")
        logger.error("Credentials missing. BINANCE_API_KEY or BINANCE_SECRET_KEY environment variables not set.")
        sys.exit(1)

    # 1. Input Validation and Sanitization
    try:
        sanitized = validate_and_sanitize_inputs(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price
        )
    except ValueError as val_err:
        print(f"Validation Error: {val_err}")
        logger.warning("CLI validation failed: %s", str(val_err))
        sys.exit(1)

    # 2. Print Order Request Summary exactly as specified in the requirements
    print("===== ORDER SUMMARY =====")
    print(f"Symbol: {sanitized['symbol']}")
    print(f"Side: {sanitized['side']}")
    print(f"Type: {sanitized['type']}")
    print(f"Quantity: {sanitized['quantity']}")
    if sanitized['type'] == 'LIMIT':
        print(f"Price: {sanitized['price']}")
    print("===============")

    logger.info("CLI placing order: %s", sanitized)

    # Initialize Client & Place Order
    try:
        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        response = place_order(
            client=client,
            symbol=sanitized["symbol"],
            side=sanitized["side"],
            order_type=sanitized["type"],
            quantity=sanitized["quantity"],
            price=sanitized["price"]
        )
        
        # 3. Print Order Response on Success
        order_id = response.get("orderId")
        status = response.get("status")
        executed_qty = response.get("executedQty")
        avg_price = response.get("avgPrice")
        
        print("Success: Order placed!")
        print(f"orderId: {order_id}")
        print(f"status: {status}")
        print(f"executedQty: {executed_qty}")
        print(f"avgPrice: {avg_price}")

    except BinanceAPIError as api_err:
        print(f"Failure: {api_err.message}")
        sys.exit(1)
    except Exception as e:
        print(f"Failure: Network or unexpected error occurred. Details: {e}")
        logger.error("Unexpected error in CLI execution", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
