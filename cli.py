import argparse
import json
import logging
import os
import sys
from datetime import datetime, timezone

from bot.client import BinanceAPIError, BinanceFuturesTestnetClient
from bot.logging_config import setup_logging
from bot.orders import OrderRequest, submit_order
from bot.validators import (
    validate_order_type,
    validate_positive_decimal,
    validate_side,
    validate_symbol,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Place Binance Futures Testnet orders.")
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type", help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.001")
    parser.add_argument("--price", help="Required for LIMIT orders")
    parser.add_argument("--api-key", default=os.getenv("BINANCE_API_KEY"))
    parser.add_argument("--api-secret", default=os.getenv("BINANCE_API_SECRET"))
    parser.add_argument("--dry-run", action="store_true", help="Print request without sending")
    parser.add_argument(
        "--log-file",
        default=f"logs/order_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.log",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    setup_logging(args.log_file)
    logger = logging.getLogger("cli")

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_positive_decimal(args.quantity, "quantity")

        price = None
        if order_type == "LIMIT":
            if not args.price:
                raise ValueError("price is required for LIMIT orders")
            price = validate_positive_decimal(args.price, "price")

        order = OrderRequest(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )

        print("\n=== Order Request Summary ===")
        print(json.dumps(order.to_params(), indent=2))

        if args.dry_run:
            logger.info("Dry-run mode enabled; no order submitted")
            print("\n✅ Dry run successful. No order was sent.")
            return 0

        if not args.api_key or not args.api_secret:
            raise ValueError(
                "API credentials missing. Provide --api-key/--api-secret or env vars "
                "BINANCE_API_KEY/BINANCE_API_SECRET"
            )

        client = BinanceFuturesTestnetClient(args.api_key, args.api_secret)
        response = submit_order(client, order)

        print("\n=== Order Response Details ===")
        print(f"orderId: {response.get('orderId')}")
        print(f"status: {response.get('status')}")
        print(f"executedQty: {response.get('executedQty')}")
        print(f"avgPrice: {response.get('avgPrice', 'N/A')}")
        print("\n✅ Order placed successfully.")
        return 0

    except (ValueError, BinanceAPIError) as exc:
        logger.exception("Order placement failed")
        print(f"\n❌ Failed: {exc}")
        return 1
    except Exception as exc:
        logger.exception("Unexpected error")
        print(f"\n❌ Unexpected failure: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
