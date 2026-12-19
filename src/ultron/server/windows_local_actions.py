"""Explicit local desktop commands. Model output never reaches these handlers."""

import ctypes
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from threading import Lock
import winreg

_OFFICE = {"word": "WINWORD.EXE", "excel": "EXCEL.EXE"}
_PICKER = Lock()
_OPEN = re.compile(r"(?:please +|can you +)?(?:open|launch|start) +(?:microsoft +)?(word|excel)[.!?]*", re.I)
_CREATE = re.compile(r"(?:please +|can you +)?create (?:a |an )?(?:blank |empty )?text file (?:in a folder i choose|using the file picker)[.!?]*", re.I)
_ERRORS = re.compile(r"(?:please +|can you +)?(?:read|show|check|list) +(?:me +)?(?:the +)?(?:recent +)?windows (?:errors|error logs)[.!?]*", re.I)


def _open_office(app: str, document: Path | None = None) -> str:
    executable = _OFFICE[app]
    entry = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{executable}"
    roots = [
        Path(value).resolve()
        for key in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432")
        if (value := os.environ.get(key))
    ]
    for view in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, entry, 0, winreg.KEY_READ | view) as key:
                path = Path(winreg.QueryValueEx(key, "")[0]).resolve(strict=True)
            if path.name.upper() != executable or not any(
                path.is_relative_to(root / "Microsoft Office") for root in roots
            ):
                continue
            arguments = [str(path)]
            if document is not None:
                arguments.append(str(document))
            subprocess.Popen(arguments, cwd=path.parent)
        except OSError:
            continue
        if document is not None:
            return f"I sent {document.name} to Microsoft {app.title()}."
        return f"I started Microsoft {app.title()}."
    return f"I couldn't start Microsoft {app.title()} from its installed Office location."


def _create_text_file() -> str:
    import tkinter as tk
    from tkinter import filedialog

    if not _PICKER.acquire(blocking=False):
        return "A file chooser is already open."
    try:
        root = tk.Tk()
        try:
            root.withdraw()
            root.attributes("-topmost", True)
            choice = filedialog.asksaveasfilename(
                parent=root,
                title="Choose where to create an empty text file",
                initialfile="notes.txt",
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt")],
                confirmoverwrite=False,
            )
        finally:
            root.destroy()
        if not choice:
            return "File creation was canceled."
        path = Path(choice)
        if path.suffix.lower() != ".txt" or ":" in path.name or path.is_reserved():
            return "Choose a regular file name ending in .txt."
        directory = path.parent.resolve(strict=True)
        if ctypes.windll.kernel32.GetDriveTypeW(str(directory.anchor)) != 3:
            return "Choose a folder on a fixed local drive."
        synced = [
            Path(value).resolve()
            for key in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial")
            if (value := os.environ.get(key))
        ]
        if any(directory.is_relative_to(folder) for folder in synced):
            return "Choose a folder outside OneDrive to keep the file local."
        target = directory / path.name
        try:
            with target.open("x", encoding="utf-8"):
                pass
        except FileExistsError:
            return "That file already exists. Choose a different name."
        return f"I created an empty text file at {target}."
    finally:
        _PICKER.release()


def _windows_errors() -> str:
    script = r"""
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
try {
    $events = @(Get-WinEvent -FilterHashtable @{
        LogName = 'System','Application'; Level = 1,2;
        StartTime = (Get-Date).AddHours(-24)
    } -MaxEvents 5 -ErrorAction Stop)
} catch {
    if ($_.FullyQualifiedErrorId -notlike 'NoMatchingEventsFound*') { exit 1 }
    $events = @()
}
$rows = @($events | ForEach-Object {
    $message = (([string]$_.Message -split '\r?\n' | Where-Object { $_.Trim() } | Select-Object -First 1) -join '').Trim()
    [PSCustomObject]@{
        log = $_.LogName; provider = $_.ProviderName; id = $_.Id
        time = $_.TimeCreated.ToString('yyyy-MM-dd HH:mm')
        summary = $message.Substring(0, [Math]::Min(160, $message.Length))
    }
})
ConvertTo-Json -InputObject $rows -Compress
"""
    executable = Path(os.environ["SystemRoot"]) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    result = subprocess.run(
        [str(executable), "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", script],
        capture_output=True, check=True, timeout=15, encoding="utf-8",
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    events = json.loads(result.stdout)
    if not events:
        return "I found no System or Application errors in the past 24 hours."
    summaries = [
        f"{event['time']}, {event['log']}, {event['provider']}, event {event['id']}: {event['summary']}"
        for event in events
    ]
    return "Here are the latest Windows errors from the past 24 hours.\n" + "\n".join(summaries)


def run_command(text: str) -> str | None:
    """Dispatch only an explicit matching command from a local app request."""
    if sys.platform != "win32":
        return None
    command = " ".join(text.split())
    try:
        if command.casefold().rstrip(".!?") in {"whatsapp away mode status", "start whatsapp away mode", "stop whatsapp away mode"}:
            return "WhatsApp Away Mode is off. Your preferences are saved, but this WhatsApp installation has no verified local chat connection."
        if match := _OPEN.fullmatch(command):
            return _open_office(match[1].lower())
        if _CREATE.fullmatch(command):
            return _create_text_file()
        if _ERRORS.fullmatch(command):
            return _windows_errors()
        from ultron.server.local_files import run

        return run(text.strip(), _open_office)
    except (OSError, ValueError, subprocess.SubprocessError):
        return "I couldn't complete that Windows action. No system settings were changed."
    return None
