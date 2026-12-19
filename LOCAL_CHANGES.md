# Local OpenUltron change log

This checkout serves the OpenUltron installation on this PC. Keep its source history local. Save user data, contact lists, transcripts, voice profiles, credentials, and model caches outside Git.

## Baseline 01

- Upstream source is commit `c80aa57818102074798c1379539412c5e11f9794`.
- The Windows launcher uses the isolated Ultron data directory. The local API listens on port 18403 and the HUD on port 18404. Ollama serves Qwen3.5 2B locally. The desktop microphone uses cached Whisper models and Windows speech output.
- Local chat supports typed and voice replies, direct arithmetic, Word and Excel launch, bounded error-log reads, and direct commands to create, open, or edit supported files. The Office close path guards unsaved documents.
- WhatsApp Away Mode is off. The app has no verified local WhatsApp transport.
- Checkpoint companion files include the launcher, desktop preferences, package inventory, and original TypeScript build cache. The npm lockfile and uv lockfile are in the app checkout. The local document add-ons are python-docx 1.2.0 and openpyxl 3.1.5.
- Baseline checks on Windows: API health and model endpoint, desktop microphone enumeration, and Python dependency consistency. Earlier implementation checks covered arithmetic, local Word drafting, file operations, Office launch, and error-log reads. This checkpoint did not repeat a spoken microphone test or a live Office close test.

## Recording changes

Add an entry for each change with the reason, affected files or settings, test commands and results, manual checks, and the last known-good commit. Keep actual implementation changes in small local commits. Check what is staged before each commit and exclude runtime data and generated caches.

## Assistant name and color

- Added Appearance settings to Voice Mode. The local service validates and saves the name and accent color outside Git. The HUD and window title refresh immediately. The tray and floating orb refresh after restart. The wake phrase stays “Hey Ultron”.
- Updated the local edition’s model and speech badges to show Ollama and local Whisper. Kept the upstream credits visible.
- Added a tracked launcher, Office requirements, and a Windows setup guide. The existing launcher delegates to the tracked one. The checkout now has the full public upstream history. No publishing remote was configured.
- Verified TypeScript, Vite build, preference validation and persistence, origin checks, and native orb tint. Verified the controls and Save Appearance in the live Windows HUD using the existing defaults. A spoken wake test was not repeated.
- The previous restore point is local-ultron-baseline-01. Use defaults and Save appearance reset the separate preferences.

## Single window, live desktop appearance, and wake phrase

- Repeated shortcuts signal the one Windows tray worker to raise the existing HUD. A supervisor mutex and a worker mutex keep concurrent starts from launching separate assistants.
- The tray and floating orb reload the saved appearance while running. Active orb frames keep their transparency when tinted. Changing the name also changes the desktop wake phrase and the optional HUD wake phrase. “Hey Ultron” remains accepted.
- Fixed a HUD bug where completing transcription from the recorder was mistaken for interrupting an active response. The HUD now sends the recording's transcript to chat and returns to listening or standby. Recorder and transcription failures have bounded waits.
- Windows verification: three cold shortcut starts and three warm shortcut starts left one HUD window and one supervisor/worker pair. A synthetic clip passed offline wake recognition and transcription. The live install recorded “can you hear me?” and returned the expected acknowledgement. TypeScript, all 155 frontend tests, and the desktop self-check passed.
- Restore point before this change is commit c4381b1. Appearance preferences remain outside Git.

## Optional offline voice presets

- Replaced the local HUD's ineffective cloud/Kokoro voice controls with an offline voice picker and preview. Installed Piper voices are Lessac (American English), Cori (English from England), and Alba (Scottish English). The HUD and native tray use the same saved selection, outside Git. Windows speech remains the fallback.
- Added a pinned speech add-on list for Piper and the SAPI dependency missing from the earlier install. Voice weights and runtime binaries are downloaded separately and excluded from Git.
- Verified on Windows that all three installed models produce distinct nonempty WAV files through the live loopback API, that the selected voice persists, and that invalid voice IDs and foreign origins are rejected. TypeScript and Python dependency checks passed. The live picker inspection was stopped before a manual preview check.
- Last checkpoint before this change is 5359573.

