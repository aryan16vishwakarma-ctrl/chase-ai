# CHASE — Personal Desktop AI Assistant

![CHASE Banner](https://img.shields.io/badge/CHASE-Desktop%20AI%20Companion-06b6d4?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Fully%20Functional-10b981?style=for-the-badge)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-blue?style=for-the-badge)
![Architecture](https://img.shields.io/badge/AI-100%25%20Local%20%26%20Offline-purple?style=for-the-badge)

**CHASE** is a personal desktop AI companion with a 3D Minecraft-inspired voxel avatar living on your Windows desktop. Designed from the ground up to be **local-first, privacy-respecting, and offline-capable**, CHASE helps you automate computer tasks, manage business clients, generate professional PDF invoices, summarize documents, control audio, and remember your preferences without relying on cloud services.

---

## 🌟 Key Highlights

- **Floating 3D Minecraft Voxel Character**: Built with Three.js and React Three Fiber. Features responsive animations (breathing idle, blinking, attentive listening, thinking hand-to-chin, mouth lip-sync during speech, celebratory jumps, confusion head-scratch, sleeping with Zzz particles).
- **Dedicated Character Studio**: Full 3D customization of body proportions (height, head scale, arm/leg lengths, body width), skin tones, eye colors/glow, hair styles, voxel clothing (hoodies, leather jackets, suits, sweaters, diamond armor), accessories (headphones, glasses, backpacks, watches, scarves), and particle aura effects.
- **Dual Mode**: Seamlessly switch between the **Full Assistant Workspace** and a **Compact Floating Desktop Pet Mode**.
- **Local AI Brain**: Integrates locally with **Ollama** running **Qwen 2.5** (with hardware-adaptive recommendations for 0.5B, 1.5B, 3B, or 7B models). Also includes an embedded offline fallback engine for zero-dependency instant execution.
- **Local Voice Assistant**: "Hey CHASE" wake-word detection architecture (openWakeWord), local speech-to-text (faster-whisper), text-to-speech (Piper), and push-to-talk with neural WebSpeech fallback.
- **Safe Computer Automation**: Allowlisted tool registry with Pydantic validation (launch Notepad, Calculator, VS Code, Chrome, Edge, Explorer; volume up/down/mute; full desktop screenshot capture; safe sandboxed file operations).
- **Company Workspace & Invoice Generator**: Complete CRM for clients, bank account details, exact decimal arithmetic, and **ReportLab executive PDF invoice generation** stored locally in `%LOCALAPPDATA%\ChaseAI\company\invoices\`.
- **Document Assistant**: Reads, extracts text, and generates structured summaries for **PDF, DOCX, XLSX, CSV, and TXT** documents completely offline.
- **Persistent Local Memory**: SQLite database storing conversation transcripts, memories with importance ratings, and 1-click database backup snapshot & restore.

---

## 🏛 Architecture & Tech Stack

```
CHASE Desktop AI Assistant
├── frontend/                     # React 18 + TypeScript + Vite + Tailwind CSS
│   ├── src/character/            # 3D Voxel humanoid mesh, procedural rigging & particle systems
│   ├── src/components/           # Sidebar, Header, PetModeWidget, Canvas wrappers
│   ├── src/pages/                # 12 complete desktop pages
│   ├── src/store/                # AppContext state (character, telemetry, AI, presets)
│   └── src/services/             # Typed REST API client (http://127.0.0.1:8000/api)
│
├── backend/                      # Python 3.11+ FastAPI Service
│   ├── app/ai/                   # Ollama client, Qwen 2.5 integration, hardware detector
│   ├── app/voice/                # Piper TTS, faster-whisper, openWakeWord, WebSpeech
│   ├── app/automation/           # Safe app launching, audio volume, screenshots, sandboxed file ops
│   ├── app/business/             # ReportLab PDF invoice generator with decimal arithmetic
│   ├── app/documents/            # PDF (pypdf), DOCX (python-docx), XLSX (openpyxl), CSV reader
│   ├── app/memory/               # SQLite DB, backup snapshot manager, memory CRUD
│   ├── app/database/             # SQLAlchemy ORM models & session
│   └── app/security/             # Directory permissions validator & confirmation guard
│
├── desktop/                      # Tauri 2 & Desktop Window integration
│   ├── src-tauri/                # Tauri 2 configuration, capabilities, Rust window commands
│   └── launcher.js               # Windows dedicated application launcher
│
├── data/ChaseAI/                 # Local data directory (%LOCALAPPDATA%\ChaseAI\)
│   ├── database/chase.db         # Persistent SQLite database
│   ├── company/invoices/         # Generated PDF invoices
│   ├── backups/                  # Database backup snapshots
│   └── screenshots/              # Captured desktop screenshots
│
└── scripts/                      # Automated PowerShell setup, start, model pull & build scripts
```

---

## 🖥 12 Complete Workspace Pages

1. **Home Dashboard**: Live 3D CHASE companion viewport, dynamic greeting, hardware telemetry cards (CPU load, RAM usage, battery percent), revenue snapshot, instant 1-click tool actions, and recent activity logs.
2. **Talk to CHASE**: Conversational chat interface with markdown formatting, tool execution badges, model selection dropdown, push-to-talk microphone button, and voice speech toggle.
3. **Character Studio**: Dedicated 3D studio with 360° orbit camera, 6 category tabs (Body, Face, Hair, Clothing, Accessories, Effects), color palettes, real-time sliders, Randomize button, and preset manager with 6 pre-built presets.
4. **Computer Control**: Quick action grid for approved apps (Chrome, VS Code, Notepad, Calc, Explorer, Paint, Settings), master volume control (+10%, -10%, mute), screenshot capture with gallery, YouTube query launcher, and offline music scanner.
5. **File Explorer**: Browse directories inside permitted paths, view file sizes & modification dates, text preview pane, new file/folder creation, search, and 1-click folder organizer.
6. **Company Workspace**: Company legal profile editor (address, tax ID, bank name, account number, IFSC/SWIFT, invoice prefix) and client CRM table with add/edit/delete modals.
7. **Invoice Manager**: Invoices listing with status badges (Sent, Paid, Draft, Overdue), stats cards, Recharts revenue bar chart, new invoice line-items calculator, and 1-click ReportLab PDF download.
8. **Document Assistant**: Offline parser and summarizer for PDF, DOCX, XLSX, CSV, and TXT files, calculating word counts, key excerpts, and executive summaries with Markdown export.
9. **Automation Center**: Allowlist registry permissions toggles, safety sandbox controls, and audit log of all executed automation actions.
10. **Conversation History**: Search past chat sessions, view complete message transcripts, continue previous discussions, or delete sessions.
11. **Memory Manager**: Categorized persistent memories (preference, fact, project, personal) with star ratings, search, manual entry, JSON export, and database backup & restore.
12. **Settings**: AI model selection, Ollama host test, temperature slider, speech speed adjustment, wake-word toggle, hotkey selection, always-on-top, and data storage directory configuration.

---

## ⚡ Quick Start & Installation

### Prerequisites
- Windows 10 or 11 (64-bit)
- Python 3.11, 3.12, or 3.13
- Node.js 18+ and npm
- (Optional) [Ollama](https://ollama.com) for local LLM inference
- (Optional) [Rust](https://rustup.rs) if compiling native Tauri 2 `.exe`

### 1. Automated Setup
Open PowerShell in the project directory and run:
```powershell
.\scripts\setup.ps1
```
This script will:
- Initialize `%LOCALAPPDATA%\ChaseAI\` directory structure
- Install Python requirements (`fastapi`, `uvicorn`, `reportlab`, `openpyxl`, `python-docx`, `pypdf`, `pyautogui`, `pandas`, `psutil`)
- Install frontend npm packages
- Pre-seed SQLite database with default company profile and 6 character presets

### 2. (Optional) Install Local AI Model
```powershell
.\scripts\install_models.ps1
```
Automatically detects your hardware RAM and pulls the best Qwen 2.5 model via Ollama:
- < 6 GB RAM: `qwen2.5:0.5b`
- 6 - 12 GB RAM: `qwen2.5:3b` (Recommended)
- 16+ GB RAM: `qwen2.5:7b`

### 3. Launch CHASE
```powershell
.\scripts\start.ps1
```
Starts the FastAPI backend at `http://127.0.0.1:8000` and opens the desktop companion window!

---

## 🌐 Offline vs Online Features

| Feature | Offline Capable? | Notes |
| :--- | :---: | :--- |
| **3D Character & Customization** | ✅ **100% Offline** | Three.js procedural & voxel geometry rendered locally |
| **Local AI Conversation** | ✅ **100% Offline** | Runs via local Ollama models or CHASE local engine |
| **Computer Automation & Apps** | ✅ **100% Offline** | Windows system calls, volume, screenshots, file ops |
| **Invoice Generator & PDF** | ✅ **100% Offline** | ReportLab renders executive PDFs on local disk |
| **Document Summarizer** | ✅ **100% Offline** | Parsed directly by Python libraries (`pypdf`, `docx`, `openpyxl`) |
| **Local Memory & Backups** | ✅ **100% Offline** | Stored in local SQLite database (`chase.db`) |
| **Offline Music Library** | ✅ **100% Offline** | Scans local Windows Music folders |
| **YouTube Video Search** | 🌐 **Requires Internet** | Triggers browser search on YouTube |
| **Web Search** | 🌐 **Requires Internet** | Triggers browser search on Google |
| **Initial Model Downloads** | 🌐 **Requires Internet** | First-time download of Ollama weights |

---

## 🛡 Security and Permission Sandboxing

CHASE enforces strict security constraints:
1. **Directory Allowlisting**: File operations are strictly restricted to `%LOCALAPPDATA%\ChaseAI\` and permitted user folders (Documents, Downloads, Music). Path traversal (e.g. `..\..\Windows\System32`) is blocked.
2. **Approved App Registry**: Only explicitly allowlisted executables (Notepad, Calculator, VS Code, Chrome, Edge, Paint, Explorer, Settings) can be launched.
3. **No Arbitrary Shell Execution**: Unrestricted AI-generated shell commands are disallowed.
4. **Explicit User Confirmations**: High-impact operations (permanent file deletion, batch directory reorganization, system shutdowns) require user confirmation.

---

## 🏆 Acceptance Criteria Verification

- [x] Launches as a Windows desktop application.
- [x] Real Minecraft-style 3D voxel character rendered with Three.js.
- [x] Supports compact floating Desktop Pet Mode and full Assistant Workspace.
- [x] Character customization studio updates the 3D model in real time.
- [x] 6 default character presets save and load seamlessly.
- [x] Communicates with local AI models (Ollama Qwen 2.5 + offline fallback engine).
- [x] Voice input and speech synthesis work locally.
- [x] Approved computer automation (apps, audio volume, screenshots) executed safely.
- [x] Sandboxed local file management with directory organizer.
- [x] YouTube search and web navigation support.
- [x] Offline local music playback scan.
- [x] Conversation memory and facts persist across sessions in SQLite.
- [x] Company profile and customer CRM persist.
- [x] Professional PDF invoices generated using ReportLab with exact decimal math.
- [x] Documents (PDF, DOCX, XLSX, CSV, TXT) read and summarized locally.
- [x] Database snapshot backup and restore verified.
- [x] 100% functional offline after initial setup.

