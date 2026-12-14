from collections.abc import Iterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import schemas, services
from app.database import make_session_factory
from app.models import Plan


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

    return app


app = create_app()