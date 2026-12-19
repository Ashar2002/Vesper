"""User-directed document operations for the local Windows assistant."""

import csv
import ctypes
from io import StringIO
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile
from threading import Lock

import httpx

from ultron.core.paths import get_config_dir

_CREATE = re.compile(
    r"(?:please\s+|can you\s+)?(?:create|make|write)\s+(?:me\s+)?(?:a\s+|an\s+)?"
    r"(?:new\s+|empty\s+|blank\s+)?"
    r"(?P<kind>text file|word document|word file|excel spreadsheet|excel workbook|excel file|spreadsheet)"
    r"(?P<detail>.*)", re.I | re.S,
)
_OPEN = re.compile(r'(?:please +|can you +)?open (?:the file |file )?("[^"]+\.(?:txt|docx|xlsx)"|[^"]+\.(?:txt|docx|xlsx))[.!?]*', re.I)
_CLOSE = re.compile(r'(?:please +|can you +)?close (?:the file |file )?("[^"]+\.(?:docx|xlsx)"|[^"]+\.(?:docx|xlsx))[.!?]*', re.I)
_APPEND = re.compile(r'append +(.+) +to +(the file +)?("[^"]+\.(?:txt|docx)"|[^"]+\.(?:txt|docx))', re.I | re.S)
_CELL = re.compile(r'set +(?:cell +)?([A-Z]{1,3}[1-9][0-9]{0,6}) +in +("[^"]+\.xlsx"|[^"]+\.xlsx) +to +(.+)', re.I | re.S)

_TYPES = {".txt": "Notes", ".docx": "Documents", ".xlsx": "Spreadsheets"}
_WRITE_LOCK = Lock()


def _workspace() -> Path:
    return get_config_dir() / "Files"


def _safe_path(path: Path) -> Path:
    if not path.is_absolute() or not re.fullmatch(r"[A-Za-z]:", path.drive):
        raise ValueError("A fixed local drive is required.")
    if ":" in path.name or path.is_reserved():
        raise ValueError("Choose a regular Windows filename.")
    resolved = path.resolve()
    if ctypes.windll.kernel32.GetDriveTypeW(str(resolved.anchor)) != 3:
        raise ValueError("A fixed local drive is required.")
    synced = [Path(value).resolve() for env in ("OneDrive", "OneDriveCommercial", "OneDriveConsumer")
              if (value := os.environ.get(env))]
    if any(resolved.is_relative_to(root) for root in synced):
        raise ValueError("Choose a location outside OneDrive.")
    return resolved


def _resolve_existing(raw: str) -> Path:
    path = Path(raw.strip().strip('"'))
    if not path.is_absolute():
        if path.name != str(path):
            raise ValueError("Use a full path or a filename in the Ultron Files folder.")
        path = _workspace() / _TYPES[path.suffix.lower()] / path.name
    path = _safe_path(path)
    if path.suffix.lower() not in _TYPES or not path.is_file():
        raise ValueError(f"I couldn't find a supported file at {path}.")
    return path


def _write_file(ext: str, stream, title: str, content: str, has_title: bool) -> None:
    if ext == ".txt":
        stream.write(content.encode("utf-8"))
    elif ext == ".docx":
        from docx import Document

        document = Document()
        if has_title:
            document.add_heading(title, level=1)
        for paragraph in content.splitlines():
            document.add_paragraph(paragraph)
        document.save(stream)
    else:
        from openpyxl import Workbook

        workbook = Workbook()
        sheet = workbook.active
        if has_title:
            sheet.title = title[:31]
        for row in csv.reader(StringIO(content)):
            if len(row) > 100:
                raise ValueError("Use at most 100 spreadsheet columns.")
            sheet.append(row)
            for cell in sheet[sheet.max_row]:
                if cell.data_type == "f":
                    cell.data_type = "s"
        workbook.save(stream)


def _create(kind: str, detail: str) -> str:
    ext = ".docx" if kind.startswith("word") else ".txt" if kind == "text file" else ".xlsx"
    detail = detail.strip()
    fields = re.fullmatch(
        r"(?:(?P<intent>called|named|for|about)\s+(?P<title>.+?)(?=\s+(?:containing|with content:)\s+|$))?"
        r"(?:\s*(?:containing|with content:)\s+(?P<content>.+))?",
        detail, re.I | re.S,
    )
    if fields is None or len(detail) > 16000:
        return "Use a title after 'called' and put the requested text or CSV rows after 'containing'."
    raw_title = fields["title"] or ""
    title = re.sub(r"[^\w -]+", " ", raw_title.strip('" .?!')).strip()[:80]
    if raw_title.lower().endswith(ext):
        title = re.sub(r"[^\w -]+", " ", raw_title[:-len(ext)]).strip()[:80]
    content = fields["content"] or ""
    if not content and fields["intent"] and fields["intent"].lower() in {"for", "about"}:
        instruction = (
            "Write useful spreadsheet starter rows for this topic. Return only plain CSV with headers. "
            "Leave unknown real-world values blank."
            if ext == ".xlsx" else
            "Write a short useful draft for this topic. Return only the draft. "
            "Leave unknown facts as placeholders."
        )
        try:
            with httpx.Client(trust_env=False, timeout=45) as client:
                response = client.post("http://127.0.0.1:11434/api/chat", json={
                    "model": "qwen3.5:2b", "stream": False, "think": False,
                    "messages": [
                        {"role": "system", "content": instruction},
                        {"role": "user", "content": raw_title[:500]},
                    ],
                    "options": {"num_ctx": 2048, "num_predict": 400, "temperature": 0.3},
                })
                response.raise_for_status()
                content = response.json()["message"]["content"].strip()
        except (httpx.HTTPError, ValueError, KeyError, AttributeError):
            return "I couldn't generate the draft locally. No file was created."
        if not content:
            return "The local model returned an empty draft. No file was created."
    if not title and content:
        title = " ".join(re.findall(r"[\w-]+", content)[:5])[:80]
    base = title or {".txt": "Notes", ".docx": "Document", ".xlsx": "Workbook"}[ext]
    folder = _safe_path(_workspace() / _TYPES[ext])
    folder.mkdir(parents=True, exist_ok=True)
    with _WRITE_LOCK:
        for suffix in range(1, 1000):
            name = base if suffix == 1 else f"{base} ({suffix})"
            path = _safe_path(folder / f"{name}{ext}")
            try:
                stream = path.open("xb")
            except FileExistsError:
                continue
            try:
                with stream:
                    _write_file(ext, stream, base, content, bool(title))
            except Exception:
                path.unlink(missing_ok=True)
                raise
            return f"I created {path}."
    return "I couldn't find an unused filename for that document."


