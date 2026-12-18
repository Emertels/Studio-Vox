# AGENTS.md — Projeto TextoParaAudio (Studio Vox v2.0)

> **Contexto para Agentes de IA (Antigravity / Claude / Gemini / Copilot)**:
> Este documento descreve a arquitetura, regras de negócio, dependências, manobras de contorno (workarounds) e rotinas operacionais deste projeto.
> Se você for um agente assumindo este workspace em qualquer máquina ou conta, siga estritamente as diretrizes abaixo para manter o projeto íntegro e organizado.

---

## 1. Visão Geral e Arquitetura

O **Studio Vox v2.0** é uma suíte completa de processamento vocal em Português Brasileiro (PT-BR) projetada para operar em duas vias com **zero custo de APIs** e **operação direta na raiz** (sem necessidade de pastas complexas para arquivos de trabalho):

1. **Texto para Áudio (Text-to-Speech & Roteiro Diretor)**:
   - **Motor 1 - Edge TTS (Microsoft Online)** - Nota 9.2/10: Síntese neural ultra-realista via WebSocket do Edge (`edge_tts`). Vozes: `en-US-AndrewMultilingualNeural`, `pt-BR-FranciscaNeural`, `pt-BR-AntonioNeural`, `pt-BR-ThalitaMultilingualNeural`, `en-US-BrianMultilingualNeural`. Formato: `.mp3`.
   - **Motor 2 - Kokoro TTS (IA Local Offline)** - Nota 8.8/10: Modelo neural 82M open-source (Apache 2.0) via ONNX Runtime em CPU local. Vozes: `pm_alex` e `pf_dora`. Formato: `.wav` (24kHz).
   - **Motor 3 - Piper TTS (IA Neural Local)** - Nota 7.5/10: Modelo neural compacto ONNX desenvolvido pela comunidade Rhasspy/Nabu Casa (Home Assistant). Voz: `pt_BR-faber-medium`. Formato: `.wav`.
   - **Motor 4 - Google TTS (gTTS Online)** - Nota 6.5/10: Síntese clássica do Google Tradutor em Português (`pt-br`). Formato: `.mp3`.
   - **Motor 5 - Windows SAPI5 (Nativo Offline)** - Nota 5.5/10: Síntese instantânea nativa do Windows via `pyttsx3` (0ms latência). Voz: `Microsoft Maria Desktop` (pt-BR). Formato: `.wav`.
   - **Modo Diretor (`diretor.py`)**: Roteirista inteligente que interpreta tags no texto (`[inicio]`, `[pausa]`, `[voz]`, `[velocidade]`, `[fim]`) e costura múltiplos motores na mesma timeline de áudio.

2. **Áudio para Texto (Speech-to-Text Inteligente - `transcritor.py`)**:
   - Converte arquivos `.mp3`, `.wav`, `.m4a` para `.txt`.
   - **Manobra Google NMT**: Restauração neural automática de pontuação, vírgulas, interrogações, maiúsculas e concordância sintática.
   - **Interface Limpa**: Exibição de amostra curta no terminal (sem inundar a tela com centenas de linhas).
   - **Saída Direta na Raiz**: O arquivo gerado `*_transcricao.txt` é salvo diretamente ao lado do áudio.

---

## 2. Estrutura de Arquivos

```
TextoParaAudio/
├── converter.bat              # Launcher batch com detecção dinâmica de Python
├── converter.ps1              # Launcher PowerShell nativo Windows 10/11
├── texto_para_audio.py        # Orquestrador Master (5 Motores TTS + Modo Diretor)
├── transcritor.py             # Transcritor com Manobra Google NMT (Speech-to-Text)
├── diretor.py                 # Parser léxico de diretivas de roteiro e pausas
├── README.md                  # Manual completo e simplificado para o usuário final
├── AGENTS.md                  # Especificação técnica e arquitetural para agentes de IA
├── requirements.txt           # Lista de dependências do Python (auto-instalada)
│
├── models/                    # Única pasta interna (pesos de IA offline para não poluir a raiz)
│   ├── kokoro-v1.0.onnx       # Pesos do modelo neural Kokoro 82M (~310 MB)
│   ├── voices-v1.0.bin        # Embeddings binários de vozes do Kokoro (~27 MB)
│   ├── pt_BR-faber-medium.onnx     # Pesos do modelo neural Piper Faber (~60 MB)
│   └── pt_BR-faber-medium.onnx.json # Mapeamento de fonemas do Piper Faber
│
├── *.txt / *.pdf              # Arquivos de texto jogados diretamente na raiz
└── *.mp3 / *.wav              # Áudios gerados e importados diretamente na raiz
```

