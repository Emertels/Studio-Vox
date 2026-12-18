# 🎙️ Studio Vox v3.0 (TextoParaAudio)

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

1. Download the `.zip` from **Releases** (`v1.0.0`).
2. Extract it anywhere on Windows.
3. Double-click **`converter.bat`** (or run `converter.ps1`).
4. Pick your language (1–10) and follow the guided steps.

> **Offline models (`models/`)**: large `.onnx` and `.bin` weights (Kokoro/Piper) are excluded from Git via `.gitignore`; place them in `models/` if you want local neural offline synthesis.
