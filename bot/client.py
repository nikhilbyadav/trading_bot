import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode

import requests


class BinanceAPIError(Exception):
    pass


class BinanceFuturesTestnetClient:
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = "https://testnet.binancefuture.com",
        timeout: int = 10,
    ) -> None:
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.logger = logging.getLogger(self.__class__.__name__)

    def _sign(self, params: dict[str, Any]) -> str:
        query = urlencode(params, doseq=True)
        return hmac.new(
            self.api_secret.encode("utf-8"), query.encode("utf-8"), hashlib.sha256
        ).hexdigest()

    def _request(self, method: str, path: str, signed: bool = False, **params: Any) -> dict[str, Any]:
        headers = {"X-MBX-APIKEY": self.api_key}
        url = f"{self.base_url}{path}"

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = params.get("recvWindow", 5000)
            params["signature"] = self._sign(params)

        self.logger.info("API request | method=%s path=%s params=%s", method, path, params)

        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                params=params,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            self.logger.exception("Network error for %s %s", method, url)
            raise BinanceAPIError(f"Network failure: {exc}") from exc

        self.logger.info(
            "API response | status=%s body=%s", response.status_code, response.text
        )

        if response.status_code >= 400:
            raise BinanceAPIError(
                f"Binance API error [{response.status_code}]: {response.text}"
            )

        return response.json()

    def place_order(self, **order_params: Any) -> dict[str, Any]:
        return self._request("POST", "/fapi/v1/order", signed=True, **order_params)
