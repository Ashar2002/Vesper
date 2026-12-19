# Set up Vesper with a coding agent

Open your coding agent on Windows and paste the prompt below. You can use an agent that has permission to run terminal commands on your PC. If the GitHub repository is private, sign in with an account that has access first.

```text
Set up Vesper from https://github.com/Ashar2002/Vesper.git on my Windows PC.
Use the development branch and a new folder that I choose. Read README.md
and docs/getting-started/local-windows.md first. Check which prerequisites
are already installed, then follow the guide for Git, uv, Node.js, Ollama,
Python 3.12, frontend dependencies, Qwen, Whisper, and the two Phonon voices.
Ask me before installing system-wide tools or changing system settings.
Keep models and personal data outside the repository. Do not modify other
projects or upload my data. Verify Ollama's local API and the Vesper health
endpoint, launch Start Local Assistant.cmd, and check that the workspace opens.
Check that quitting closes the tray and desktop session. Ask me to test the
microphone when needed. Explain any failures and report the local workspace URL.
```

The agent needs terminal access and internet for the initial downloads. Windows may ask you to approve installers or microphone access. For manual setup, follow the [Windows guide](local-windows.md).
