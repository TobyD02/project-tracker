"""
Main entrypoint for the github-worker.
Worker will have two functionalities:
- Processing new repositories (via cloning and tracing through history)
- Monitoring existing repositories (via github API events endpoint)
"""
import json
from celery import Celery
from datetime import datetime, timedelta, timezone
import os

from src.database_interactions import create_repository, create_todos, get_number_of_todos, get_repository, get_all_repo_branches
from src.index_repo_for_todos import index_repo_for_todos
from src.monitor_repo_for_updates import monitor_repo_for_updates
from src.update_repo_events import update_repo_events

redis_host = os.getenv("REDIS_HOST", "redis")
redis_port = os.getenv("REDIS_PORT", "6379")

app = Celery('tasks', broker=f"redis://{redis_host}:{redis_port}/0", backend=f"redis://{redis_host}:{redis_port}/1")

@app.task
def index_new_repo(user: str, repo: str):
    # Mark project as processing

    repo_url = f"https://github.com/{user}/{repo}.git"
    repo_id = index_repo_for_todos(repo_url)

    check_next = datetime.now(timezone.utc) + timedelta(minutes=1)
    monitor_existing_repo.apply_async((repo_id,), eta=check_next)

@app.task
def monitor_existing_repo(repo_id: int):

    ## Clone repository again (depth=1)
    ## Grab all existing/known branches associated with repo (from db)
    ## Check if any branches have been removed or added
    ## - If removed - delete branch and associated todos
    ## For each branch:
    ## - If new, index todos
    ## - If already existing, check commit hash to see if it has changed
    ##   - If changed, either reindex entire branch
    ##   - If unchanged (i.e. same commit hash), move on

    repo = get_repository(repo_id)
    existing_branches = get_all_repo_branches(repo_id)
    monitor_repo_for_updates(repo, existing_branches)

    check_next = datetime.now(timezone.utc) + timedelta(minutes=1)
    monitor_existing_repo.apply_async((repo.id,), eta=check_next)

index_new_repo.apply_async(("facebook","react"), countdown=1)