## Kokoro voices in the live picker

- Added Nicole, Bella, and Emma to the shared offline catalog. The HUD groups Piper and Kokoro separately and flags the slower Kokoro option.
- Kokoro runs in its own local Python environment. The app reuses the audition installation when present. The worker adapts the published model's float speed input. No runtime packages, model weights, or user preferences are tracked.
- TypeScript and Python compilation passed. The live app listed all six voices and generated three distinct Kokoro samples. The user selected Nicole during testing, and a subsequent synthesis request used that saved selection.
- Previous restore point is e876c72. The selected voice is a separate runtime preference.

## Microphone and shutdown safety

- Stopped the local Hikari processes and saved the desktop microphone setting as off. Local launches default to mic off, and the desktop closes its audio stream while muted or while the HUD owns the microphone.
- Closing the HUD launched by the shortcut now shuts down its tray worker. Tray Quit closes the associated HUD. The local supervisor exits if the worker fails instead of reopening the app, and local startup no longer speaks an announcement.
- Verified the desktop self-check and the no-relaunch branch with a mocked failed worker. Confirmed no matching Hikari processes or listening service ports remained. Left the app stopped. The interactive shutdown path was not exercised.
- Preserved the existing uncommitted HUD and transcript changes. This safety change is also uncommitted.

## Vesper branding pass

- Used the supplied purple teardrop for app, browser, installer, tray, and Start menu launcher icons. The tray retains its state indicator. Kept the two core and ring images as design references for the later 3D pass.
- Used Vesper as the product label while keeping the user-selected assistant name and existing wake behavior. Retained upstream attribution and internal identifiers. The reactive 3D renderers and voice logic were outside this pass.
- Verified the generated icon, shortcut target and icon, TypeScript, and the desktop self-check. Kept the running app off. Branding edits are uncommitted alongside existing work.

## Product name source and startup cleanup

- frontend/product.json owns the product name for the Windows HUD title, splash, header, PWA manifest, and tray Quit label. The assistant persona and wake settings are separate.
- Removed the startup repository link and switched to a fresh teardrop favicon URL. Updated the existing Start menu shortcut to the same icon. Repository attribution remains in the source.
- The Tauri installer metadata and existing Windows shortcut label still require regeneration when changing the product name.

## Splash icon and saved accent

- Wait for the local appearance request before mounting the HUD so the splash uses the saved accent on its first render. The request has a bounded fallback.
- Placed the teardrop above the product wordmark. TypeScript and the frontend build passed.

## Vesper voice workspace redesign

- Redesigned the local HUD with a wider transcript, compact teardrop microphone control, and a system and activity column. The layout uses the saved accent and stacks on narrow windows.
- The central 3D renderer is hidden in the local HUD. The existing microphone and voice detection loop remains active where applicable. Renderer code and the alternate view were preserved.
- TypeScript, the local frontend build, and all 157 frontend tests passed. A live Windows visual and mic check was not performed.

## Restore the central 3D model

- Restored the original reactive 3D canvas and Core selector in the redesigned local HUD. The model is centered with Transcript on the left and System and Activity on the right.
- TypeScript, the local frontend build, and all 157 frontend tests passed. A live Windows visual check was not performed.

## Move voice controls to the right column

- Moved mic status, Vision Mode, and Pilot Mode to the bottom of the local HUD sidebar. Full-screen Vision keeps its exit control visible.
- TypeScript and Git diff checks passed.

## Vesper controls and shared desktop theme

- Replaced the HUD mode pills with rectangular icon controls and visible active states. Applied the same control styling to the HUD toolbar and composer.
- Added a shared Vesper palette, keyboard focus style, and navigation treatment across desktop pages and dialogs. Preserved the selected accent and light theme.
- TypeScript, the frontend build, and all 157 frontend tests passed. A live Windows visual review of all pages is still pending.

## Atelier voice workspace

