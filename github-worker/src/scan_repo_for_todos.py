import subprocess
import tempfile
import shutil

from src.entity.todo_entity import TodoEntity

TODO_REGEX = r'^\s*(//|#|/\*|\*|--)\s*@?todo:'

def scan_repo_for_todos(repo_url: str, repo_id: int):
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
            todos.append(TodoEntity(
                file=file,
                line=int(line_no),
                content=content.strip(),
                repo_id=repo_id,
            ))

        return todos

    finally:
        # 3️⃣ Clean up
        shutil.rmtree(tmpdir, ignore_errors=True)
