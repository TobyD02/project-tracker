"""
Clones repo at full depth, finds all todos and then goes through blame to find when they were added.
Not currently the solution I have opted for - instead I think it makes more sense to mark when they were discovered
instead of created.
"""
import subprocess
import tempfile
import shutil
from datetime import datetime

TODO_REGEX = r'^\s*(//|#|/\*|\*|--)\s*@?todo:'


def scan_repo_for_todos_with_age(repo_url: str):
    tmpdir = tempfile.mkdtemp(prefix="repo-scan-")
    todos = []

    try:
        print("Cloning repo...", flush=True)
        # Shallow clone is NOT enough for blame
        subprocess.run(
            ["git", "clone", repo_url, tmpdir],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print("repo cloned. finding todos", flush=True)

        # Find TODO lines
        grep = subprocess.run(
            ["git", "grep", "-n", "-i", "-E", TODO_REGEX],
            cwd=tmpdir,
            capture_output=True,
            text=True,
        )

        print("Found todos - finding blame", flush=True)

        for line in grep.stdout.splitlines():
            file, line_no, content = line.split(":", 2)

            blame = subprocess.run(
                [
                    "git", "blame",
                    "-L", f"{line_no},{line_no}",
                    "--line-porcelain",
                    file,
                ],
                cwd=tmpdir,
                capture_output=True,
                text=True,
            )

            commit = None
            author = None
            timestamp = None

            for blame_line in blame.stdout.splitlines():
                if blame_line.startswith("author "):
                    author = blame_line[7:]
                elif blame_line.startswith("author-time "):
                    timestamp = datetime.fromtimestamp(
                        int(blame_line.split()[1])
                    )
                elif blame_line and not blame_line.startswith("\t"):
                    commit = blame_line.split()[0]

            todos.append({
                "file": file,
                "line": int(line_no),
                "content": content.strip(),
                "commit": commit,
                "author": author,
                "added_at": timestamp,
            })

        return todos

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
