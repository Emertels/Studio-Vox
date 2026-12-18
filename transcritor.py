# ============================================================
#  TRANSCRITOR.PY - Motor Modular de Transcricao (Audio/Video -> Texto)
#  Suporte completo a 10 idiomas com restauracao neural de pontuacao
#  via Manobra Google NMT (sem chaves de API).
# ============================================================

import os
import sys
import time
import io
import shutil
import subprocess
import datetime
import urllib.request
import urllib.parse
import json

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

if os.name == 'nt':
    os.system("")

class Colors:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    MAGENTA = '\033[95m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    WHITE = '\033[97m'
    GRAY = '\033[90m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

# Auto-verificação de dependências fundamentais
try:
    import numpy as np
    import soundfile as sf
    import speech_recognition as sr
except ImportError:
    print(f"\n{Colors.YELLOW}[*] Installing required packages ({sys.executable})...{Colors.RESET}")
    pasta_raiz = os.path.dirname(os.path.abspath(__file__))
    req_file = os.path.join(pasta_raiz, "requirements.txt")
    if os.path.exists(req_file):
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_file])
    else:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "numpy", "soundfile", "SpeechRecognition"])
    import numpy as np
    import soundfile as sf
    import speech_recognition as sr

from i18n import t, get_lang_info


# ==================== UTILITÁRIOS VISUAIS ====================

def desenhar_etapa_transcricao(numero, total, titulo, subtitulo=""):
    largura = 74
    print()
    print(f"{Colors.CYAN}╔{'═' * largura}╗{Colors.RESET}")
    linha_tit = f"  [{numero}/{total}] {titulo}"
    print(f"{Colors.CYAN}║{Colors.BOLD}{Colors.WHITE}{linha_tit:<{largura}}{Colors.RESET}{Colors.CYAN}║{Colors.RESET}")
    if subtitulo:
        linha_sub = f"  {subtitulo}"
        print(f"{Colors.CYAN}║{Colors.YELLOW}{linha_sub:<{largura}}{Colors.RESET}{Colors.CYAN}║{Colors.RESET}")
    print(f"{Colors.CYAN}╚{'═' * largura}╝{Colors.RESET}")
    print()


def barra_progresso_transcricao(atual, total, largura=15):
    pct = (atual / total) if total > 0 else 1.0
    preenchido = int(largura * pct)
    vazio = largura - preenchido
    return f"{Colors.GREEN}[{'#' * preenchido}{'-' * vazio}]{Colors.RESET} {Colors.WHITE}{int(pct * 100):3d}%{Colors.RESET}"


# ==================== EXTRAÇÃO DE ÁUDIO DE VÍDEO ====================