---

## 3. Ambiente e Instalação

- **Sistema Operacional**: Windows 10/11 64-bit.
- **Python**: Compatível com **Python 3.10 a 3.12+**.

### Instalação de Dependências

```powershell
pip install edge-tts kokoro-onnx soundfile numpy pyttsx3 piper-tts SpeechRecognition gTTS pymupdf pypdf
```

### Download dos Modelos Locais (Se ausentes em `models/`)

```powershell
New-Item -ItemType Directory -Path "models" -Force -ErrorAction SilentlyContinue

# 1. Kokoro ONNX (~310 MB) e Vozes (~27 MB)
Invoke-WebRequest -Uri "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.onnx" -OutFile "models/kokoro-v1.0.onnx" -UseBasicParsing
Invoke-WebRequest -Uri "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.0.bin" -OutFile "models/voices-v1.0.bin" -UseBasicParsing

# 2. Piper Faber ONNX (~60 MB) e Configuração
Invoke-WebRequest -Uri "https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx" -OutFile "models/pt_BR-faber-medium.onnx" -UseBasicParsing
Invoke-WebRequest -Uri "https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium/pt_BR-faber-medium.onnx.json" -OutFile "models/pt_BR-faber-medium.onnx.json" -UseBasicParsing
```

---

## 4. As 10 Manobras de Engenharia Implementadas

Ao modificar ou estender o código, **NUNCA remova** as seguintes manobras cruciais:

### Manobra 1: Tratamento de Arquivo Travado por Player (`PermissionError / WinError 13`)
- **Problema**: Se o áudio gerado anteriormente estiver aberto no Windows Media Player ou VLC, tentar sobrescrever dispara `PermissionError`.
- **Solução (`gerar_nome_saida`)**: O script tenta remover o arquivo existente; se falhar por lock do Windows, incrementa automaticamente o sufixo numérico: `audio (2).mp3`, `audio (3).mp3`.

### Manobra 2: Correção do Bug de Tensores Upstream no Kokoro ONNX
- **Problema**: A biblioteca `kokoro-onnx 0.4.7` passa `speed` como `np.int32`, mas o modelo ONNX espera `tensor(float)`. Isso dispara erro fatal no ONNX Runtime.
- **Solução (`_patched_create_audio`)**: Monkeypatch em tempo de execução que garante `speed` como `np.float32`, `input_ids` como `np.int64` e trunca tokens em 510 para evitar crash de tamanho no ONNX.

### Manobra 3: Chunking Inteligente de Textos Longos e Prevenção de Overflow
- **Problema**: Textos com dezenas de milhares de caracteres causam timeout no WebSocket do Edge TTS e estouram o limite de tensores do Kokoro ONNX (510 tokens).
- **Solução (`dividir_texto`)**: Segmentação refinada em blocos de até 800 caracteres com quebra hierárquica (parágrafos -> pontuação de sentenças). A timeline expande todos os sub-blocos individualmente, permitindo barra de progresso visual em tempo real (`01/03`, `02/03`, etc.) e síntese fluida em todos os motores.

### Manobra 4: Limpeza Automática de Hifenização de PDFs/Livros
- **Problema**: Em livros e PDFs, palavras são quebradas no final da linha com hífen (ex: `espi- \n ritualista`), o que faz a IA pronunciar "espi traço ritualista".
- **Solução (`limpar_texto_para_sintese`)**: Expressão regular `r'(\w+)-\s*\n\s*(\w+)'` junta automaticamente as palavras divididas.

### Manobra 5: Encodings Múltiplos e Suporte a PDF
- **Problema**: Arquivos `.txt` salvos pelo Bloco de Notas ou editores variados podem vir em UTF-8, ANSI ou Latin-1.
- **Solução (`ler_arquivo`)**: Tenta em cascata `["utf-8", "utf-8-sig", "latin-1", "cp1252", "iso-8859-1"]`. Se for `.pdf`, extrai o texto automaticamente via `pymupdf` ou `pypdf`.