def _close_office(path: Path) -> str:
    script = r"""
$inputData = [Console]::In.ReadToEnd() | ConvertFrom-Json
try {
    if ($inputData.ext -eq '.docx') {
        $app = [Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')
        $files = $app.Documents
    } else {
        $app = [Runtime.InteropServices.Marshal]::GetActiveObject('Excel.Application')
        $files = $app.Workbooks
    }
    foreach ($file in $files) {
        if ($file.FullName -ine $inputData.path) { continue }
        if (!$file.Saved) { 'unsaved'; exit }
        if ($inputData.ext -eq '.docx') { $file.Close(0) }
        else { $file.Close($false) }
        'closed'
        exit
    }
    'missing'
} catch { 'missing' }
"""
    powershell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run(
        [str(powershell), "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", script],
        input=json.dumps({"path": str(path), "ext": path.suffix.lower()}, ensure_ascii=True),
        text=True, capture_output=True, check=True, timeout=15, creationflags=subprocess.CREATE_NO_WINDOW,
    ).stdout.strip()
    if result == "closed":
        return f"I closed {path.name}."
    if result == "unsaved":
        return f"{path.name} has unsaved edits. Save them before closing it."
    return f"I couldn't find an open Office window for {path.name}."


def _edit(path: Path, *, text: str, cell: str | None = None) -> str:
    if not path.is_relative_to(_workspace().resolve()):
        return "I can open that file. To edit it with this command, use a copy under Ultron Files."
    if len(text) > 16000:
        return "Use at most 16,000 characters in one edit."
    with _WRITE_LOCK:
        original = path.stat()
        with NamedTemporaryFile(dir=path.parent, suffix=path.suffix, delete=False) as handle:
            temporary = Path(handle.name)
        try:
            if cell is not None:
                from openpyxl import load_workbook

                workbook = load_workbook(path, keep_links=False)
                target = workbook.active[cell.upper()]
                try:
                    target.value = int(text)
                except ValueError:
                    try:
                        number = float(text)
                        target.value = number if abs(number) < float("inf") else text
                    except ValueError:
                        target.value = text
                if target.data_type == "f":
                    target.data_type = "s"
                workbook.save(temporary)
            elif path.suffix.lower() == ".docx":
                from docx import Document

                document = Document(path)
                document.add_paragraph(text)
                document.save(temporary)
            else:
                with temporary.open("wb") as output:
                    with path.open("rb") as source:
                        from shutil import copyfileobj

                        copyfileobj(source, output)
                    output.write(("\n" if original.st_size else "").encode("utf-8"))
                    output.write(text.encode("utf-8"))
            current = path.stat()
            if (current.st_mtime_ns, current.st_size) != (original.st_mtime_ns, original.st_size):
                return "The file changed while I was editing it. I kept the newer version."
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    if cell is None:
        return f"I appended the text to {path.name}."
    return f"I updated cell {cell.upper()} on the active sheet in {path.name}."


def run(text: str, open_office) -> str | None:
    try:
        if match := _CREATE.fullmatch(text):
            return _create(match["kind"].lower(), match["detail"])
        if match := _OPEN.fullmatch(text):
            path = _resolve_existing(match[1])
            if path.suffix.lower() == ".txt":
                notepad = Path(os.environ["SystemRoot"]) / "System32/notepad.exe"
                subprocess.Popen([str(notepad), str(path)], cwd=path.parent)
                return f"I sent {path.name} to Notepad."
            return open_office("word" if path.suffix.lower() == ".docx" else "excel", path)
        if match := _CLOSE.fullmatch(text):
            return _close_office(_resolve_existing(match[1]))
        if match := _APPEND.fullmatch(text):
            return _edit(_resolve_existing(match[3]), text=match[1])
        if match := _CELL.fullmatch(text):
            return _edit(_resolve_existing(match[2]), text=match[3], cell=match[1])
    except ValueError as exc:
        return str(exc)
    return None