def encontrar_ffmpeg():
    """Procura ffmpeg no PATH ou via pacote imageio-ffmpeg."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def extrair_audio_de_video(caminho_video, lang="pt-BR"):
    """Extrai o áudio de um arquivo de vídeo (.mp4, .mkv, .avi, .mov, .webm) para .mp3."""
    if not os.path.exists(caminho_video):
        print(f"  {Colors.RED}[ERRO] File not found: {caminho_video}{Colors.RESET}")
        return None

    ffmpeg_exe = encontrar_ffmpeg()
    if not ffmpeg_exe:
        print(f"\n  {Colors.RED}[!] {t(lang, 'video_no_ffmpeg')}{Colors.RESET}\n")
        return None

    pasta_destino = os.path.dirname(caminho_video)
    nome_base = os.path.splitext(os.path.basename(caminho_video))[0]
    caminho_mp3 = os.path.join(pasta_destino, f"{nome_base}_audio.mp3")

    print(f"\n  {Colors.CYAN}[>>] {os.path.basename(caminho_video)} -> {os.path.basename(caminho_mp3)}{Colors.RESET}")
    try:
        cmd = [
            ffmpeg_exe, "-y", "-i", caminho_video,
            "-vn", "-acodec", "libmp3lame", "-q:a", "2",
            caminho_mp3
        ]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        print(f"  {Colors.GREEN}[OK] {t(lang, 'saved_file')}: {os.path.basename(caminho_mp3)}{Colors.RESET}")
        return caminho_mp3
    except Exception as e:
        print(f"  {Colors.RED}[ERRO] {e}{Colors.RESET}")
        return None


# ==================== MANOBRA GOOGLE NMT ====================

def _traduzir_gtx(texto, sl, tl, timeout=15):
    """Requisição direta ao endpoint neural do Google Tradutor (sem chave API)."""
    data = urllib.parse.urlencode({
        'client': 'gtx',
        'sl': sl,
        'tl': tl,
        'dt': 't',
        'q': texto
    }).encode('utf-8')

    req = urllib.request.Request(
        'https://translate.googleapis.com/translate_a/single',
        data=data,
        headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
            'Content-Type': 'application/x-www-form-urlencoded;charset=utf-8'
        }
    )

    with urllib.request.urlopen(req, timeout=timeout) as resp:
        res = json.loads(resp.read().decode('utf-8'))
        return ''.join(x[0] for x in res[0] if x and x[0])


def restaurar_sintaxe_e_pontuacao_google(frase_ou_texto, sl="pt", pivot="en"):
    """
    MANOBRA GOOGLE NMT (Multilíngue):
    Converte fala bruta em texto pontuado e gramaticalmente coerente
    no idioma de origem usando roundtrip via idioma pivot.
    """
    if not frase_ou_texto or not frase_ou_texto.strip():
        return ""

    texto_limpo = frase_ou_texto.strip()
    try:
        intermediario = _traduzir_gtx(texto_limpo, sl, pivot)
        restaurado = _traduzir_gtx(intermediario, pivot, sl).strip()
        if restaurado:
            if sl not in ("ja", "zh-CN", "ko"):
                restaurado = restaurado[0].upper() + restaurado[1:]
                if restaurado[-1] not in ".!?:;。！？":
                    restaurado += "."
            return restaurado
    except Exception:
        pass

    texto_fallback = texto_limpo
    if sl not in ("ja", "zh-CN", "ko"):
        texto_fallback = texto_fallback[0].upper() + texto_fallback[1:]
        if texto_fallback[-1] not in ".!?:;。！？":
            texto_fallback += "."
    return texto_fallback


# ==================== SEGMENTAÇÃO INTELIGENTE (VAD) ====================

def detectar_segmentos_de_fala(dados_audio, samplerate, limiar_energia=0.015, min_silencio_seg=0.65, max_duracao_bloco=25.0):
    win_samples = int(0.1 * samplerate)
    min_sil_samples = int(min_silencio_seg * samplerate)
    max_chunk_samples = int(max_duracao_bloco * samplerate)

    segmentos = []
    inicio = None
    sil_count = 0

    for i in range(0, len(dados_audio), win_samples):
        bloco = dados_audio[i:i + win_samples]
        ativo = np.max(np.abs(bloco)) >= limiar_energia

        if ativo:
            if inicio is None:
                inicio = max(0, i - int(0.15 * samplerate))
            sil_count = 0
            if (i - inicio) >= max_chunk_samples:
                segmentos.append((inicio, i))
                inicio = i
                sil_count = 0
        else:
            if inicio is not None:
                sil_count += len(bloco)
                if sil_count >= min_sil_samples:
                    fim = min(len(dados_audio), i)
                    if (fim - inicio) > int(0.4 * samplerate):
                        segmentos.append((inicio, fim))
                    inicio = None
                    sil_count = 0

    if inicio is not None and (len(dados_audio) - inicio) > int(0.4 * samplerate):
        segmentos.append((inicio, len(dados_audio)))

    if not segmentos:
        bloco_padrao = int(20.0 * samplerate)
        for p in range(0, len(dados_audio), bloco_padrao):
            fim = min(len(dados_audio), p + bloco_padrao)
            if (fim - p) > int(0.5 * samplerate):
                segmentos.append((p, fim))

    return segmentos


# ==================== TRANSCRIÇÃO PRINCIPAL (10 IDIOMAS) ====================

def transcrever_audio(caminho_audio, salvar_txt=True, aplicar_correcao_google=True, lang="pt-BR"):
    if not os.path.exists(caminho_audio):
        print(f"  {Colors.RED}[ERRO] {caminho_audio}{Colors.RESET}")
        return None

    info = get_lang_info(lang)
    stt_code = info["stt_code"]
    nmt_sl = info["nmt_sl"]
    nmt_pivot = info["nmt_pivot"]

    agora = datetime.datetime.now()
    inicio = time.time()

    largura = 74
    print()
    print(f"{Colors.CYAN}╔{'═' * largura}╗")
    tit = f"  STUDIOVOX - {t(lang, 'tr_title')}"
    print(f"║{Colors.BOLD}{Colors.WHITE}{tit:<{largura}}{Colors.RESET}{Colors.CYAN}║")
    print(f"╚{'═' * largura}╝{Colors.RESET}")
    print(f"  {Colors.GRAY}[{t(lang, 'session_label')}]{Colors.RESET} {agora.strftime('%d/%m/%Y %H:%M:%S')} | {t(lang, 'lang_label')}: {info['flag']} {info['name']}")
    print(f"  {Colors.YELLOW}[*]{Colors.RESET} {os.path.basename(caminho_audio)}")

    try:
        dados_audio, samplerate = sf.read(caminho_audio)
    except Exception as e:
        print(f"  {Colors.RED}[ERRO] {e}{Colors.RESET}")
        return None

    if len(dados_audio.shape) > 1 and dados_audio.shape[1] > 1:
        dados_audio = np.mean(dados_audio, axis=1)

    duracao_total = len(dados_audio) / samplerate

    # ETAPA 1/3: VAD
    desenhar_etapa_transcricao(1, 3, t(lang, "tr_s1"), t(lang, "tr_s1_sub"))
    segmentos = detectar_segmentos_de_fala(dados_audio, samplerate)
    total_blocos = len(segmentos)
    print(f"  • {duracao_total:.1f}s (~{duracao_total/60:.1f} min) | {samplerate} Hz | {total_blocos} segments")

    # ETAPA 2/3: STT
    desenhar_etapa_transcricao(2, 3, t(lang, "tr_s2"), t(lang, "tr_s2_sub", lang=info["short"]))
    recognizer = sr.Recognizer()
    frases_brutas = []

    for idx, (ini, fim) in enumerate(segmentos, 1):
        bloco_samples = dados_audio[ini:fim]
        if np.max(np.abs(bloco_samples)) < 0.005:
            continue

        barra = barra_progresso_transcricao(idx, total_blocos)
        print(f"  {barra} [{idx:02d}/{total_blocos:02d}]", end=" ", flush=True)

        wav_io = io.BytesIO()
        sf.write(wav_io, bloco_samples, samplerate, format='WAV')
        wav_io.seek(0)

        try:
            with sr.AudioFile(wav_io) as source:
                audio_data = recognizer.record(source)
            texto_reconhecido = recognizer.recognize_google(audio_data, language=stt_code)
            if texto_reconhecido and texto_reconhecido.strip():
                frases_brutas.append(texto_reconhecido.strip())
                resumo = texto_reconhecido.strip()[:36] + ("..." if len(texto_reconhecido.strip()) > 36 else "")
                print(f"{Colors.GREEN}[OK]{Colors.RESET} {Colors.GRAY}\"{resumo}\"{Colors.RESET}")
            else:
                print(f"{Colors.GRAY}[...]{Colors.RESET}")
        except sr.UnknownValueError:
            print(f"{Colors.GRAY}[...]{Colors.RESET}")
        except Exception as e:
            print(f"{Colors.RED}[{e}]{Colors.RESET}")

    if not frases_brutas:
        print(f"\n  {Colors.RED}[!] {t(lang, 'tr_none')}{Colors.RESET}")
        return None

    # ETAPA 3/3: Google NMT
    desenhar_etapa_transcricao(3, 3, t(lang, "tr_s3"), t(lang, "tr_s3_sub"))
    frases_lapidadas = []
    if aplicar_correcao_google:
        total_frases = len(frases_brutas)
        for i, f in enumerate(frases_brutas, 1):
            barra = barra_progresso_transcricao(i, total_frases)
            print(f"  {barra} [{i:02d}/{total_frases:02d}]", end=" ", flush=True)
            corrigida = restaurar_sintaxe_e_pontuacao_google(f, sl=nmt_sl, pivot=nmt_pivot)
            frases_lapidadas.append(corrigida)
            print(f"{Colors.GREEN}[OK]{Colors.RESET}")
    else:
        frases_lapidadas = [f for f in frases_brutas]

    texto_final = "\n".join(frases_lapidadas).strip()
    duracao_proc = time.time() - inicio
    total_palavras = sum(len(f.split()) for f in frases_lapidadas)

    caminho_txt = None
    if salvar_txt:
        pasta_destino = os.path.dirname(caminho_audio)
        nome_base = os.path.splitext(os.path.basename(caminho_audio))[0]
        caminho_txt = os.path.join(pasta_destino, f"{nome_base}_transcricao.txt")

        try:
            with open(caminho_txt, "w", encoding="utf-8") as f:
                f.write("# ============================================================\n")
                f.write(f"#  STUDIOVOX 1.0 — {info['short']} ({info['name']})\n")
                f.write(f"#  Date   : {agora.strftime('%d/%m/%Y %H:%M:%S')}\n")
                f.write(f"#  Audio  : {os.path.basename(caminho_audio)}\n")
                f.write(f"#  Length : {duracao_total:.1f}s ({duracao_total/60:.1f} min)\n")
                f.write(f"#  Words  : {total_palavras} | Lines: {len(frases_lapidadas)}\n")
                f.write("# ============================================================\n\n")
                f.write(texto_final + "\n")
        except Exception as e:
            print(f"  {Colors.RED}[ERRO] {e}{Colors.RESET}")
            caminho_txt = None

    print()
    print(f"{Colors.GREEN}╔{'═' * largura}╗")
    msg_done = f"  [OK] {t(lang, 'tr_done', sec=duracao_proc)}"
    print(f"║{msg_done:<{largura}}║")
    print(f"╚{'═' * largura}╝{Colors.RESET}")
    print(f"  {Colors.YELLOW}[STATS] {len(frases_lapidadas)} lines | {total_palavras} {t(lang, 'words').lower()} | {duracao_total:.1f}s{Colors.RESET}")
    print()
    print(f"  {Colors.CYAN}--- {t(lang, 'tr_preview')} ---{Colors.RESET}")

    max_amostra = 2
    for linha in frases_lapidadas[:max_amostra]:
        print(f"  {Colors.WHITE}\"{linha}\"{Colors.RESET}")

    if len(frases_lapidadas) > max_amostra:
        restantes = len(frases_lapidadas) - max_amostra
        print(f"  {Colors.YELLOW}{t(lang, 'tr_more', n=restantes)}{Colors.RESET}")
    print(f"  {Colors.CYAN}{'─' * 58}{Colors.RESET}")

    if caminho_txt:
        print()
        print(f"  {Colors.YELLOW}[ARQUIVO] {t(lang, 'saved_file')}:{Colors.RESET} {os.path.basename(caminho_txt)}")
        print(f"  {Colors.YELLOW}[LOCAL]   {t(lang, 'location')}:{Colors.RESET} {os.path.abspath(caminho_txt)}")
        print()
        try:
            resp = input(f"  {Colors.YELLOW}{t(lang, 'tr_open')}{Colors.RESET} ").strip().lower()
            if resp in ["s", "sim", "y", "yes", "o", "oui", "j", "ja", "д", "да", ""]:
                try:
                    os.startfile(caminho_txt)
                except Exception:
                    subprocess.Popen(["notepad", caminho_txt])
        except (EOFError, KeyboardInterrupt):
            pass

    return texto_final


if __name__ == "__main__":
    if len(sys.argv) > 1:
        caminho = sys.argv[1]
        if not os.path.isabs(caminho):
            caminho = os.path.join(os.getcwd(), caminho)
        lang_arg = sys.argv[2] if len(sys.argv) > 2 else "pt-BR"
        transcrever_audio(caminho, lang=lang_arg)