### Manobra 6: Resolução Dinâmica, Auto-Instalação do Python Mais Recente e Auto-Cura de Dependências
- **Problema**: Hardcoded paths quebram em outros PCs, máquinas novas podem não ter o Python instalado, e instalações limpas do Python disparam `ModuleNotFoundError: No module named 'numpy'` por não possuírem as bibliotecas.
- **Solução (`converter.bat`, `converter.ps1`, `requirements.txt`)**: 
  1. **Detecção Inteligente**: Busca dinamicamente instalações reais do Python em `%LOCALAPPDATA%`, `%ProgramFiles%`, `uv` e `PATH`.
  2. **Auto-Instalação Dinâmica**: Se nenhum Python for encontrado, consulta dinamicamente a página oficial (`https://www.python.org/downloads/`) para obter o instalador 64-bit mais recente, baixa-o silenciosamente e instala adicionando ao PATH (sem links estáticos fixos).
  3. **Auto-Cura de Dependências (Auto-Healing)**: Antes de iniciar o conversor, testa a presença de `numpy`, `soundfile` e `edge-tts`. Caso estejam ausentes, dispara `pip install -r requirements.txt` automaticamente sem travar com erro na tela.

### Manobra 7: Fallback de Abertura no Windows (`WinError -2146959355`)
- **Problema**: `os.startfile()` no Windows 11 falha com `OSError: [WinError -2146959355]` quando o app padrão é o Media Player UWP.
- **Solução**: Interceptação da exceção com fallback automático para `subprocess.Popen(["explorer", caminho_audio])`.

### Manobra 8: Restauração Sintática e Pontuação Inteligente via Google NMT (`transcritor.py`)
- **Problema**: O reconhecimento de fala gratuito gera texto corrido, sem vírgulas, sem pontos e em letras minúsculas.
- **Solução em Duas Etapas**:
  1. **Segmentação VAD por Energia Sonora (`detectar_segmentos_de_fala`)**: Detecta pausas reais de respiração (silêncio $\ge 0.65\text{s}$), isolando orações individuais.
  2. **Ciclo Neural Pivot Google NMT (`restaurar_sintaxe_e_pontuacao_google`)**: Envia o texto bruto via endpoint POST neural (`client=gtx`) para um idioma pivot (inglês) e de volta para o Português. Durante a tradução, a rede neural do Google Tradutor reconstrói interrogações, pausas, vírgulas, maiúsculas, siglas (`API`) e acentos sem custos de API.

### Manobra 9: Interface Guiada por Etapas Numeradas, Alinhada e Colorizada (Zero "Farofa")
- **Problema**: Interfaces não formatadas tornam o uso confuso e, ao transcrever áudios longos, o terminal inunda com centenas de linhas de texto corrido.
- **Solução**: Arquitetura estrita de Wizard por Etapas Numeradas com caixas Unicode/ANSI:
  - **Texto para Áudio (4 Etapas)**: `[ETAPA 1/4]` Conteúdo (Textos na raiz, Áudios, Digitação direta no terminal `[D]`, Roteiro do Diretor `[R]`, Atualização `[A]`), `[ETAPA 2/4]` Motor (1 a 5), `[ETAPA 3/4]` Voz, `[ETAPA 4/4]` Velocidade (Normal, Ágil, Calmo ou Manual). Barra de progresso visual segmentada `[████░░░░] %` e menu pós-produção em loop interativo (sem fechar o terminal ao terminar).
  - **Transcrição de Áudio (3 Etapas)**: `[ETAPA 1/3]` Análise Acústica & VAD, `[ETAPA 2/3]` Reconhecimento Neural com barra de progresso, `[ETAPA 3/3]` Lapidação Google NMT.
  - Ao concluir transcrição, o terminal exibe um resumo estatístico e uma prévia compacta colorida com as 2 primeiras sentenças (`... [e mais X sentenças formatadas no arquivo completo]`), salvando o `.txt` integral na raiz.

### Manobra 10: Roteamento Multi-Motor no Modo Diretor
- **Problema**: Alternar vozes de motores diferentes (Edge, Kokoro, SAPI5, Piper, Google) em um mesmo roteiro.
- **Solução (`sintetizar_fala_bloco`)**: O parser normaliza nomes de vozes (`andrew`, `francisca`, `alex`, `maria`, `faber`, `google`) e despacha cada bloco dinamicamente para o backend correto, normalizando o sample rate e mesclando os buffers numpy na memória.

---

## 5. Diretrizes para Novos Agentes

1. **Operação na Raiz**: O usuário quer jogar arquivos (`.txt`, `.pdf`, `.mp3`) diretamente na raiz de `C:\Projetos\TextoParaAudio\`. Não recrie subpastas para inputs ou outputs de trabalho.
2. **Pasta models/**: A pasta `models/` é reservada exclusivamente para os arquivos binários pesados de IA (`.onnx` e `.bin`) para não poluir o explorador de arquivos do usuário. O script sempre busca em `models/` e na raiz `.` como fallback.
