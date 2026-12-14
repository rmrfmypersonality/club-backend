from collections.abc import Iterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import schemas, services
from app.database import make_session_factory
from app.models import Client, Plan


def get_db(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as db:
        yield db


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

    @app.get("/clients/{client_id}", response_model=schemas.ClientOut)
    def get_client(client_id: int, db: Session = Depends(get_db)):
        return services.get_client_or_404(db, client_id)

    return app


app = create_app()