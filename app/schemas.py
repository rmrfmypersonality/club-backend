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