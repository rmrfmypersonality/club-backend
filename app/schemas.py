from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Phone = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^\+?[0-9]{10,15}$")]


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PlanOut(ORMModel):
    id: int
    name: str
    visits: int | None
    days: int
    price: int


class ClientCreate(BaseModel):
    name: Name
    phone: Phone


class ClientOut(ORMModel):
    id: int
    name: str
    phone: str


class MembershipCreate(BaseModel):
    plan_id: int


class MembershipOut(ORMModel):
    id: int
    client_id: int
    plan_id: int
    start_date: date
    end_date: date
    visits_left: int | None


class ClientWithMembership(ClientOut):
    active_membership: MembershipOut | None


class VisitOut(ORMModel):
    id: int
    client_id: int
    membership_id: int
    visited_at: datetime


class VisitCreated(VisitOut):
    visits_left: int | None