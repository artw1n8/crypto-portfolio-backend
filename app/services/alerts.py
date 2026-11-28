from sqlalchemy.orm import Session

from app.schemas import AlertCreate
from app.repositories import alerts as alerts_repository
from app.models import Alert
from app.clients import binance
from app.workers.price_watcher import notify_alerts_changed


class AlertAlreadyExistsError(Exception):
    pass


class AlertWrongSymbolError(Exception):
    pass


class AlertNotExistsError(Exception):
    pass


async def create_alert(db: Session, data: AlertCreate, user_id: int) -> Alert:
    price = await binance.get_current_price(data.coin_symbol)
    if price is None:
        raise AlertWrongSymbolError

    existing = alerts_repository.get_by_symbols(db, data.coin_symbol, user_id)
    if existing is not None:
        raise AlertAlreadyExistsError

    try:
        alert = alerts_repository.create(db, data, user_id)
        db.commit()
    except Exception:
        db.rollback()
        raise

    db.refresh(alert)
    notify_alerts_changed()
    return alert


def delete_alert(db: Session, id: int, user_id: int):
    existing = alerts_repository.get_by_id(db, id, user_id)
    if not existing:
        raise AlertNotExistsError

    try:
        alerts_repository.delete(db, id, user_id)
        db.commit()
    except Exception:
        db.rollback()
        raise

    notify_alerts_changed()


def get_alert(db: Session, id: int, user_id: int) -> Alert:
    existing = alerts_repository.get_by_id(db, id, user_id)
    if not existing:
        raise AlertNotExistsError
    return existing


def get_all_alerts(db: Session, user_id: int) -> list[Alert]:
    return alerts_repository.get_all_by_user(db, user_id)
