# 🎙️ Studio Vox v3.0 (TextoParaAudio)

**Idioma / Language:** 🇧🇷 Português | [🇺🇸 English](README_en.md)

Estúdio completo de **Texto para Áudio (TTS)**, **Direção de Roteiro Multi-Vozes**, **Extração de Áudio de Vídeo** e **Transcrição Inteligente (Áudio/Vídeo → Texto)** com **interface 100% traduzida em 10 idiomas**, vozes nativas por região e **zero custos de API**.

---

## 🌐 10 Idiomas Suportados (Interface + Vozes + Transcrição)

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

Ao iniciar o script, você escolhe o idioma e **todo o menu, etapas, motores compatíveis, vozes nativas, reconhecimento de fala (STT) e restauração neural de pontuação (Google NMT)** se adaptam automaticamente à sua escolha.

---

## 🎧 5 Motores Gratuitos de Síntese Vocal

| # | Motor | Nota | Tipo | Destaques |
| :-: | :--- | :---: | :---: | :--- |
| **1** | **Edge TTS (Microsoft)** | **9.2/10** | Online | Vozes neurais de estúdio nos 10 idiomas |
| **2** | **Kokoro TTS (82M)** | **8.8/10** | Offline | IA local em CPU (24 kHz WAV) para idiomas suportados |
| **3** | **Piper TTS (Rhasspy)** | **7.5/10** | Offline | Modelo neural compacto (~60 MB) para PT-BR |
| **4** | **Google TTS (gTTS)** | **6.5/10** | Online | Voz clássica do Google Tradutor |
| **5** | **Windows SAPI5** | **5.5/10** | Offline | Voz nativa do Windows com latência zero |

---

## 🚀 Recursos Principais

- **Operação Direta na Raiz**: jogue arquivos `.txt`, `.pdf`, `.mp3`, `.wav` ou vídeos (`.mp4`, `.mkv`, `.avi`, `.mov`, `.webm`) na pasta e o script reconhece tudo automaticamente.
- **Wizard em 4 Etapas**:
  1. Seleção de conteúdo ou ação rápida (`D` digitar texto, `R` gerar roteiro multi-vozes, `L` trocar idioma, `A` atualizar lista).
  2. Escolha do motor compatível com o idioma selecionado.
  3. Escolha do locutor/voz nativa.
  4. Escolha da velocidade (`0.85x` a `2.0x`).
- **Transcrição em 3 Etapas (Áudio/Vídeo → Texto)**:
  - Segmentação inteligente por pausas naturais (VAD).
  - Reconhecimento via Google Speech-to-Text no idioma escolhido.
  - Restauração neural de pontuação e maiúsculas via **Manobra Google NMT** (sem API key).
- **Instalação Automática**: o `converter.bat` e o `converter.ps1` detectam o Python, baixam a versão oficial mais recente caso não exista e instalam as dependências do `requirements.txt` automaticamente.
- **Vídeos**: extrai o áudio para `.mp3` e pode transcrever na sequência (requer `ffmpeg` instalado no sistema).

---

## 📦 Instalação e Uso

1. Baixe o `.zip` na aba **Releases** (`v1.0.0`).
2. Extraia a pasta em qualquer local do Windows.
3. Dê duplo clique em **`converter.bat`** (ou execute `converter.ps1`).
4. Escolha o idioma (1–10) e siga as etapas no terminal.

> **Nota sobre modelos offline (`models/`)**: os pesos pesados `.onnx` e `.bin` (Kokoro/Piper) não vão dentro do repositório Git por tamanho; basta colocá-los na pasta `models/` caso queira usar os motores offline neurais.

---

## 📁 Estrutura do Projeto

```text
TextoParaAudio/
├── converter.bat              # Launcher 1-clique com auto-instalação do Python e pip
├── converter.ps1              # Launcher PowerShell alternativo
├── texto_para_audio.py        # Orquestrador principal (Wizard 4 etapas)
├── transcritor.py             # Transcrição VAD + Google NMT + extração de vídeo
├── diretor.py                 # Parser de roteiro multi-vozes ([pausa], [voz], etc.)
├── i18n.py                    # Catálogo de 10 idiomas, vozes e traduções da interface
├── requirements.txt           # Dependências Python
├── README.md                  # Documentação em Português
├── README_en.md               # Documentation in English
└── AGENTS.md                  # Guia técnico para agentes de IA
```
