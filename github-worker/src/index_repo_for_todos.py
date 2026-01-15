import subprocess
import tempfile
import shutil

from src.database_interactions import create_branch, create_repository, create_todos
from src.entity.branch_entity import BranchEntity
from src.entity.todo_entity import TodoEntity

TODO_REGEX = r'^\s*(//|#|/\*|\*|--)\s*@?todo:'

def scan_worktree_for_todos(repo_path: str, repo_id: int, branch_id: int):
    result = subprocess.run(
        [
            "git", "grep",
            "-n",
            "-i",
            "-E",
            TODO_REGEX,
        ],
        cwd=repo_path,
        capture_output=True,
        text=True,
    )

    todos = []
    for line in result.stdout.splitlines():
        file, line_no, content = line.split(":", 2)
        todos.append(TodoEntity(
            file=file,
            line=int(line_no),
            content=content.strip(),
            repo_id=repo_id,
            branch_id=branch_id,
        ))

    return todos

def get_current_commit_hash(repo_path: str) -> str:
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=repo_path,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()

def index_repo_for_todos(repo_url: str):
    tmpdir = tempfile.mkdtemp(prefix="repo-scan-")

    try:
        # 1️⃣ Clone without blobs
        subprocess.run(
            [
                "git", "clone",
                "--filter=blob:none",
                repo_url,
                tmpdir,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        repo_id = create_repository(repo_url)

        # 2️⃣ List all remote branches
        branches_result = subprocess.run(
            ["git", "branch", "-r", "--format=%(refname:short)"],
            cwd=tmpdir,
            capture_output=True,
            text=True,
            check=True,
        )

        branches = [
            b.strip()
            for b in branches_result.stdout.splitlines()
            if not b.endswith("/HEAD")
        ]

        print(f"Found {len(branches)} branches")

        for branch in branches:
            print(f"Scanning branch {branch}", flush=True)
            # 3️⃣ Checkout branch
            subprocess.run(
                ["git", "checkout", "--force", branch],
                cwd=tmpdir,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )

            commit_hash = get_current_commit_hash(tmpdir)

            branch_id = create_branch(BranchEntity(repo_id=repo_id, commit_hash=commit_hash, name=branch))

            # 4️⃣ Scan this branch
            create_todos(
                scan_worktree_for_todos(
                    repo_path=tmpdir,
                    repo_id=repo_id,
                    branch_id=branch_id,
                )
            )

        return repo_id


    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)