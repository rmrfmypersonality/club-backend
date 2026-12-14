from sqlalchemy.orm import Session

from app.models import Plan

PLANS = [
    {"id": 1, "name": "Разовое", "visits": 1, "days": 7, "price": 1000},
    {"id": 2, "name": "8 занятий", "visits": 8, "days": 30, "price": 6000},
    {"id": 3, "name": "Безлимит", "visits": None, "days": 30, "price": 9000},
]


def seed_plans(db: Session) -> None:
    for data in PLANS:
        if db.get(Plan, data["id"]) is None:
            db.add(Plan(**data))
    db.commit()