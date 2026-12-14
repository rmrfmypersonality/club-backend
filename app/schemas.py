from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PlanOut(ORMModel):
    id: int
    name: str
    visits: int | None
    days: int
    price: int