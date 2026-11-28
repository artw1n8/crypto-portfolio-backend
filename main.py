import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from app.api.v1.users import router as users_router
from app.api.v1.assets import router as assets_router
from app.api.v1.market_data import router as market_data_router
from app.api.v1.alerts import router as alerts_router

from app.database import Base, engine
from app.workers.price_watcher import watch_prices


@asynccontextmanager
async def lifespan(app: FastAPI):
    stop_event = asyncio.Event()
    task = asyncio.create_task(watch_prices(stop_event))
    yield
    stop_event.set()
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass


app = FastAPI(lifespan=lifespan)

Base.metadata.create_all(bind=engine)

app.include_router(users_router, prefix="/api/v1", tags=["users"])
app.include_router(assets_router, prefix="/api/v1", tags=["assets"])
app.include_router(market_data_router, prefix="/api/v1", tags=["market"])
app.include_router(alerts_router, prefix="/api/v1", tags=["alerts"])
