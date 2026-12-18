# 🎙️ StudioVox 1.0 (TextoParaAudio)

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

### Preciso instalar o Python?
- **Não!** Basta dar duplo clique em **`converter.bat`** (ou executar `converter.ps1`). Se o computador não tiver Python instalado, o launcher **baixa e instala automaticamente a versão oficial mais recente do Python** (adicionando ao `PATH`) e instala todas as dependências do `requirements.txt`.
- Você só precisa instalar o Python manualmente se quiser rodar `python texto_para_audio.py` direto no terminal ou se o download automático for bloqueado pela rede/antivírus.

### Passo a passo
1. Baixe o `Studio-Vox-v1.0.0.zip` na aba **Releases** (`v1.0.0`).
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

---

## 👨‍💻 Sobre o Autor

Desenvolvido e mantido por **Emerson Teles** (conhecido na comunidade como **Emertels**).

Entusiasta de tecnologia, informática, jogos, manutenção de sistemas e tradução/localização de softwares para Português do Brasil (PT-BR). Desenvolvedor focado em utilitários práticos, ferramentas de produtividade, automação inteligente e soluções completas de localização técnica.

### 🛠️ Projetos & Contribuições

- [AI-Chat-Vault](https://github.com/Emertels/AI-Chat-Vault) — Backup portátil e recuperação de conversas locais de 20+ ferramentas e assistentes de IA.
- [Antigravity — Tradução PT-BR](https://github.com/Emertels/Antigravity-Traducao-PTBR) — Localização completa do Antigravity para Português do Brasil.
- [Codex Router — Tradução PT-BR](https://github.com/Emertels/CodexRouter-Traducao-PTBR) — Pacote de tradução e localização do Codex Router Control Center em PT-BR.
- [Cursor AI — Tradução PT-BR](https://github.com/Emertels/Cursor-Traducao-PTBR) — Localização completa e profunda do Cursor AI para Português do Brasil.
- [GPU Tweak III — Tradução PT-BR](https://github.com/Emertels/GPU-Tweak-III-Traducao-PTBR) — Tradução em português brasileiro e instalador automatizado para ASUS GPU Tweak III.
- [Microsoft Photos Fix](https://github.com/Emertels/Microsoft-Photos-Fix) — Solução definitiva em PowerShell e C# para rota de inicialização rápida e visualização no app Fotos do Windows.
- [PSBBN-Translator](https://github.com/Emertels/PSBBN-Translator) — Suíte corporativa de tradução e localização para o PSBBN Definitive Project (PlayStation 2) em 40 idiomas.
- [Silent Hill: Homecoming — Tradução PT-BR](https://github.com/Emertels/Silent-Hill-Homecoming-Traducao-PTBR) — Tradução e revisão completa do jogo para PC em português brasileiro.
- [Suite-Emuladores](https://github.com/Emertels/Suite-Emuladores) — Suíte inteligente em PowerShell para download e atualização autônoma de 56 emuladores e frontends no Windows.
- [ZCode — Tradução PT-BR](https://github.com/Emertels/ZCode-Traducao-PTBR) — Tradução e localização completa do ZCode Desktop para Português do Brasil.

### 🌐 Conecte-se comigo & Comunidades Oficiais

<div align="left">

[![GitHub](https://img.shields.io/badge/GitHub-Emertels-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/emertels)
[![Website](https://img.shields.io/badge/Website-Emerson_Teles-0070F3?style=for-the-badge&logo=googlechrome&logoColor=white)](https://emertels.github.io)
[![Discord](https://img.shields.io/badge/Discord-Emertels%20Server-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://emertels.github.io/discord)
[![X / Twitter](https://img.shields.io/badge/X_Twitter-@emertels-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/emertels)
[![YouTube](https://img.shields.io/badge/YouTube-Emerson_Teles-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/@emersonteles2379)
[![Telegram](https://img.shields.io/badge/Telegram-Aplicativos%20Mods-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/apksmodsandroid)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-Apoiar%20Projeto-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/emertels)

</div>
