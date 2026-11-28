from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.dependency import get_current_user
from app.models import User
from app.dependency import get_db
from app.services import market_data as market_data_service
from app.clients import binance

router = APIRouter()

@router.get("/coins")
async def get_coin_list(
    current_user: User = Depends(get_current_user),
):
    return await market_data_service.get_coin_list()

@router.get("/binance/pairs")
def get_trading_pairs(
    current_user: User = Depends(get_current_user),
):
    return market_data_service.get_trading_pairs()
