import aiohttp
from decimal import Decimal

timeout = aiohttp.ClientTimeout(total=20)


async def get_current_price(symbol: str) -> Decimal | None:
    url = "https://api.binance.com/api/v3/ticker/price"

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(
            url,
            params={"symbol": symbol.upper()},
        ) as response:
            if response.status != 200:
                return None

            data = await response.json()
            return Decimal(data["price"])
