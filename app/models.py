from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Plan(Base):
    """Тариф"""

    __tablename__ = "plans"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    visits: Mapped[int | None]  # None = безлимит
    days: Mapped[int]
    price: Mapped[int]  # в рублях