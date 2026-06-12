import logging
from bot.client import BinanceFuturesClient

logger = logging.getLogger(__name__)

def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None
) -> dict:
    """
    Constructs order parameters and submits a new order to the Binance Futures API.
    
    Args:
        client: Instance of BinanceFuturesClient.
        symbol: The trading pair (e.g. 'BTCUSDT').
        side: 'BUY' or 'SELL'.
        order_type: 'MARKET' or 'LIMIT'.
        quantity: Order quantity.
        price: Price for LIMIT orders.
        
    Returns:
        dict: The raw API response payload.
    """
    logger.info(
        "Preparing order submission: symbol=%s, side=%s, type=%s, qty=%s, price=%s",
        symbol, side, order_type, quantity, price
    )
    
    # Base parameters required for all order types
    params = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity
    }
    
    # Conditional configuration for LIMIT
    if order_type == "LIMIT":
        params["price"] = price
        params["timeInForce"] = "GTC"
        
    logger.debug("Placing order with API parameters: %s", params)
    
    # Call the API client
    response = client.send_signed_request(
        method="POST",
        endpoint="/fapi/v1/order",
        params=params
    )
    
    logger.info(
        "Order placed successfully: orderId=%s, status=%s",
        response.get("orderId"),
        response.get("status")
    )
    
    return response
