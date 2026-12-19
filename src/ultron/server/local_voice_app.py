from contextlib import asynccontextmanager
from dataclasses import asdict
import json
import os
from uuid import uuid4
from functools import lru_cache
from threading import Thread

from fastapi import FastAPI, HTTPException, Request, UploadFile
from fastapi.responses import Response, StreamingResponse
from faster_whisper import WhisperModel
from pydantic import BaseModel, Field

from ultron.core.appearance import Appearance, load_appearance, save_appearance
from ultron.core import local_speech

from ultron.server.ultron_brain import _check, _ReplyRequest, reply_events, ultron_router

if os.environ.get("ULTRON_LOCAL_CHAT") != "1":
    raise RuntimeError("This service requires ULTRON_LOCAL_CHAT=1")

@asynccontextmanager
async def lifespan(_app: FastAPI):
    Thread(target=local_speech.warm_selected, name="warm-offline-voice", daemon=True).start()
    yield


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
allowed_paths = {
    "/v1/ultron/reply",
    "/v1/ultron/reply/stream",
    "/v1/ultron/events",
    "/v1/ultron/stats",
    "/v1/ultron/voice",
    "/v1/ultron/voice/check",
    "/v1/ultron/history",
    "/v1/ultron/presence",
}
for route in ultron_router.routes:
    if route.path in allowed_paths:
        app.router.routes.append(route)


@app.get("/health")
def health():
    return {"status": "ok", "mode": "local-voice"}


@app.get("/v1/speech/health")
def speech_health():
    return {"available": True}


@lru_cache(maxsize=1)
def whisper():
    return WhisperModel("base.en", device="cpu", compute_type="int8", local_files_only=True)


@app.post("/v1/speech/transcribe")
def transcribe(request: Request, file: UploadFile):
    _check(request)
    if file.size is None or file.size > 5 * 1024 * 1024:
        raise HTTPException(413, "Recording exceeds 5 MB")
    name = load_appearance().name
    segments, _ = whisper().transcribe(
        file.file, language="en", vad_filter=True, hotwords=name if name != "Ultron" else None
    )
    return {"text": " ".join(segment.text.strip() for segment in segments)}


@app.get("/v1/models")
def models(request: Request):
    _check(request)
    return {"object": "list", "data": [{"id": "qwen3.5:2b", "object": "model", "owned_by": "ollama"}]}


@app.post("/v1/chat/completions")
def chat(body: _ReplyRequest, request: Request):
    _check(request, json_body=True)
    chat_id = f"chatcmpl-{uuid4().hex}"

    def frames():
        for text in reply_events(chat_id, body.messages):
            if isinstance(text, str):
                data = {"id": chat_id, "model": "qwen3.5:2b",
                        "choices": [{"index": 0, "delta": {"content": text}, "finish_reason": None}]}
                yield f"data: {json.dumps(data)}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(frames(), media_type="text/event-stream")


class AppearanceRequest(BaseModel):
    name: str = Field(max_length=64)
    color: str = Field(max_length=7)


@app.get("/v1/ultron/appearance")
def appearance(request: Request):
    _check(request)
    return asdict(load_appearance())


@app.put("/v1/ultron/appearance")
def update_appearance(body: AppearanceRequest, request: Request):
    _check(request, json_body=True)
    try:
        preferences = Appearance(body.name, body.color)
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
    save_appearance(preferences)
    return asdict(preferences)

class VoiceSelection(BaseModel):
    voice_id: str = Field(max_length=64)


class LocalSpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    voice_id: str | None = Field(default=None, max_length=64)
    rate: float = Field(default=1, ge=0.7, le=1.5)


@app.get("/v1/ultron/local-voices")
def local_voices(request: Request):
    _check(request)
    return {
        "selected": local_speech.selected_voice(),
        "voices": [
            {
                "id": voice_id, "label": label,
                "installed": local_speech.available(voice_id),
                "engine": "phonon",
            }
            for voice_id, label in local_speech.VOICES.items()
        ],
    }


@app.put("/v1/ultron/local-voices")
def select_local_voice(body: VoiceSelection, request: Request):
    _check(request, json_body=True)
    try:
        local_speech.save_voice(body.voice_id)
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
    return {"selected": body.voice_id}


@app.post("/v1/ultron/local-voices/speech")
def speak_local_voice(body: LocalSpeechRequest, request: Request):
    _check(request, json_body=True)
    try:
        audio = local_speech.synthesize(
            body.text, body.voice_id if body.voice_id is not None else local_speech.selected_voice(), body.rate
        )
    except ValueError as exc:
        raise HTTPException(422, detail=str(exc)) from exc
    return Response(audio, media_type="audio/wav", headers={"Cache-Control": "no-store"})
