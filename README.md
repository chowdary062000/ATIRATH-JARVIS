# ATIRATH JARVIS AI — Phase 1 starter

A Windows-first personal AI assistant with a browser dashboard, GPT API chat,
a wake phrase listener, spoken replies, and a small allowlist of safe desktop actions.

## Requirements
- Windows 10 or 11
- Python 3.11 (recommended)
- Microphone and speakers
- Internet for GPT API and Google speech recognition
- An OpenAI API key for AI chat (optional for the basic built-in commands)

## Quick start
1. Install Python 3.11 from https://www.python.org/downloads/ and enable **Add Python to PATH**.
2. Extract this ZIP to a normal folder, for example `C:\ATIRATH_JARVIS`.
3. Double-click `start_jarvis.bat`.
4. On first run, the script creates `.venv`, installs dependencies, and creates `.env`.
5. Open `.env` in Notepad and set `OPENAI_API_KEY` and a long random `JARVIS_ACCESS_TOKEN`.
6. Stop the running window with Ctrl+C and run `start_jarvis.bat` again.
7. Open http://127.0.0.1:8000.

## Voice activation
In the dashboard, click **Start wake listener** and say **Hey JARVIS** followed by your command.
This Phase 1 speech recognizer uses Google's hosted speech recognition. Microphone audio
is sent to that service for transcription. It is not an offline/private wake-word engine.
Use the Stop button when you do not want the microphone listener active.

## Mobile access on the same Wi-Fi
1. Keep the PC and phone on the same trusted Wi-Fi network.
2. Find the PC's local IPv4 address with `ipconfig`.
3. On the phone, open `http://PC-IP-ADDRESS:8000`.
4. Enter the same `JARVIS_ACCESS_TOKEN` configured in `.env`.
5. If Windows Firewall asks, allow Python only on your private network.
Do not expose port 8000 directly to the public internet. For access away from home/office,
Phase 4/5 should add a properly authenticated HTTPS tunnel or managed hosting.

## Included safe desktop commands
- `open notepad`
- `open calculator`
- `open explorer`
- `status`
- `help`

No arbitrary shell execution is exposed. Do not add unrestricted command execution.
Actions that can delete data, send messages, spend money, or change system settings
must use confirmation and audit logging in later phases.

## Troubleshooting
- **PyAudio installation fails:** use Python 3.11 64-bit, then retry. If needed install a
  compatible PyAudio wheel for your exact Python version from a trusted package source.
- **No microphone detected:** check Windows Settings > Privacy & security > Microphone
  and allow desktop apps to access it.
- **AI not configured:** add the API key to `.env`, save, and restart.
- **Port in use:** change `JARVIS_PORT` in `.env`.

## Roadmap
- Phase 1: core, dashboard, chat, basic voice, safe starter actions.
- Phase 2: permissioned Windows automation, file search, app workflows, browser control.
- Phase 3: ATIRATH business modules for shipments, clients, quotations, invoices, and reports.
- Phase 4: durable memory, scheduled jobs, email/calendar integrations, approval queues.
- Phase 5: polished live command center, mobile app/PWA, notifications, deployment hardening.

This is a starter project, not a finished autonomous agent. Keep API keys private and
review/confirm consequential actions.

## Phase 2 computer intelligence
The dashboard includes an allowlisted Windows app launcher (Notepad, Calculator,
File Explorer, Paint, Task Manager, VS Code), website opening, workspace filename
search, document reading (TXT/MD/CSV/JSON/log/source/PDF/DOCX/XLSX), safe note
creation, and confirmed text typing into the currently focused window.

All file operations are confined to `JARVIS_WORKSPACE` (default
`jarvis_data/workspace`). Place test documents inside that folder. The read limit
is 1 MB per file. Existing notes are never overwritten. No arbitrary shell or
PowerShell execution endpoint is provided. Typing into the active window requires
explicit confirmation; check the focused app before confirming.

## Mobile access
For same-Wi-Fi access, set `JARVIS_HOST=0.0.0.0`, set a unique long
`JARVIS_ACCESS_TOKEN`, allow Python through Windows Firewall on Private networks
only, run `ipconfig` to find the PC IPv4 address, and open
`http://PC-LAN-IP:8000` on your phone. Enter the same access token.

For access away from the same Wi-Fi, do not port-forward port 8000 or expose this
development server publicly. Install a private VPN overlay such as Tailscale on
both devices, sign them into the same private network, and use the PC's private
Tailscale IP with port 8000. Keep the access token enabled. A production public
service needs HTTPS, rate limiting, stronger session management and a reverse
proxy before exposure.

## Test checklist
1. Start the app and confirm CONNECTED in the dashboard.
2. Send `help` and `system status` in chat.
3. Launch Notepad, Calculator and File Explorer.
4. Put sample documents in `jarvis_data/workspace`, search for them and read them.
5. Create a note and verify it under `jarvis_data/workspace/Notes`.
6. Open a known HTTPS website.
7. Test voice in a quiet room after granting microphone permission.
8. Test phone access on trusted Wi-Fi using the access token.

Run local safety tests with `python -m unittest test_computer.py`. Python syntax
checks do not replace testing on the target Windows machine. Python 3.11 64-bit
is recommended for compatibility with microphone dependencies.
