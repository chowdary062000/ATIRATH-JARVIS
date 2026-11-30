"""Permission-limited Windows computer tools for ATIRATH JARVIS Phase 2."""
import platform, subprocess, webbrowser
from pathlib import Path
from urllib.parse import urlparse
from config import WORKSPACE_DIR

APP_ALLOWLIST = {
    "notepad": ["notepad.exe"], "calculator": ["calc.exe"],
    "file explorer": ["explorer.exe"], "paint": ["mspaint.exe"],
    "task manager": ["taskmgr.exe"], "vs code": ["code"],
}
TEXT_EXTENSIONS = {".txt", ".md", ".csv", ".json", ".log", ".py", ".js", ".jsx", ".css", ".html", ".xml", ".yaml", ".yml"}
MAX_READ_BYTES = 1_000_000

def workspace_root():
    root = Path(WORKSPACE_DIR).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root

def _inside_workspace(relative_path):
    if not relative_path or Path(relative_path).is_absolute():
        raise ValueError("Use a relative path inside the approved JARVIS workspace.")
    root = workspace_root()
    candidate = (root / relative_path).resolve()
    try: candidate.relative_to(root)
    except ValueError: raise ValueError("Access denied: path is outside the approved JARVIS workspace.")
    return candidate

def launch_app(name):
    if platform.system() != "Windows": return "Desktop application launching is available on Windows only."
    key = name.strip().lower(); command = APP_ALLOWLIST.get(key)
    if not command: return "Application is not allowlisted. Available: " + ", ".join(APP_ALLOWLIST)
    try:
        subprocess.Popen(command, shell=False)
        return f"Started {key}."
    except FileNotFoundError: return f"{key} was not found. Check installation and PATH."
    except Exception as exc: return f"Could not start {key}: {exc}"

def open_website(url):
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc or any(c in url for c in ("\r", "\n", "\0")):
        return "Please provide a complete http:// or https:// website address."
    webbrowser.open(url, new=2)
    return f"Requested the default browser to open {url}."

def search_workspace(query, limit=30):
    q = query.strip().lower()
    if not q: raise ValueError("Enter a filename or part of a filename to search for.")
    found=[]
    for path in workspace_root().rglob("*"):
        if len(found) >= max(1, min(limit, 100)): break
        if path.is_file() and q in path.name.lower():
            try: found.append({"path": str(path.relative_to(workspace_root())), "size_bytes": path.stat().st_size})
            except OSError: pass
    return found

def read_workspace_file(relative_path):
    path = _inside_workspace(relative_path)
    if not path.is_file(): raise ValueError("File not found in approved JARVIS workspace.")
    if path.stat().st_size > MAX_READ_BYTES: raise ValueError("File exceeds the 1 MB reading limit.")
    ext=path.suffix.lower()
    if ext in TEXT_EXTENSIONS: return path.read_text(encoding="utf-8", errors="replace")[:30000]
    if ext == ".pdf":
        from pypdf import PdfReader
        return "\n".join((p.extract_text() or "") for p in PdfReader(str(path)).pages[:30])[:30000]
    if ext == ".docx":
        from docx import Document
        return "\n".join(p.text for p in Document(str(path)).paragraphs)[:30000]
    if ext == ".xlsx":
        from openpyxl import load_workbook
        wb=load_workbook(path, read_only=True, data_only=True); out=[]
        for ws in wb.worksheets[:8]:
            out.append(f"[Sheet: {ws.title}]")
            for row in ws.iter_rows(min_row=1, max_row=100, values_only=True):
                vals=[str(v) if v is not None else "" for v in row[:20]]
                if any(vals): out.append(" | ".join(vals))
        wb.close(); return "\n".join(out)[:30000]
    raise ValueError("Supported: TXT, MD, CSV, JSON, LOG, source code, PDF, DOCX and XLSX.")

def create_note(filename, content):
    name=Path(filename).name
    if not name or name in (".", ".."): raise ValueError("Provide a valid filename.")
    if not name.lower().endswith(".txt"): name += ".txt"
    path=_inside_workspace("Notes/"+name); path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists(): raise FileExistsError("That note already exists; existing files are never overwritten.")
    path.write_text(content[:20000], encoding="utf-8")
    return f"Created note: {path.relative_to(workspace_root())}"

def type_into_active_window(text, confirmed):
    if not confirmed: return "Confirmation required before typing."
    if platform.system() != "Windows": return "Desktop typing is available on Windows only."
    if not text.strip() or len(text)>1500: return "Text must contain 1–1500 characters."
    import pyautogui
    pyautogui.write(text, interval=0.015)
    return "Typed approved text into the currently focused window. Verify the destination." 
