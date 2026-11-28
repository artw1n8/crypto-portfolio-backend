from fastapi import APIRouter, Depends, HTTPException
from app.models import User
from app.dependency import get_current_user, get_db
from app.schemas import AlertCreate, AlertRead
from sqlalchemy.orm import Session
from app.services import alerts as alerts_service

router = APIRouter()

@router.post("/alerts/create", response_model=AlertRead, status_code=201)
async def create_alert(data: AlertCreate,
                 current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        alert = await alerts_service.create_alert(
            db=db,
            data=data,
            user_id = current_user.id
        )

    except alerts_service.AlertWrongSymbolError:
        raise HTTPException(
            status_code=400,
            detail="Invalid or unsupported coin symbol",
        )

    except alerts_service.AlertAlreadyExistsError:
        raise HTTPException(
            status_code=409,
            detail="Alert with this coin already exists",
        )

    return alert

@router.post("/alerts/delete", status_code=204)
def delete_alert(id: int,
               current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        alerts_service.delete_alert(
            db=db,
            id=id,
            user_id=current_user.id
        )

    except alerts_service.AlertNotExistsError:
        raise HTTPException(
            status_code=404,
            detail="Alert not found",
        )

@router.get("/alerts/get", response_model=AlertRead, status_code=200)
def get_alert(id: int,
               current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        alert = alerts_service.get_alert(
            db=db,
            id=id,
            user_id=current_user.id
        )

    except alerts_service.AlertNotExistsError:
        raise HTTPException(
            status_code=404,
            detail="Alert not found",
        )

    return alert

@router.get("/alerts/getall", response_model=list[AlertRead], status_code=200)
def get_all_alerts(current_user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    alerts = alerts_service.get_all_alerts(
        db=db,
        user_id=current_user.id
    )
    return alerts
