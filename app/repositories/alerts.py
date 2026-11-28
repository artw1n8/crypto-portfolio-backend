from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.schemas import AlertCreate
from app.models import Alert


def get_by_symbols(db: Session, coin_symbol: str, user_id: int):
    return db.scalar(
        select(Alert).where(
            func.lower(Alert.coin_symbol) == coin_symbol.lower(),
            Alert.user_id == user_id,
            Alert.is_active == True,
        )
    )


def get_by_id(db: Session, alert_id: int, user_id: int):
    return db.scalar(select(Alert).where(Alert.id == alert_id, Alert.user_id == user_id))


def get_all_by_user(db: Session, user_id: int):
    return db.scalars(select(Alert).where(Alert.user_id == user_id)).all()


def get_active_by_symbol(db: Session, coin_symbol: str):
    return db.scalars(
        select(Alert).where(
            func.lower(Alert.coin_symbol) == coin_symbol.lower(),
            Alert.is_active == True,
        )
    ).all()


def get_all_active_symbols(db: Session) -> list[str]:
    result = db.scalars(
        select(func.lower(Alert.coin_symbol)).where(Alert.is_active == True).distinct()
    ).all()
    return list(result)


def trigger(db: Session, alert_id: int):
    alert = db.scalar(
        select(Alert).where(Alert.id == alert_id, Alert.is_active == True)
    )
    if alert:
        alert.is_active = False
    return alert


def deactivate(db: Session, alert_id: int, user_id: int):
    alert = db.scalar(select(Alert).where(Alert.id == alert_id, Alert.user_id == user_id))
    if alert:
        alert.is_active = False
    return alert


def create(db: Session, data: AlertCreate, user_id: int):
    alert = Alert(
        coin_symbol=data.coin_symbol.lower(),
        target_price=data.target_price,
        is_active=True,
        user_id=user_id
    )

    db.add(alert)
    db.flush()

    return alert


def delete(db: Session, alert_id: int, user_id: int):
    alert = db.scalar(select(Alert).where(Alert.id == alert_id, Alert.user_id == user_id))
    if alert:
        db.delete(alert)
