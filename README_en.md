# 🎙️ StudioVox 1.0 (TextoParaAudio)

**Language / Idioma:** [🇧🇷 Português](README.md) | 🇺🇸 English

Complete **Text-to-Speech (TTS)**, **Multi-Voice Director Script**, **Video Audio Extraction**, and **Smart Transcription (Audio/Video → Text)** studio with a **fully localized interface in 10 languages**, native regional voices, and **zero API fees**.

---

## 🌐 10 Supported Languages (UI + Voices + Transcription)

1. 🇧🇷 **Português (Brasil)** (`pt-BR`)
2. 🇺🇸 **English (United States / UK)** (`en-US`)
3. 🇪🇸 **Español (España / LatAm)** (`es-ES`)
4. 🇫🇷 **Français (France / Canada)** (`fr-FR`)
5. 🇩🇪 **Deutsch (Deutschland / Österreich)** (`de-DE`)
6. 🇮🇹 **Italiano (Italia)** (`it-IT`)
7. 🇯🇵 **日本語 (Japanese)** (`ja-JP`)
8. 🇰🇷 **한국어 (Korean)** (`ko-KR`)
9. 🇨🇳 **中文 (简体 / Mandarin)** (`zh-CN`)
10. 🇷🇺 **Русский (Russian)** (`ru-RU`)

When you launch the script, pick your language and **the entire UI, wizard steps, compatible engines, native voices, speech recognition (STT), and neural punctuation restoration (Google NMT)** automatically switch to match.

---

## 🎧 5 Free TTS Engines

| # | Engine | Rating | Type | Highlights |
| :-: | :--- | :---: | :---: | :--- |
| **1** | **Edge TTS (Microsoft)** | **9.2/10** | Online | Studio-grade neural voices across all 10 languages |
| **2** | **Kokoro TTS (82M)** | **8.8/10** | Offline | Local CPU AI (24 kHz WAV) for supported languages |
| **3** | **Piper TTS (Rhasspy)** | **7.5/10** | Offline | Compact neural model (~60 MB) for PT-BR |
| **4** | **Google TTS (gTTS)** | **6.5/10** | Online | Classic Google Translate voice |
| **5** | **Windows SAPI5** | **5.5/10** | Offline | Built-in Windows voice with zero latency |

---

## 🚀 Key Features

- **Flat Root Workflow**: drop `.txt`, `.pdf`, `.mp3`, `.wav`, or video files (`.mp4`, `.mkv`, `.avi`, `.mov`, `.webm`) right into the root folder.
- **4-Step Guided Wizard**:
  1. Choose content or quick action (`D` type text directly, `R` create sample multi-voice script, `L` switch language, `A` refresh list).
  2. Pick a compatible TTS engine.
  3. Pick a native voice/speaker.
  4. Choose speaking speed (`0.85x` to `2.0x`).
- **3-Step Smart Transcription (Audio/Video → Text)**:
  - Energy-based pause segmentation (VAD).
  - Google Speech-to-Text in the selected language.
  - Neural punctuation & casing restoration via **Google NMT roundtrip** (no API key).
- **Zero-Effort Setup**: `converter.bat` and `converter.ps1` detect Python, automatically download/install the latest official Python if missing, and install packages from `requirements.txt`.
- **Video Support**: extracts audio to `.mp3` and optionally transcribes it (requires `ffmpeg`).

---

## 📦 Installation & Usage

### Do I need to install Python?
- **No!** Just double-click **`converter.bat`** (or run `converter.ps1`). If Python is missing, the launcher **automatically downloads and installs the latest official Python** (adding it to `PATH`) and installs every dependency listed in `requirements.txt`.
- Manual Python installation is only needed if you run `python texto_para_audio.py` directly or if your network/antivirus blocks the automatic download.

### Step by step
1. Download `Studio-Vox-v1.0.0.zip` from **Releases** (`v1.0.0`).
2. Extract it anywhere on Windows.
3. Double-click **`converter.bat`** (or run `converter.ps1`).
4. Pick your language (1–10) and follow the guided steps.

> **Offline models (`models/`)**: large `.onnx` and `.bin` weights (Kokoro/Piper) are excluded from Git via `.gitignore`; place them in `models/` if you want local neural offline synthesis.

---

## 👨‍💻 About the Author

Developed and maintained by **Emerson Teles** (known in the community as **Emertels**).

Technology, computing, gaming, and system maintenance enthusiast dedicated to software localization into Brazilian Portuguese (PT-BR). Developer focused on practical utilities, productivity tools, intelligent automation, and complete technical localization solutions.

### 🛠️ Projects & Contributions

- [AI-Chat-Vault](https://github.com/Emertels/AI-Chat-Vault) — Portable backup and recovery tool for local chat histories across 20+ AI assistants.
- [Antigravity — PT-BR Translation](https://github.com/Emertels/Antigravity-Traducao-PTBR) — Complete Brazilian Portuguese localization package for Google Antigravity Desktop.
- [Codex Router — PT-BR Translation](https://github.com/Emertels/CodexRouter-Traducao-PTBR) — Portable translation and localization package for Codex Router Control Center in PT-BR.
- [Cursor AI — PT-BR Translation](https://github.com/Emertels/Cursor-Traducao-PTBR) — Deep Brazilian Portuguese localization and update suite for Cursor AI.
- [GPU Tweak III — PT-BR Translation](https://github.com/Emertels/GPU-Tweak-III-Traducao-PTBR) — Full PT-BR translation and automated installer for ASUS GPU Tweak III.
- [Microsoft Photos Fix](https://github.com/Emertels/Microsoft-Photos-Fix) — Advanced PowerShell & C# solution fixing fast route startup and photo viewing on Windows.
- [PSBBN-Translator](https://github.com/Emertels/PSBBN-Translator) — Enterprise translation and localization suite for the PS2 PSBBN Definitive Project in 40 languages.
- [Silent Hill: Homecoming — PT-BR Translation](https://github.com/Emertels/Silent-Hill-Homecoming-Traducao-PTBR) — Complete Brazilian Portuguese translation and revision for PC.
- [Suite-Emuladores](https://github.com/Emertels/Suite-Emuladores) — Intelligent PowerShell suite for automated downloads and updates of 56 game emulators & frontends on Windows.
- [ZCode — PT-BR Translation](https://github.com/Emertels/ZCode-Traducao-PTBR) — Full Brazilian Portuguese visual translation and localization for ZCode Desktop.

### 🌐 Connect with Me & Official Communities

<div align="left">

[![GitHub](https://img.shields.io/badge/GitHub-Emertels-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/emertels)
[![Website](https://img.shields.io/badge/Website-Emerson_Teles-0070F3?style=for-the-badge&logo=googlechrome&logoColor=white)](https://emertels.github.io)
[![Discord](https://img.shields.io/badge/Discord-Emertels%20Server-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://emertels.github.io/discord)
[![X / Twitter](https://img.shields.io/badge/X_Twitter-@emertels-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/emertels)
[![YouTube](https://img.shields.io/badge/YouTube-Emerson_Teles-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/@emersonteles2379)
[![Telegram](https://img.shields.io/badge/Telegram-Aplicativos%20Mods-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/apksmodsandroid)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-Support%20Project-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/emertels)

</div>
