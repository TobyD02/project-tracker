"""
Main entrypoint for the github-worker.
Worker will have two functionalities:
- Processing new repositories (via cloning and tracing through history)
- Monitoring existing repositories (via github API events endpoint)
"""
import time

from celery import Celery
from datetime import datetime, timedelta, timezone

from src.scan_repo import scan_repo_for_todos_with_age
from src.update_repo_events import update_repo_events

app = Celery('tasks', broker="redis://redis:6379/0", backend="redis://redis:6379/1")

@app.task
def track_new_repository(user: str, repo: str):
    # Mark project as processing

    todos = scan_repo_for_todos_with_age(
        f"https://github.com/{user}/{repo}.git"
    )

    print(f"Found {len(todos)} todos in {user}/{repo}")

    # Mark project as successfully tracked
    check_next = datetime.now(timezone.utc) + timedelta(minutes=5)
    check_repo_for_updates.apply_async((user, repo, check_next), eta=check_next)

@app.task
def check_repo_for_updates(user: str, repo: str, last_checked: datetime):
    print(f"Checking repo: {user}/{repo}", flush=True)
    last_checked_timestamp = last_checked.timestamp()
    events = update_repo_events(user, repo, last_checked_timestamp)

    if len(events) > 0:
        # For now, just run the system again on the repository
        track_new_repository.apply_async((user, repo))

        # Only update last checked if events have been found
        last_checked = datetime.now(timezone.utc)

    check_next = datetime.now(timezone.utc) + timedelta(minutes=5)
    check_repo_for_updates.apply_async((user, repo, last_checked), eta=check_next)

track_new_repository.apply_async(("facebook","react"), countdown=1)
