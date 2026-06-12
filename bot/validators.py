import re
import logging

logger = logging.getLogger(__name__)

def validate_and_sanitize_inputs(symbol, side, order_type, quantity, price=None):
    """
    Validates and sanitizes CLI arguments for placing a Binance Futures order.
    Only MARKET and LIMIT order types are allowed.
    
    Returns:
        dict: Sanitized inputs if valid.
    Raises:
        ValueError: If any validation rule is violated.
    """
    # 1. Validate symbol
    if not symbol or not isinstance(symbol, str):
        raise ValueError("Symbol must not be empty.")
    
    sanitized_symbol = symbol.strip().upper()
    if not re.match(r"^[A-Z0-9]{3,20}$", sanitized_symbol):
        raise ValueError(f"Invalid symbol: '{symbol}'. Symbol must be alphanumeric.")

    # 2. Validate side
    if not side or not isinstance(side, str):
        raise ValueError("Side must be BUY or SELL.")
    
    sanitized_side = side.strip().upper()
    if sanitized_side not in ["BUY", "SELL"]:
        raise ValueError(f"Invalid side: '{side}'. Side must be BUY or SELL.")

    # 3. Validate order type
    if not order_type or not isinstance(order_type, str):
        raise ValueError("Order type must be MARKET or LIMIT.")
        
    sanitized_order_type = order_type.strip().upper()
    if sanitized_order_type not in ["MARKET", "LIMIT"]:
        raise ValueError(f"Invalid order type: '{order_type}'. Order type must be MARKET or LIMIT.")

    # 4. Validate quantity
    try:
        sanitized_quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError("Quantity must be a valid number.")
    
    if sanitized_quantity <= 0:
        raise ValueError("Quantity must be greater than zero.")

    # 5. Validate price (only required/allowed for LIMIT orders)
    sanitized_price = None
    if price is not None and str(price).strip() != "":
        try:
            sanitized_price = float(price)
        except (TypeError, ValueError):
            raise ValueError("Price must be a valid number.")
        
        if sanitized_price <= 0:
            raise ValueError("Price must be greater than zero.")

    if sanitized_order_type == "LIMIT":
        if sanitized_price is None:
            raise ValueError("LIMIT orders require price.")
    else:
        if sanitized_price is not None:
            raise ValueError("Price should not be specified for MARKET orders.")

    logger.debug(
        "Input validation succeeded: symbol=%s, side=%s, type=%s, quantity=%s, price=%s",
        sanitized_symbol, sanitized_side, sanitized_order_type, sanitized_quantity, sanitized_price
    )
    
    return {
        "symbol": sanitized_symbol,
        "side": sanitized_side,
        "type": sanitized_order_type,
        "quantity": sanitized_quantity,
        "price": sanitized_price
    }
