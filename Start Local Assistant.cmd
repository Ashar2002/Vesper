@echo off
setlocal
cd /d "%~dp0"
set "OPENJARVIS_HOME=%LOCALAPPDATA%\OpenUltron\data"
if defined ULTRON_LOCAL_DATA_DIR set "OPENJARVIS_HOME=%ULTRON_LOCAL_DATA_DIR%"
set "ULTRON_LOCAL_CHAT=1"
set "VITE_LOCAL_VOICE=1"
set "NO_PROXY=localhost,127.0.0.1,::1"
set "ULTRON_DISABLE_DESKTOP_CONTROL=1"
set "ULTRON_DISABLE_BUGBOUNTY=1"
set "ULTRON_API_PORT=18403"
set "ULTRON_HUD_PORT=18404"
set "HF_HOME=%OPENJARVIS_HOME%\huggingface"
set "HF_HUB_OFFLINE=1"
set "HF_HUB_DISABLE_TELEMETRY=1"
if not exist "%~dp0.venv\Scripts\pythonw.exe" (
  echo Install the local Windows dependencies first. See docs\getting-started\local-windows.md.
  exit /b 1
)
if not exist "%OPENJARVIS_HOME%" mkdir "%OPENJARVIS_HOME%"
if errorlevel 1 exit /b 1
start "" "%~dp0.venv\Scripts\pythonw.exe" -m ultron.ultron_desktop --open
