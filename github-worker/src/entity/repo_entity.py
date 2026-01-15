from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.entity.base_entity import BaseEntity


class RepoEntity(BaseEntity):
    __tablename__ = "repositories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    url: Mapped[str] = mapped_column(String(255))
