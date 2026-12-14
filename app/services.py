from datetime import date

from fastapi import HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import Client, Membership, Plan

PLANS = [
    {"id": 1, "name": "Разовое", "visits": 1, "days": 7, "price": 1000},
    {"id": 2, "name": "8 занятий", "visits": 8, "days": 30, "price": 6000},
    {"id": 3, "name": "Безлимит", "visits": None, "days": 30, "price": 9000},
]


def today() -> date:
    return date.today()


def seed_plans(db: Session) -> None:
    for data in PLANS:
        if db.get(Plan, data["id"]) is None:
            db.add(Plan(**data))
    db.commit()


def get_client_or_404(db: Session, client_id: int) -> Client:
    client = db.get(Client, client_id)
    if client is None:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    return client


def get_active_membership(db: Session, client_id: int) -> Membership | None:
    query = select(Membership).where(
        Membership.client_id == client_id,
        Membership.end_date >= today(),
        or_(Membership.visits_left.is_(None), Membership.visits_left > 0),
    )
    return db.scalars(query).first()