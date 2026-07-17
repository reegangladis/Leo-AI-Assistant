# 🦁 Leo - Premium Desktop AI OS Companion Platform

Leo is a production-grade desktop AI operating system companion, modeled after Jarvis, ChatGPT Desktop, and Google Gemini Desktop. Built with a modular clean architecture, Leo integrates real-time system performance telemetry, always-on speech interaction, document AI parsing, and background automation proactivity.

---

## 🌟 Key Features

### 1. Always-on Voice Wake Word & Interruption Engine
- Continuous background microphone monitor checking for wake commands (`"Leo"`, `"Hey Leo"`, `"Hi Leo"`, `"Hello Leo"`).
- Intelligent speech interruption that immediately halts Active Text-to-Speech playback when telling Leo to `"stop"`, `"cancel"`, `"stop speaking"`, or `"shut up"`.
- Dialogue timeout configuration supporting dynamic continuous conversation windows without repeating the wake word.

### 2. Smart System Telemetry & Performance Dashboard
- Translucent, glassmorphic widget displaying live processor stats:
  - **CPU Load** utilization percentage.
  - **RAM Usage** details (used vs. total GB capacity).
  - **Battery Status** (charge percentage & charging state warning alerts).
  - **Logical Storage** capacity remaining on primary drives.
  - **Network Speed** link state monitoring.
- Updates live metrics every 5 seconds utilizing non-blocking asynchronous WMI queries.

### 3. Always-on Proactivity Daemon
- Background monitor daemon checking:
  - Google Calendar event slots (alerting you 10 minutes prior to a meeting).
  - Unread Gmail counts.
  - Local weather forecast adjustments (precipitation/rain warnings).
  - File download alerts tracking the `~/Downloads` directory.
  - Break recommendation prompts after prolonged active work intervals.

### 4. Zero-Dependency Document AI
- Native extraction filters to scrape text from Microsoft Word (`.docx`), Excel (`.xlsx`), PowerPoint (`.pptx`), and plain files (`.txt`, `.md`) without requiring external package compilers.
- Fallback page scraping for PDF files.
- Summarize, translate, search, or generate flashcards dynamically from document contexts.

### 5. AI Personality & User Habit Profiling
- Classifies user emotional cues (tired, sad, stressed, happy) and customizes opening briefings.
- Logs opened applications, visited websites, and played tracks to suggest startup automations based on historical work habits.

---

## 📂 Project Architecture

The codebase adheres to **SOLID** design principles and clean modular layers:

- [main.py](file:///c:/Users/ramal/Downloads/AI_Voice_Assistant/AI_Voice_Assistant/main.py): Entry point initializing the application GUI loop.
- [gui/main_window.py](file:///c:/Users/ramal/Downloads/AI_Voice_Assistant/AI_Voice_Assistant/gui/main_window.py): Central dashboard GUI managing glassmorphic themes, canvas widgets, and update handlers.
- [core/proactivity_daemon.py](file:///c:/Users/ramal/Downloads/AI_Voice_Assistant/AI_Voice_Assistant/core/proactivity_daemon.py): Always-on background monitoring thread.
- [ai/personality_engine.py](file:///c:/Users/ramal/Downloads/AI_Voice_Assistant/AI_Voice_Assistant/ai/personality_engine.py): Habits analysis and emotional helper.
- [utils/document_ai.py](file:///c:/Users/ramal/Downloads/AI_Voice_Assistant/AI_Voice_Assistant/utils/document_ai.py): XML parsers for dependency-free text extraction.
- [agent/agent.py](file:///c:/Users/ramal/Downloads/AI_Voice_Assistant/AI_Voice_Assistant/agent/agent.py): Re-plannable reasoning agent loop.
- [agent/tools/](file:///c:/Users/ramal/Downloads/AI_Voice_Assistant/AI_Voice_Assistant/agent/tools/): Action handlers registry (documents, file manager, browser, Gmail, Spotify).

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Installed virtual environment dependencies listed in [requirements.txt](file:///c:/Users/ramal/Downloads/AI_Voice_Assistant/AI_Voice_Assistant/requirements.txt) (PyQt/CustomTkinter elements, SoundDevice, Faster-Whisper, and Google/Spotify API helper utilities).

### Quick Setup

1. **Activate Environment & Run**
   Open your terminal in the project directory and run:
   ```powershell
   cd AI_Voice_Assistant
   .\venv\Scripts\python.exe main.py
   ```

2. **Google Workspace API Configuration (Optional)**
   Place your Google desktop client `credentials.json` inside the `credentials/` folder. Leo will automatically initialize Google Calendar and Gmail integration in the background once authorized. If missing or expired, Leo falls back to a graceful mock mode without blocking application startup.

---

## ⚙️ Configuration & Customization
Leo's settings panel allows you to dynamically toggle:
- Speech Timeout limits.
- Subsystem TTS Voices (automatically queries SAPI5 system voices on startup).
- High Contrast or Light/Dark color themes.
- Voice/Caption alerts.
- Autonomous Reasoning and Agent Mode settings.
