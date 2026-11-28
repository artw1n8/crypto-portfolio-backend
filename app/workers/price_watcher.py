import asyncio
from decimal import Decimal

import aiohttp

from app.database import SessionLocal
from app.repositories import alerts as alerts_repository

previous_prices: dict[str, Decimal] = {}
reload_event = asyncio.Event()


def notify_alerts_changed():
    reload_event.set()


def crossed_price(prev: Decimal, curr: Decimal, target: Decimal) -> bool:
    return (prev < target <= curr) or (prev > target >= curr)


def check_alerts(symbol: str, current_price: Decimal):
    prev = previous_prices.get(symbol)
    previous_prices[symbol] = current_price

    if prev is None:
        return

    db = SessionLocal()
    try:
        active_alerts = alerts_repository.get_active_by_symbol(db, symbol)
        for alert in active_alerts:
            if crossed_price(prev, current_price, alert.target_price):
                alerts_repository.trigger(db, alert.id)
                db.commit()
                print(f"Alert triggered: {symbol} crossed {alert.target_price}")
    except Exception:
        db.rollback()
    finally:
        db.close()


def get_active_symbols() -> list[str]:
    db = SessionLocal()
    try:
        return alerts_repository.get_all_active_symbols(db)
    finally:
        db.close()


async def watch_prices(stop_event: asyncio.Event):
    while not stop_event.is_set():
        symbols = get_active_symbols()

        if not symbols:
            reload_event.clear()
            try:
                await asyncio.wait_for(reload_event.wait(), timeout=5.0)
            except asyncio.TimeoutError:
                pass
            continue

        reload_event.clear()
        streams = "/".join(f"{s.lower()}@ticker" for s in symbols)
        url = f"wss://stream.binance.com:9443/stream?streams={streams}"

        try:
            async with aiohttp.ClientSession() as session:
                async with session.ws_connect(url, heartbeat=20) as ws:
                    while not stop_event.is_set():
                        if reload_event.is_set():
                            reload_event.clear()
                            if set(get_active_symbols()) != set(symbols):
                                break

                        try:
                            msg = await ws.receive(timeout=1.0)
                        except asyncio.TimeoutError:
                            continue

                        if msg.type == aiohttp.WSMsgType.TEXT:
                            payload = msg.json().get("data", {})
                            if payload.get("e") == "24hrTicker":
                                check_alerts(payload["s"].lower(), Decimal(payload["c"]))
                        elif msg.type in (
                            aiohttp.WSMsgType.ERROR,
                            aiohttp.WSMsgType.CLOSED,
                            aiohttp.WSMsgType.CLOSING,
                        ):
                            break
        except asyncio.CancelledError:
            return
        except Exception:
            await asyncio.sleep(5)
