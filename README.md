<div align="center">
  <img src="frontend/public/vesper.png" alt="" width="88">
  <h1>Vesper</h1>
</div>

Vesper is a local voice assistant for Windows. Speak or type in the voice workspace, follow the live transcript, and hear the reply as it is generated. You can choose the assistant's name, accent color, and offline voice.

## Get started

Follow the [local Windows setup guide](docs/getting-started/local-windows.md), then run [Start Local Assistant.cmd](<Start Local Assistant.cmd>). Open Voice Mode to choose Bryony or Delia and preview the voice. Use the microphone button in the workspace, or enable the desktop microphone to use your configured wake phrase.

## How it works

- Whisper transcribes speech locally.
- Ollama answers general questions. Supported Windows actions, such as opening Word or Excel, use the local command handler.
- Phonon synthesizes replies as the text streams in. The voice workspace displays the transcript and reacts to listening, thinking, and speaking.
- The Windows launcher runs the local service and opens the React workspace in a dedicated Edge window.

## Source and credits

Vesper modifies and extends an existing open-source assistant. See [NOTICE](NOTICE) for upstream and third-party attribution, [LICENSE](LICENSE) for Apache-2.0 terms, and [LOCAL_CHANGES.md](LOCAL_CHANGES.md) for Vesper's changes and local verification.
