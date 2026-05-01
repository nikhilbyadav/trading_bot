from dataclasses import dataclass
from typing import Any

from bot.client import BinanceFuturesTestnetClient


@dataclass
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: str
    price: str | None = None

    def to_params(self) -> dict[str, Any]:
        params: dict[str, Any] = {
            "symbol": self.symbol,
            "side": self.side,
            "type": self.order_type,
            "quantity": self.quantity,
        }
        if self.order_type == "LIMIT":
            params["timeInForce"] = "GTC"
            params["price"] = self.price
        return params


def submit_order(client: BinanceFuturesTestnetClient, order: OrderRequest) -> dict[str, Any]:
    return client.place_order(**order.to_params())
