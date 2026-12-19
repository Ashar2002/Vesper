"""Optional offline voices shared between the desktop orb and the browser HUD."""

import atexit
from base64 import b64decode
import json
import logging
from pathlib import Path
from queue import Empty, Queue
import subprocess
from tempfile import NamedTemporaryFile
from threading import Lock, Thread

from ultron.core.paths import get_config_dir


VOICES = {
    "bryony": "Bryony",
    "delia": "Delia",
}
_LOCK = Lock()
_LOG = logging.getLogger(__name__)


class _PhononWorker:
    """Keep one model loaded and bound how long callers wait for a reply."""

    def __init__(self, folder: Path):
        self.folder = folder
        self.process = subprocess.Popen(
            [str(folder / ".venv/Scripts/python.exe"), str(Path(__file__).with_name("phonon_worker.py"))],
            cwd=folder, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        self.requests: Queue[bytes | None] = Queue()
        self.replies: Queue[bytes | None] = Queue()
        Thread(target=self._exchange, name="phonon-pipe", daemon=True).start()

    def _exchange(self) -> None:
        assert self.process.stdin is not None and self.process.stdout is not None
        try:
            with self.process.stdin as source, self.process.stdout as output:
                while (request := self.requests.get()) is not None:
                    source.write(request)
                    source.flush()
                    reply = output.readline()
                    if not reply:
                        break
                    self.replies.put(reply)
        except OSError:
            pass
        finally:
            self.replies.put(None)

    def synthesize(self, text: str, voice_id: str, rate: float) -> bytes:
        request = {"text": text, "voice": voice_id, "rate": rate}
        self.requests.put(json.dumps(request).encode("utf-8") + b"\n")
        reply = self.replies.get(timeout=45)
        if reply is None:
            raise OSError("The Phonon worker stopped.")
        return b64decode(reply, validate=False)

    def close(self) -> None:
        self.requests.put(None)
        if self.process.poll() is None:
            self.process.kill()
        self.process.wait()


_worker: _PhononWorker | None = None


@atexit.register
def _close_worker() -> None:
    if _worker is not None:
        _worker.close()


def available(voice_id: str) -> bool:
    if voice_id not in VOICES:
        return False
    folder = get_config_dir() / "phonon"
    return all((folder / file).is_file() for file in (
        ".venv/Scripts/python.exe", "model/config.json", "model/tokenizer.json",
        "model/model.q8.gguf", f"voices/{voice_id}.safetensors",
    ))


def selected_voice() -> str:
    try:
        voice_id = (get_config_dir() / "local-voice.txt").read_text(encoding="utf-8").strip()
    except OSError:
        voice_id = ""
    if available(voice_id):
        return voice_id
    return next((voice for voice in VOICES if available(voice)), "")


def save_voice(voice_id: str) -> None:
    if not available(voice_id):
        raise ValueError("This voice is not installed.")
    path = get_config_dir() / "local-voice.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
        file.write(voice_id + "\n")
        temporary = Path(file.name)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def synthesize(text: str, voice_id: str, rate: float = 1.0) -> bytes:
    global _worker
    if not available(voice_id):
        raise ValueError("This voice is not installed.")
    folder = get_config_dir() / "phonon"
    with _LOCK:
        try:
            if _worker is None or _worker.folder != folder or _worker.process.poll() is not None:
                _close_worker()
                _worker = _PhononWorker(folder)
            audio = _worker.synthesize(text, voice_id, rate)
        except (OSError, Empty) as exc:
            _close_worker()
            _worker = None
            raise ValueError("Phonon couldn't generate speech.") from exc
    if not audio.startswith(b"RIFF"):
        raise ValueError("Phonon returned no playable speech.")
    return audio


def warm_selected() -> None:
    voice_id = selected_voice()
    if voice_id:
        try:
            synthesize("Ready.", voice_id)
        except (OSError, ValueError):
            _LOG.warning("The selected offline voice could not be warmed.", exc_info=True)