- Applied the supplied 1440 by 900 Voice Workspace export to the local Vesper HUD. The transcript and combined System and Activity panel float beside the existing renderer. The identity and clock sit above it. Microphone status, Vision, Pilot, and the text composer sit in two capsules below.
- The workspace uses live state and telemetry, the saved assistant name and accent, and bundled fonts. Native Windows window controls are provided by the desktop window.
- The implementation is scoped to frontend/src/pages/UltronPage.tsx, frontend/src/pages/vesper-workspace.css, and the three font dependencies in the frontend npm manifests. Revert the Atelier changes in those files to restore the prior layout. Preserve the existing local voice and branding edits in UltronPage.tsx.
- Verified on Windows using TypeScript, a local-only Vite production build, and all 157 frontend tests. In Edge at 1440 by 864 content pixels, verified the reference panel and composer dimensions, the visible centered canvas, transcript collapse, right panel hide and show, Settings open and close, and Send availability for a typed draft. Checked that the canvas and composer stayed separate at 640 by 700. This pass did not run a spoken turn or request camera access.

## Continuous local replies and speech latency

- The Vesper HUD and floating desktop assistant submit the completed local reply as one utterance. The transcript still updates as text arrives. Interrupting a reply before synthesis prevents it from being queued.
- The local service warms the selected voice silently on startup. Both Windows interfaces use the same local speech service, and Kokoro keeps its model process loaded between requests. Changed the saved voice on this PC from Nicole to Cori for lower latency. Both voices remain selectable.
- Restarted Vesper and verified on Windows that three typed prompts each sent exactly one synthesis request matching the full transcript and scheduled one audio buffer. Timing from Send to playback was 0.16 s for arithmetic, 1.63 s for a one-sentence answer, and 4.93 s for a six-sentence answer. The last answer played as one 25.3 s clip. Microphone capture and transcription were outside the timing.
- TypeScript, all 157 frontend tests, the local frontend build, Python compilation, and the desktop self-check passed. A desktop-path check with a mocked model stream also verified that a three-sentence reply queued once.
- Roll back the changes in the voice workspace, desktop voice queue, and local speech service together. To restore the per-PC voice preference alone, select Nicole in Offline voice.

## Amy and Jenny Piper voices

- Added Amy and Jenny Dioco to the offline voice picker and installed their medium models alongside Cori. Restarted Vesper and verified that both new voices are installed. The existing Emma selection was preserved.
- Generated the same line at the same speed setting on Windows. Across seven warm runs, median synthesis took 0.151 s for Cori, 0.265 s for Amy, and 0.154 s for Jenny. The first run including model load took about one second per voice. Samples were saved in Downloads under Vesper voice comparison.

## Bryony and Delia in Vesper

- Replaced the local HUD catalog with Bryony and Delia, using Gradium Phonon 31m q8 in a separate local Python environment. Previous selections fall back to Bryony. The HUD and floating assistant share one warm model worker.
- Installed the pinned model and voice files in the Vesper data directory. Previous model files were preserved for rollback. The local Windows setup guide lists the Phonon assets.
- Restarted Vesper. Verified the live picker contains exactly two options and that Bryony's preview produces audio. The live synthesis endpoint generated distinct, nonempty WAVs for both voices and rejected an old preset. On one short line, median live synthesis took 0.356 s for Bryony and 0.370 s for Delia. TypeScript and all 157 frontend tests passed.

## Speak while the reply is still appearing

- Both the HUD and desktop wake path now queue each complete sentence from the model stream. The HUD synthesizes clips in order on a separate queue, so the next clip can be ready before the current one ends. The full transcript keeps updating as the model writes.
- In the live Windows HUD, a six-sentence typed reply started playing at 1.86 s, while the text finished at 3.23 s. Measured gaps between audio buffers were under 7 ms in that run. The arithmetic reply started at 0.45 s. These trials exclude microphone capture and recognition.
- Restarted Vesper and verified the desktop wake handler queues its first sentence before stream completion with a mocked stream. TypeScript and all 157 frontend tests passed.
