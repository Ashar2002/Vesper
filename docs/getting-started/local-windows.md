# Local Windows edition

The local Windows launcher starts the HUD and speech loop with local inference, speech, and document actions. The upstream project name and credits remain in the source and HUD attribution.

## Set up a new checkout

Install Git, a compatible Python 3.12 interpreter, uv, Node.js, npm matching the frontend package manifest, and Ollama. Run these commands from the checkout in PowerShell.

```powershell
uv sync --locked --python 3.12 --no-dev --extra desktop --extra ultron-desktop
uv pip install --python .venv/Scripts/python.exe -r deploy/windows/local-office-requirements.txt -r deploy/windows/local-speech-requirements.txt
npm.cmd --prefix frontend ci --ignore-scripts
ollama pull qwen3.5:2b
$env:HF_HOME = Join-Path $env:LOCALAPPDATA 'OpenUltron/data/huggingface'
$env:HF_HUB_DISABLE_TELEMETRY = '1'
.venv/Scripts/python.exe -c "from faster_whisper import WhisperModel; WhisperModel('tiny.en', device='cpu', compute_type='int8'); WhisperModel('base.en', device='cpu', compute_type='int8')"
```

Start `Start Local Assistant.cmd`. The first setup downloads dependencies and models. The launcher runs inference through the existing loopback Ollama installation. The launcher also accepts an existing, separate data directory through `ULTRON_LOCAL_DATA_DIR`. Keep it outside your checkout.

## Personalize the assistant

Open **Voice Mode → Settings → Appearance**. Enter a name, choose an accent, then select **Save appearance**. The HUD and the floating Windows orb use the same appearance. On the desktop, say “Hey” followed by the selected name. “Hey Ultron” also works. Open the launcher again to focus the existing HUD.

The name and accent are saved to `appearance.json` under the local data directory. **Use defaults** fills the original name and color, and **Save appearance** applies them. Personal settings, chats, contacts, and model caches are stored outside Git.

## Install Bryony and Delia

Vesper uses the Phonon 31m English q8 model and offers Bryony and Delia in **Voice Mode → Settings → Offline voice**. The HUD and the floating desktop assistant share this selection. An earlier voice preference defaults to Bryony after installation.

Under the local data directory, create a Phonon runtime with `uv venv --python 3.12 phonon/.venv` and install `ptts==0.10.0` in that environment. Place `config.json`, `tokenizer.json`, `model.q8.gguf`, and `default-voice.safetensors` from the [Phonon model repository](https://huggingface.co/gradium/phonon-31m-en) in `phonon/model`.

Save the Bryony file `gfP44RlHwr2kEwk7.safetensors` as `phonon/voices/bryony.safetensors` and the Delia file `nGzMHMPAWGaJFHOo.safetensors` as `phonon/voices/delia.safetensors`. Both are in the [Gradium voice catalog](https://huggingface.co/gradium/phonon-voices). Restart Vesper, open the voice picker, and use **Preview voice**.

Synthesis uses the local model and embeddings after setup. Keep the environment, model, and voice files outside Git. Earlier Piper and Kokoro assets can remain on disk for rollback.

## Source changes and rollback

Record changes and Windows verification in [the local change log](../../LOCAL_CHANGES.md). Keep runtime data outside Git when publishing a fork. Save a commit before each new change so you can revert it independently.
