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

from src.database_interactions import create_repository, create_todos
from src.scan_repo_for_todos import scan_repo_for_todos
from src.update_repo_events import update_repo_events

redis_host = os.getenv("REDIS_HOST", "redis")
redis_port = os.getenv("REDIS_PORT", "6379")

app = Celery('tasks', broker=f"redis://{redis_host}:{redis_port}/0", backend=f"redis://{redis_host}:{redis_port}/1")

@app.task
def track_new_repository(user: str, repo: str):
    # Mark project as processing

    repo_url = f"https://github.com/{user}/{repo}.git"
    repo_id = create_repository(repo_url)

    todos = scan_repo_for_todos(repo_url, repo_id)

    create_todos(todos)

    # Mark project as successfully tracked

    check_next = datetime.now(timezone.utc) + timedelta(minutes=5)
    check_repo_for_updates.apply_async((user, repo, check_next), eta=check_next)

@app.task
def check_repo_for_updates(user: str, repo: str, last_checked: datetime):
    print(f"Checking repo: {user}/{repo}", flush=True)
    last_checked_timestamp = last_checked.timestamp()
    events = update_repo_events(user, repo, int(last_checked_timestamp))

    if len(events) > 0:
        # For now, just run the system again on the repository
        track_new_repository.apply_async((user, repo))

        # Only update last checked if events have been found
        last_checked = datetime.now(timezone.utc)

    check_next = datetime.now(timezone.utc) + timedelta(minutes=5)
    check_repo_for_updates.apply_async((user, repo, last_checked), eta=check_next)

track_new_repository.apply_async(("facebook","react"), countdown=1)
