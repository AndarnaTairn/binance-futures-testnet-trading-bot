import hmac
import time
import hashlib
import logging
from urllib.parse import urlencode
import requests

logger = logging.getLogger(__name__)

class BinanceAPIError(Exception):
    """Exception raised for errors returned by the Binance API."""
    def __init__(self, status_code, error_code, message, response_body=None):
        self.status_code = status_code
        self.error_code = error_code
        self.message = message
        self.response_body = response_body
        super().__init__(f"Binance API Error (Status {status_code}): Code {error_code} - {message}")


class BinanceFuturesClient:
    """Wrapper client for the Binance Futures Testnet REST API."""
    
    BASE_URL = "https://testnet.binancefuture.com"
    
    def __init__(self, api_key: str, api_secret: str, recv_window: int = 5000):
        if not api_key or not api_secret:
            raise ValueError("Both API Key and Secret Key are required.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.recv_window = recv_window

    def _obfuscate_key(self, key: str) -> str:
        """Obfuscates credentials for secure logging."""
        if not key:
            return ""
        if len(key) <= 8:
            return "***"
        return f"{key[:4]}...{key[-4:]}"

    def _get_signature(self, query_string: str) -> str:
        """Generates HMAC-SHA256 signature."""
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def send_signed_request(self, method: str, endpoint: str, params: dict = None) -> dict:
        """
        Sends a signed REST request to the Binance Futures Testnet API.
        
        Args:
            method: HTTP method (e.g., 'GET', 'POST', 'DELETE')
            endpoint: API path (e.g., '/fapi/v1/order')
            params: Dict of parameters to include in the signature
            
        Returns:
            dict: Parsed JSON response.
        Raises:
            BinanceAPIError: If the server returns an error response.
            requests.exceptions.RequestException: If a network/timeout error occurs.
        """
        if params is None:
            params = {}
            
        # 1. Add timestamp and recvWindow
        params["timestamp"] = int(time.time() * 1000)
        params["recvWindow"] = self.recv_window
        
        # 2. Serialize parameters into query string
        query_string = urlencode(params)
        
        # 3. Generate signature
        signature = self._get_signature(query_string)
        
        # 4. Construct final URL with signature appended
        url = f"{self.BASE_URL}{endpoint}?{query_string}&signature={signature}"
        
        # Obfuscated information for secure logging
        obfuscated_headers = {
            "Content-Type": "application/json",
            "X-MBX-APIKEY": self._obfuscate_key(self.api_key)
        }
        obfuscated_url = f"{self.BASE_URL}{endpoint}?{query_string}&signature=***"

        logger.info("Sending signed API request: %s %s", method, obfuscated_url)
        logger.debug("Request headers: %s", obfuscated_headers)

        headers = {
            "X-MBX-APIKEY": self.api_key
        }

        # 5. Make request
        start_time = time.perf_counter()
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                timeout=15  # 15 seconds timeout
            )
            elapsed_time_ms = int((time.perf_counter() - start_time) * 1000)
        except requests.exceptions.RequestException as e:
            logger.error("Network error during API request: %s", str(e), exc_info=True)
            raise

        logger.info(
            "API Response received: Status %d | Time %d ms",
            response.status_code,
            elapsed_time_ms
        )
        logger.debug("Response headers: %s", dict(response.headers))
        logger.debug("Response body: %s", response.text)

        # 6. Parse and handle response
        try:
            response_json = response.json()
        except ValueError:
            logger.error("Failed to parse API response as JSON: %s", response.text)
            raise BinanceAPIError(
                status_code=response.status_code,
                error_code=-9999,
                message="Invalid JSON response from server",
                response_body=response.text
            )

        if response.status_code != 200:
            error_code = response_json.get("code", -1)
            error_msg = response_json.get("msg", "Unknown error")
            logger.warning(
                "API returned error: Status %d | Code %d | Message: %s",
                response.status_code,
                error_code,
                error_msg
            )
            raise BinanceAPIError(
                status_code=response.status_code,
                error_code=error_code,
                message=error_msg,
                response_body=response_json
            )

        return response_json
