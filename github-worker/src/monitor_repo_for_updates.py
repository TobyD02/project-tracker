import subprocess
import tempfile
import shutil

from src.database_interactions import create_branch, create_repository, create_todos, delete_branches, \
    delete_todos_using_branch_id, update_branch
from src.entity.branch_entity import BranchEntity
from src.entity.repo_entity import RepoEntity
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


def get_remote_branches_with_hashes(repo_path: str) -> dict[str, str]:
    result = subprocess.run(
        [
            "git",
            "for-each-ref",
            "refs/remotes",
            "--format=%(refname:short) %(objectname)",
        ],
        cwd=repo_path,
        capture_output=True,
        text=True,
        check=True,
    )

    branches = {}
    for line in result.stdout.splitlines():
        name, sha = line.split(" ", 1)
        if not name.endswith("/HEAD"):
            branches[name] = sha

    return branches

def monitor_repo_for_updates(repo: RepoEntity, existing_branches: list[BranchEntity]):
    tmpdir = tempfile.mkdtemp(prefix="repo-scan-")

    try:
        subprocess.run(
            ["git", "clone", "--filter=blob:none", repo.url, tmpdir],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        remote_branches = get_remote_branches_with_hashes(tmpdir)

        existing_by_name = {b.name: b for b in existing_branches}

        # Handle deleted branches
        branches_to_delete = [
            b for name, b in existing_by_name.items()
            if name not in remote_branches
        ]
        delete_branches(branches_to_delete)

        print(f"Found {len(remote_branches)} branches")

        for branch_name, commit_hash in remote_branches.items():
            existing = existing_by_name.get(branch_name)

            # Fast path: unchanged
            if existing and existing.commit_hash == commit_hash:
                print(f"Branch {branch_name} has not changed, skipping")
                continue

            print(f"Branch {branch_name} changed or new, scanning")

            # Update or create branch record
            if existing:
                delete_todos_using_branch_id(existing.id)
                existing.commit_hash = commit_hash
                update_branch(existing)
                branch_id = existing.id
            else:
                branch_id = create_branch(
                    BranchEntity(
                        repo_id=repo.id,
                        commit_hash=commit_hash,
                        name=branch_name,
                    )
                )

            # Only NOW do we checkout
            subprocess.run(
                ["git", "checkout", "--force", branch_name],
                cwd=tmpdir,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )

            create_todos(
                scan_worktree_for_todos(
                    repo_path=tmpdir,
                    repo_id=repo.id,
                    branch_id=branch_id,
                )
            )

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
