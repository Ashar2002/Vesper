# Run Vesper on Windows

This guide starts from a fresh checkout. Use Windows 10 or 11 and PowerShell. Model downloads need internet and several GB of free disk space. After setup, the local launcher uses the downloaded models. Keep personal data outside the repository.

## 1. Install the tools

Open **Start**, type **PowerShell**, and open it. Install the following tools if you do not already have them. The commands use Windows Package Manager.

```powershell
winget install --id Git.Git -e
winget install --id astral-sh.uv -e
winget install --id OpenJS.NodeJS.LTS -e
winget install --id Ollama.Ollama -e
```

Close PowerShell and open it again so it sees the new commands. Check each tool.

```powershell
git --version
uv --version
node --version
npm.cmd --version
ollama --version
```

Vesper uses Python 3.12 and Node 22.22 or newer. uv can install Python for the project. If a command is missing, finish its installer and reopen PowerShell. Official installers are available from [Git](https://git-scm.com/download/win), [uv](https://docs.astral.sh/uv/getting-started/installation/), [Node.js](https://nodejs.org/), and [Ollama](https://ollama.com/download/windows).

## 2. Download the project

Choose a folder where you keep projects. The example uses your home folder.

```powershell
cd $HOME
git clone --branch development https://github.com/Ashar2002/Vesper.git
cd Vesper
```

If you already cloned it, open PowerShell in that folder instead. If the repository is private, sign in to GitHub with an account that has access.

## 3. Install the app dependencies

Run these commands from the Vesper folder. Wait for each command to finish.

```powershell
uv python install 3.12
uv sync --locked --python 3.12 --no-dev --extra desktop --extra ultron-desktop
uv pip install --python .venv/Scripts/python.exe -r deploy/windows/local-office-requirements.txt -r deploy/windows/local-speech-requirements.txt
npx.cmd --yes npm@11.19.0 --prefix frontend ci --ignore-scripts
```

The npm command uses the required npm version for this installation. The Python environment and frontend packages live in the checkout.

## 4. Download the language model

Open Ollama from the Start menu if it is not already running. Then run

```powershell
ollama pull qwen3.5:2b
ollama list
Invoke-RestMethod http://localhost:11434/api/tags
```

The list should include `qwen3.5:2b`. The URL is Ollama's local API. If it does not respond, open Ollama and retry.

## 5. Download speech models and voices

These commands download Whisper for speech recognition and create a separate Phonon environment for speech output. They can take several minutes.

```powershell
$data = Join-Path $env:LOCALAPPDATA 'OpenUltron/data'
$env:HF_HOME = Join-Path $data 'huggingface'
$env:HF_HUB_DISABLE_TELEMETRY = '1'
.venv/Scripts/python.exe -c "from faster_whisper import WhisperModel; WhisperModel('tiny.en', device='cpu', compute_type='int8'); WhisperModel('base.en', device='cpu', compute_type='int8')"
uv venv --python 3.12 "$data/phonon/.venv"
uv pip install --python "$data/phonon/.venv/Scripts/python.exe" ptts==0.10.0
.venv/Scripts/python.exe scripts/download-local-voices.py
```

The download script saves the [Phonon model](https://huggingface.co/gradium/phonon-31m-en) and [Bryony and Delia voice files](https://huggingface.co/gradium/phonon-voices) under the local data directory. It skips existing files. Keep the default directory for the commands above. For a custom directory, use the script's `--data-dir` option and set `ULTRON_LOCAL_DATA_DIR` for the launcher and `HF_HOME` to its `huggingface` subfolder.

## 6. Start and use Vesper

```powershell
& '.\Start Local Assistant.cmd'
```

The launcher opens the dedicated workspace at `http://localhost:18404/ultron?app=1`. The local API is at `http://127.0.0.1:18403`. Use the launcher to start the desktop session. A regular browser tab alone does not start the desktop app.

1. Select **Voice Mode** and type a question to test text first.
2. Open **Settings → Offline voice** and preview Bryony or Delia.
3. Select the microphone button to speak. Allow microphone access in Edge when asked.
4. To stop, close the dedicated workspace window or right-click the Vesper tray icon and choose **Quit Vesper**. The desktop session stops after the workspace heartbeat expires, normally within about 15 seconds. The floating widget and tray icon should disappear.
5. Start again with the same launcher. Closing the window ends the session. The tray menu also has options for the floating widget and desktop microphone.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| Ollama connection failed | Open Ollama, run `ollama list`, and check the local API URL in step 4. |
| Voice is missing | Repeat step 5 and check the files under `$data/phonon`. Restart Vesper. |
| Microphone does not work | Check Windows microphone privacy settings and Edge's site permission. Test the microphone in Windows Sound settings. |
| Workspace does not open | Run the launcher from PowerShell to see errors. Check `$data/desktop.log` and `$data/desktop-services.log`. |
| Icon remains after closing | Use the tray menu's Quit action. Check the logs for a workspace heartbeat or shutdown error. Avoid ending all Edge or Python processes. |
| Port already in use | Check whether another Vesper session is running. Quit it before launching again. The launcher uses ports 18403 and 18404. |

## Personalize

Open **Voice Mode → Settings → Appearance**, enter a name and color, and save. The workspace and floating widget share those settings. Personal data and model caches are stored outside Git.

For automated setup, see [the coding agent prompt](agent-setup.md). See [NOTICE](../../NOTICE) and [LICENSE](../../LICENSE) for attribution and license terms.
