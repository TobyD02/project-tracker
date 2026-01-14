import requests
import os
from datetime import datetime, timezone

def update_repo_events(user: str, repo: str, last_checked: int):
    since = datetime.fromtimestamp(last_checked, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    headers = {"Authorization": f"Bearer {os.getenv('GITHUB_ACCESS_TOKEN')}"}

    url = f"https://api.github.com/repos/{user}/{repo}/commits?since={since}"
    response = requests.get(url, headers=headers)

    return response.json()

