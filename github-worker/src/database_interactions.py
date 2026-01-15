from sqlalchemy import create_engine
import os

from sqlalchemy.orm import Session

from src.entity.base_entity import BaseEntity
from src.entity.branch_entity import BranchEntity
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

def get_repository(repo_id: int) -> RepoEntity:
    with Session(engine) as session:
        return session.query(RepoEntity).get(repo_id)

def create_todos(todos: list[TodoEntity]):
    with Session(engine) as session:
        session.add_all(todos)
        session.commit()

def delete_todos_using_branch_id(branch_id: int):
    with Session(engine) as session:
        session.query(TodoEntity).filter(TodoEntity.branch_id == branch_id).delete()

def create_branch(branch: BranchEntity):
    with Session(engine) as session:
        session.add(branch)
        session.commit()
        return branch.id

def update_branch(branch: BranchEntity):
    with Session(engine) as session:
        session.merge(branch)
        session.commit()

def delete_branches(branches: list[BranchEntity]):
    with Session(engine) as session:
        for branch in branches:
            session.delete(branch)
        session.commit()

def get_all_repo_branches(repo_id: int):
    with Session(engine) as session:
        return session.query(BranchEntity).filter(BranchEntity.repo_id == repo_id).all()

def get_number_of_todos():
    with Session(engine) as session:
        return session.query(TodoEntity).count()
