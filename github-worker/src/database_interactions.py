from sqlalchemy import create_engine
import os

from sqlalchemy.orm import Session

from src.entity.base_entity import BaseEntity
from src.entity.repo_entity import RepoEntity
from src.entity.todo_entity import TodoEntity

postgres_user = os.getenv("POSTGRES_USER", "postgres")
postgres_password = os.getenv("POSTGRES_PASSWORD", "postgres")
postgres_host = os.getenv("POSTGRES_HOST", "postgres")
postgres_port = os.getenv("POSTGRES_PORT", "5432")
postgres_db = os.getenv("POSTGRES_DB", "postgres")

engine = create_engine(f"postgresql+psycopg2://{postgres_user}:{postgres_password}@{postgres_host}/{postgres_db}", echo=True)
BaseEntity.metadata.create_all(engine)

def create_repository(url: str) -> int:
    with Session(engine) as session:
        repo = RepoEntity(url=url)
        session.add(repo)
        session.commit()
        return repo.id

def create_todos(todos: list[TodoEntity]):
    with Session(engine) as session:
        session.add_all(todos)
        session.commit()