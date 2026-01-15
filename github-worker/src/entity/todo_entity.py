from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from src.entity.base_entity import BaseEntity


class TodoEntity(BaseEntity):
    __tablename__ = "todos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file:  Mapped[str] = mapped_column(String(255))
    line: Mapped[int] = mapped_column(Integer)
    content: Mapped[str] = mapped_column(String(255))
    repo_id: Mapped[int] = mapped_column(ForeignKey("repositories.id"))
    branch_id: Mapped[int] = mapped_column(ForeignKey("branches.id"))