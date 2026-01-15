import subprocess
import tempfile
import shutil
from datetime import datetime

TODO_REGEX = "@?todo:"

def scan_repo_for_todos(repo_url: str):
    tmpdir = tempfile.mkdtemp(prefix="repo-scan-")

    try:
        # 1️⃣ Shallow clone
        subprocess.run(
            [
                "git", "clone",
                "--depth", "1",
                "--filter=blob:none",
                repo_url,
                tmpdir,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        # 2️⃣ Fast TODO scan
        result = subprocess.run(
            [
                "git", "grep",
                "-n",        # line numbers
                "-i",        # case-insensitive
                "-E",        # extended regex
                TODO_REGEX,
            ],
            cwd=tmpdir,
            capture_output=True,
            text=True,
        )

        todos = []
        for line in result.stdout.splitlines():
            file, line_no, content = line.split(":", 2)
            todos.append({
                "file": file,
                "line": int(line_no),
                "content": content.strip(),
            })

        return todos

    finally:
        # 3️⃣ Clean up
        shutil.rmtree(tmpdir, ignore_errors=True)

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
#
# todos = scan_repo_for_todos_with_age(
#     "https://github.com/facebook/react.git"
# )
#
# for todo in todos:
#     print(todo)