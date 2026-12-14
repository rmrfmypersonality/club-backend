from collections.abc import Iterator
from contextlib import asynccontextmanager
from datetime import datetime, timedelta

from fastapi import Depends, FastAPI, HTTPException, Request
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import schemas, services
from app.database import make_session_factory
from app.models import Client, Membership, Plan, Visit


def get_db(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as db:
        yield db


def client_with_membership(db: Session, client: Client) -> dict:
    return {
        "id": client.id,
        "name": client.name,
        "phone": client.phone,
        "active_membership": services.get_active_membership(db, client.id),
    }


def create_app(database_url: str = "sqlite:///club.db") -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.session_factory = make_session_factory(database_url)
        with app.state.session_factory() as db:
            services.seed_plans(db)
        yield

    app = FastAPI(title="Club backend", lifespan=lifespan)

    @app.get("/plans", response_model=list[schemas.PlanOut])
    def list_plans(db: Session = Depends(get_db)):
        return db.scalars(select(Plan).order_by(Plan.id)).all()

    @app.post("/clients", response_model=schemas.ClientOut, status_code=201)
    def create_client(data: schemas.ClientCreate, db: Session = Depends(get_db)):
        client = Client(name=data.name, phone=data.phone)
        db.add(client)
        try:
            db.commit()
        except IntegrityError:
            raise HTTPException(status_code=409, detail="Клиент с таким телефоном уже есть")
        return client

    @app.get("/clients", response_model=schemas.ClientWithMembership)
    def find_client(phone: schemas.Phone, db: Session = Depends(get_db)):
        client = db.scalars(select(Client).where(Client.phone == phone)).first()
        if client is None:
            raise HTTPException(status_code=404, detail="Клиент не найден")
        return client_with_membership(db, client)

    @app.get("/clients/{client_id}", response_model=schemas.ClientWithMembership)
    def get_client(client_id: int, db: Session = Depends(get_db)):
        client = services.get_client_or_404(db, client_id)
        return client_with_membership(db, client)

    @app.post(
        "/clients/{client_id}/memberships",
        response_model=schemas.MembershipOut,
        status_code=201,
    )
    def sell_membership(
        client_id: int, data: schemas.MembershipCreate, db: Session = Depends(get_db)
    ):
        services.get_client_or_404(db, client_id)
        plan = db.get(Plan, data.plan_id)
        if plan is None:
            raise HTTPException(status_code=404, detail="Тариф не найден")
        if services.get_active_membership(db, client_id) is not None:
            raise HTTPException(status_code=409, detail="У клиента уже есть активный абонемент")

        start = services.today()
        membership = Membership(
            client_id=client_id,
            plan_id=plan.id,
            start_date=start,
            end_date=start + timedelta(days=plan.days),
            visits_left=plan.visits,
        )
        db.add(membership)
        db.commit()
        return membership

    @app.post(
        "/clients/{client_id}/visits",
        response_model=schemas.VisitCreated,
        status_code=201,
    )
    def add_visit(client_id: int, db: Session = Depends(get_db)):
        services.get_client_or_404(db, client_id)
        no_membership = HTTPException(status_code=400, detail="Нет активного абонемента")

        membership = services.get_active_membership(db, client_id)
        if membership is None:
            raise no_membership

        if membership.visits_left is not None:
            result = db.execute(
                update(Membership)
                .where(Membership.id == membership.id, Membership.visits_left > 0)
                .values(visits_left=Membership.visits_left - 1)
            )
            if result.rowcount == 0:
                raise no_membership

        visit = Visit(client_id=client_id, membership_id=membership.id, visited_at=datetime.now())
        db.add(visit)
        db.commit()
        db.refresh(membership)

        return {
            "id": visit.id,
            "client_id": visit.client_id,
            "membership_id": visit.membership_id,
            "visited_at": visit.visited_at,
            "visits_left": membership.visits_left,
        }

    @app.get("/clients/{client_id}/visits", response_model=list[schemas.VisitOut])
    def list_visits(client_id: int, db: Session = Depends(get_db)):
        services.get_client_or_404(db, client_id)
        query = (
            select(Visit)
            .where(Visit.client_id == client_id)
            .order_by(Visit.visited_at.desc(), Visit.id.desc())
        )
        return db.scalars(query).all()

    return app


app = create_app()