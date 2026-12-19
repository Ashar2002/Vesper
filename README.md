<div align="center">
  <img src="frontend/public/vesper.png" alt="" width="88">
  <h1>Vesper</h1>
</div>

Vesper is a local voice assistant for Windows. Speak or type in the voice workspace, follow the live transcript, and hear the reply as it is generated. You can choose the assistant's name, accent color, and offline voice.

## Get started

Follow the [step-by-step Windows setup guide](docs/getting-started/local-windows.md). It covers cloning, installing tools and models, launching Vesper, and troubleshooting. For a coding agent, copy the [one-prompt setup instructions](docs/getting-started/agent-setup.md).

## Using Vesper

| What you want to do | Where to go |
| --- | --- |
| Ask a question | Open Voice Mode and type in the command box. |
| Speak | Select the microphone button and allow microphone access in Edge if prompted. |
| Change the voice | Open Voice Mode → Settings → Offline voice, then preview Bryony or Delia. |
| Change the name or color | Open Voice Mode → Settings → Appearance and save your choices. |
| Exit | Close the dedicated workspace window or select Quit from the tray menu. |
| Check local inference | Run `ollama list` and check `http://localhost:11434/api/tags`. |

## Tech stack

| Component | Technology | Role |
| --- | --- | --- |
| Desktop workspace | React, TypeScript, Vite, Microsoft Edge app window | Interface and live transcript |
| Local service | Python, FastAPI, Uvicorn | Local HTTP API and action coordination |
| Language model | [Ollama](https://ollama.com/), [Qwen 3.5 2B](https://ollama.com/library/qwen3.5:2b) | Generates answers on your computer |
| Speech to text | [faster-whisper](https://github.com/SYSTRAN/faster-whisper), [Whisper](https://github.com/openai/whisper) | Transcribes microphone audio locally |
| Text to speech | [Gradium Phonon](https://huggingface.co/gradium/phonon-31m-en), `ptts` | Synthesizes Bryony and Delia locally |
| Windows integration | Python, pystray, Tkinter, sounddevice | Tray, floating widget, and desktop audio |
| Documents | python-docx, openpyxl | Supported Word and Excel file operations |

## How it works

- Whisper transcribes speech locally.
- Ollama answers general questions. Supported Windows actions, such as opening Word or Excel, use the local command handler.
- Phonon synthesizes replies as the text streams in. The voice workspace displays the transcript and reacts to listening, thinking, and speaking.
- The Windows launcher runs the local service and opens the React workspace in a dedicated Edge window.

## Source and credits

Vesper modifies and extends an existing open-source assistant. See [NOTICE](NOTICE) for upstream and third-party attribution, [LICENSE](LICENSE) for Apache-2.0 terms, and [LOCAL_CHANGES.md](LOCAL_CHANGES.md) for Vesper's changes and local verification.
