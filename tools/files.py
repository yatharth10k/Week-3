import os

WORKSPACE_ROOT = os.path.abspath(os.environ.get("WORKSPACE_ROOT", "."))
MAX_ITERATIONS = 10
MAX_READ_CHARS = 12_000

def resolve_path(path: str) -> str:
    return os.path.abspath(os.path.join(WORKSPACE_ROOT, path))


def read_file(path: str, start_line: int = 1, read_lines: int = 200) -> dict:
    real_path = resolve_path(path)

    if not os.path.exists(real_path):
        return {"error": f"File not found: {path}"}
    with open(resolve_path(path), 'r', encoding="utf-8") as f:
        lines=f.readlines()
    start_idx=start_line-1
    sel=lines[start_idx: start_idx+read_lines]
    content="".join(sel)
    return {"content":content}


def write_file(path: str, content: str) -> dict:
    real_path=resolve_path(path)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, 'w', encoding="utf-8") as f:
        f.write(content)
    return {"success": True, "path":path}
        


def edit_file(
    path: str,
    operation: str,
    start_line: int,
    end_line: int | None = None,
    content: str | None = None,
) -> dict:
    real_path = resolve_path(path)

    if not os.path.exists(real_path):
        return {"error": f"File not found: {path}"}
    start_idx=start_line-1
    end_idx=end_line if end_line else start_line
    with open(resolve_path(path), 'r', encoding="utf-8") as f:
        files=f.readlines()
    if operation=="replace":
        files[start_idx:end_idx]=[content+"\n"]
    elif operation=="delete":
        files[start_idx:end_idx]=[]
    elif operation=="append":
        files.append(content + "\n")
    with open(resolve_path(path), 'w') as f:
        f.writelines(files)
        return {"success":True}
    


def list_files(path: str = ".", pattern: str = "*") -> dict:
    real_path=resolve_path(path)
    if not os.path.isdir(real_path):
        return {"error": f"Directory not found: {path}"}
    files=os.listdir(resolve_path(path))
    return {"files":files}
