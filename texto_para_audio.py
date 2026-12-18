# ============================================================
#  STUDIOVOX 1.0 — MULTILINGUAL VOICE, DIRECTOR & TRANSCRIPTION
#  10 Languages | 5 Free TTS Engines | Audio & Video Support
# ============================================================

import asyncio
import sys
import os
import re
import time
import datetime
import subprocess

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
except ImportError:
    print(f"\n{Colors.YELLOW}[*] Installing required packages ({sys.executable})...{Colors.RESET}")
    pasta_raiz = os.path.dirname(os.path.abspath(__file__))
    req_file = os.path.join(pasta_raiz, "requirements.txt")
    if os.path.exists(req_file):
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", req_file])
    else:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install",
            "numpy", "soundfile", "edge-tts", "SpeechRecognition", "gTTS", "pyttsx3", "kokoro-onnx", "piper-tts", "pymupdf", "pypdf"
        ])
    import numpy as np
    import soundfile as sf

from i18n import t, get_lang_info, escolher_idioma_inicial
from diretor import (
    RoteiroParser,
    SegmentoFala,
    SegmentoSilencio,
    gerar_buffer_silencio,
    mesclar_segmentos_audio
)
from transcritor import transcrever_audio, extrair_audio_de_video

# ==================== DETECÇÃO DOS 5 MOTORES ====================
EDGE_TTS_DISPONIVEL = False
KOKORO_DISPONIVEL = False
GTTS_DISPONIVEL = False
PYTTSX3_DISPONIVEL = False
PIPER_DISPONIVEL = False

try:
    import edge_tts
    EDGE_TTS_DISPONIVEL = True
except ImportError:
    pass

try:
    from gtts import gTTS
    GTTS_DISPONIVEL = True
except ImportError:
    pass

try:
    import pyttsx3
    PYTTSX3_DISPONIVEL = True
except ImportError:
    pass

try:
    from piper import PiperVoice
    PIPER_DISPONIVEL = True
except ImportError:
    pass

try:
    from kokoro_onnx import Kokoro

    def _patched_create_audio(self, phonemes, voice, speed):
        tokens = self.tokenizer.tokenize(phonemes)
        if len(tokens) > 510:
            tokens = tokens[:510]
        voice_style = voice[len(tokens)]
        tokens = [[0, *tokens, 0]]
        if "input_ids" in [i.name for i in self.sess.get_inputs()]:
            inputs = {
                "input_ids": np.array(tokens, dtype=np.int64),
                "style": np.array(voice_style, dtype=np.float32),
                "speed": np.array([speed], dtype=np.float32),
            }
        else:
            inputs = {
                "tokens": tokens,
                "style": voice_style,
                "speed": np.ones(1, dtype=np.float32) * speed,
            }
        audio = self.sess.run(None, inputs)[0]
        return audio, 24000

    Kokoro._create_audio = _patched_create_audio
    KOKORO_DISPONIVEL = True
except ImportError:
    pass


# ==================== LOCALIZAÇÃO DE MODELOS ====================
PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))

def obter_caminho_modelo(nome_arquivo):
    caminho_sub = os.path.join(PASTA_PROJETO, "models", nome_arquivo)
    if os.path.exists(caminho_sub):
        return caminho_sub
    caminho_raiz = os.path.join(PASTA_PROJETO, nome_arquivo)
    if os.path.exists(caminho_raiz):
        return caminho_raiz
    return caminho_sub

KOKORO_MODELO_PATH = obter_caminho_modelo("kokoro-v1.0.onnx")
KOKORO_VOZES_PATH = obter_caminho_modelo("voices-v1.0.bin")
PIPER_MODELO_PATH = obter_caminho_modelo("pt_BR-faber-medium.onnx")
PIPER_CONFIG_PATH = obter_caminho_modelo("pt_BR-faber-medium.onnx.json")

TAMANHO_MAXIMO_BLOCO = 800
VIDEO_EXTS = {".mp4", ".mkv", ".avi", ".mov", ".webm"}
AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}


# ==================== UTILITÁRIOS VISUAIS ====================

def desenhar_etapa(lang, numero, total, titulo, subtitulo=""):
    largura = 74
    print()
    print(f"{Colors.CYAN}╔{'═' * largura}╗{Colors.RESET}")
    linha_tit = f"  [{t(lang, 'step_label')} {numero}/{total}] {titulo}"
    print(f"{Colors.CYAN}║{Colors.BOLD}{Colors.WHITE}{linha_tit:<{largura}}{Colors.RESET}{Colors.CYAN}║{Colors.RESET}")
    if subtitulo:
        linha_sub = f"  {subtitulo}"
        print(f"{Colors.CYAN}║{Colors.YELLOW}{linha_sub:<{largura}}{Colors.RESET}{Colors.CYAN}║{Colors.RESET}")
    print(f"{Colors.CYAN}╚{'═' * largura}╝{Colors.RESET}")
    print()


def barra_progresso(atual, total, largura=16):
    pct = (atual / total) if total > 0 else 1.0
    preenchido = int(largura * pct)
    vazio = largura - preenchido
    return f"{Colors.GREEN}[{'#' * preenchido}{'-' * vazio}]{Colors.RESET} {Colors.WHITE}{int(pct * 100):3d}%{Colors.RESET}"


def mostrar_banner(lang):
    info = get_lang_info(lang)
    agora = datetime.datetime.now()
    data_str = agora.strftime("%d/%m/%Y")
    hora_str = agora.strftime("%H:%M:%S")
    largura = 74

    print()
    print(f"{Colors.CYAN}╔{'═' * largura}╗")
    print(f"║  STUDIOVOX 1.0 - MULTILINGUAL VOICE & TRANSCRIPTION STUDIO               ║")
    sub = f"      {t(lang, 'banner_sub')}"
    print(f"║{sub:<{largura}}║")
    print(f"╚{'═' * largura}╝{Colors.RESET}")
    print(f"  {Colors.GRAY}[{t(lang, 'session_label')}]{Colors.RESET} {data_str} {hora_str} | {t(lang, 'lang_label')}: {info['flag']} {info['name']} | {t(lang, 'root_label')}: {PASTA_PROJETO}")
    print(f"{Colors.CYAN}{'─' * (largura + 2)}{Colors.RESET}")
    print(f"  {Colors.YELLOW}{t(lang, 'engines_status')}{Colors.RESET}")

    kokoro_ok = KOKORO_DISPONIVEL and os.path.exists(KOKORO_MODELO_PATH) and os.path.exists(KOKORO_VOZES_PATH) and bool(info.get("kokoro_lang"))
    piper_ok = PIPER_DISPONIVEL and os.path.exists(PIPER_MODELO_PATH) and os.path.exists(PIPER_CONFIG_PATH) and lang == "pt-BR"

    st_edge = f"{Colors.GREEN}OK{Colors.RESET}" if EDGE_TTS_DISPONIVEL else f"{Colors.RED}XX{Colors.RESET}"
    st_kok = f"{Colors.GREEN}OK{Colors.RESET}" if kokoro_ok else f"{Colors.GRAY}--{Colors.RESET}"
    st_pip = f"{Colors.GREEN}OK{Colors.RESET}" if piper_ok else f"{Colors.GRAY}--{Colors.RESET}"
    st_gtts = f"{Colors.GREEN}OK{Colors.RESET}" if GTTS_DISPONIVEL else f"{Colors.RED}XX{Colors.RESET}"
    st_sapi = f"{Colors.GREEN}OK{Colors.RESET}" if PYTTSX3_DISPONIVEL else f"{Colors.RED}XX{Colors.RESET}"

    print(f"    1. [{st_edge}] Edge TTS      (Microsoft Neural Online)  — 9.2/10 [{t(lang, 'active') if EDGE_TTS_DISPONIVEL else t(lang, 'inactive')}]")
    print(f"    2. [{st_kok}] Kokoro TTS    (Local AI Offline 24kHz)   — 8.8/10 [{t(lang, 'active') if kokoro_ok else t(lang, 'lang_unsupported') if not info.get('kokoro_lang') else t(lang, 'model_missing')}]")
    print(f"    3. [{st_pip}] Piper TTS     (Local Neural ~60MB)       — 7.5/10 [{t(lang, 'active') if piper_ok else t(lang, 'lang_unsupported') if lang != 'pt-BR' else t(lang, 'model_missing')}]")
    print(f"    4. [{st_gtts}] Google TTS    (gTTS Online)              — 6.5/10 [{t(lang, 'active') if GTTS_DISPONIVEL else t(lang, 'inactive')}]")
    print(f"    5. [{st_sapi}] Windows SAPI5 (Native Offline 0ms)       — 5.5/10 [{t(lang, 'active') if PYTTSX3_DISPONIVEL else t(lang, 'inactive')}]")
    print(f"{Colors.CYAN}{'═' * (largura + 2)}{Colors.RESET}")


# ==================== MANIPULAÇÃO DE TEXTO E ARQUIVOS ====================

def limpar_texto_para_sintese(texto):
    if not texto:
        return ""
    texto = re.sub(r'(\w+)-\s*\n\s*(\w+)', r'\1\2', texto)
    texto = re.sub(r'\n{3,}', '\n\n', texto)
    texto = re.sub(r'[ \t]+', ' ', texto)
    return texto.strip()


def ler_arquivo(caminho):
    if not os.path.exists(caminho):
        return None
    ext = os.path.splitext(caminho)[1].lower()
    if ext == ".pdf":
        try:
            import pymupdf
            doc = pymupdf.open(caminho)
            texto = "\n".join(page.get_text() for page in doc)
            if texto.strip():
                return limpar_texto_para_sintese(texto)
        except Exception:
            pass
        try:
            import pypdf
            reader = pypdf.PdfReader(caminho)
            texto = "\n".join(p.extract_text() or "" for p in reader.pages)
            if texto.strip():
                return limpar_texto_para_sintese(texto)
        except Exception:
            return None

    for enc in ["utf-8", "utf-8-sig", "latin-1", "cp1252", "iso-8859-1"]:
        try:
            with open(caminho, "r", encoding=enc) as f:
                return limpar_texto_para_sintese(f.read())
        except (UnicodeDecodeError, UnicodeError):
            continue
    return None


def gerar_nome_saida(arquivo_texto, extensao=".mp3"):
    pasta_destino = os.path.dirname(arquivo_texto)
    nome_base = os.path.splitext(os.path.basename(arquivo_texto))[0]
    arquivo_saida = os.path.join(pasta_destino, nome_base + extensao)
    if not os.path.exists(arquivo_saida):
        return arquivo_saida
    try:
        os.remove(arquivo_saida)
        return arquivo_saida
    except PermissionError:
        pass
    contador = 2
    while True:
        arquivo_saida = os.path.join(pasta_destino, f"{nome_base} ({contador}){extensao}")
        if not os.path.exists(arquivo_saida):
            return arquivo_saida
        try:
            os.remove(arquivo_saida)
            return arquivo_saida
        except PermissionError:
            contador += 1
            if contador > 100:
                ts = datetime.datetime.now().strftime("%H%M%S")
                return os.path.join(pasta_destino, f"{nome_base}_{ts}{extensao}")


def dividir_texto(texto, tamanho_max=TAMANHO_MAXIMO_BLOCO):
    texto = limpar_texto_para_sintese(texto)
    if len(texto) <= tamanho_max:
        return [texto] if texto else []
    blocos = []
    bloco_atual = ""
    for paragrafo in texto.split('\n'):
        paragrafo = paragrafo.strip()
        if not paragrafo:
            continue
        if len(bloco_atual) + len(paragrafo) + 2 <= tamanho_max:
            bloco_atual = (bloco_atual + "\n\n" + paragrafo).strip()
        else:
            if bloco_atual:
                blocos.append(bloco_atual)
                bloco_atual = ""
            if len(paragrafo) <= tamanho_max:
                bloco_atual = paragrafo
            else:
                sentencas = re.split(r'(?<=[.!?…。！？])\s+', paragrafo)
                sub_bloco = ""
                for s in sentencas:
                    s = s.strip()
                    if not s:
                        continue
                    if len(sub_bloco) + len(s) + 1 <= tamanho_max:
                        sub_bloco = (sub_bloco + " " + s).strip()
                    else:
                        if sub_bloco:
                            blocos.append(sub_bloco)
                        sub_bloco = s
                if sub_bloco:
                    bloco_atual = sub_bloco
    if bloco_atual:
        blocos.append(bloco_atual)
    return blocos


# ==================== SÍNTESE MULTI-MOTOR ====================

async def sintetizar_fala_bloco(texto, voz, motor, velocidade=1.0, tom="+0Hz", kokoro_inst=None, piper_inst=None, lang="pt-BR"):
    info = get_lang_info(lang)
    voz_lower = str(voz).lower()
    if "sapi" in voz_lower or voz_lower == "maria":
        motor = "sapi"
    elif "piper" in voz_lower or voz_lower == "faber":
        motor = "piper"
    elif "gtts" in voz_lower or voz_lower == "google":
        motor = "gtts"

    if motor == "edge":
        diff = int((velocidade - 1.0) * 100)
        taxa_str = f"{diff:+d}%" if diff != 0 else "+0%"
        temp_file = os.path.join(PASTA_PROJETO, f"_temp_edge_{int(time.time()*1000)%100000}.mp3")
        try:
            default_voice = info["edge_voices"]["1"]["id"]
            v_id = voz if "Neural" in str(voz) else default_voice
            comm = edge_tts.Communicate(texto, v_id, rate=taxa_str, pitch=tom)
            await comm.save(temp_file)
            dados, sr = sf.read(temp_file)
            return dados.astype(np.float32), sr
        finally:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except Exception:
                    pass

    elif motor == "kokoro":
        kokoro_lang = info.get("kokoro_lang") or "en-us"
        v_id = voz if voz and "_" in str(voz) else list(info["kokoro_voices"].values())[0]["id"]
        samples, sr = kokoro_inst.create(texto, voice=v_id, speed=velocidade, lang=kokoro_lang)
        return samples.astype(np.float32), sr

    elif motor == "piper":
        samples = [chunk.audio_float_array for chunk in piper_inst.synthesize(texto)]
        if samples:
            return np.concatenate(samples).astype(np.float32), piper_inst.config.sample_rate
        return np.zeros(int(0.5 * 22050), dtype=np.float32), 22050

    elif motor == "gtts":
        temp_file = os.path.join(PASTA_PROJETO, f"_temp_gtts_{int(time.time()*1000)%100000}.mp3")
        try:
            tts = gTTS(text=texto, lang=info["gtts_lang"], tld=info["gtts_tld"], slow=(velocidade < 0.9))
            tts.save(temp_file)
            dados, sr = sf.read(temp_file)
            return dados.astype(np.float32), sr
        finally:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except Exception:
                    pass

    elif motor == "sapi":
        temp_file = os.path.join(PASTA_PROJETO, f"_temp_sapi_{int(time.time()*1000)%100000}.wav")
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', int(180 * velocidade))
            engine.save_to_file(texto, temp_file)
            engine.runAndWait()
            dados, sr = sf.read(temp_file)
            return dados.astype(np.float32), sr
        finally:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except Exception:
                    pass

    return np.zeros(int(1.0 * 24000), dtype=np.float32), 24000


# ==================== PROCESSAMENTO & RENDERIZAÇÃO ====================

async def processar(arquivo_texto, motor, voz, velocidade=1.0, lang="pt-BR"):
    if not os.path.exists(arquivo_texto):
        print(f"  {Colors.RED}[ERRO] {arquivo_texto}{Colors.RESET}")
        return None

    texto = ler_arquivo(arquivo_texto)
    if not texto or not texto.strip():
        print(f"  {Colors.RED}[ERRO] Empty file.{Colors.RESET}")
        return None

    parser = RoteiroParser(voz_padrao=voz, velocidade_padrao=velocidade)
    timeline = parser.analisar(texto)
    tem_diretivas = any(isinstance(item, SegmentoSilencio) or (isinstance(item, SegmentoFala) and item.voz != voz) for item in timeline)

    total_fala = sum(len(item.texto) for item in timeline if isinstance(item, SegmentoFala))
    total_palavras = sum(len(item.texto.split()) for item in timeline if isinstance(item, SegmentoFala))
    total_silencio = sum(item.segundos for item in timeline if isinstance(item, SegmentoSilencio))
    tempo_est = (total_palavras / (150 * velocidade)) + (total_silencio / 60)

    largura = 74
    print()
    print(f"{Colors.CYAN}╔{'═' * largura}╗")
    tit = f"  [OK] {t(lang, 'prod_title')}"
    print(f"║{Colors.BOLD}{Colors.WHITE}{tit:<{largura}}{Colors.RESET}{Colors.CYAN}║")
    sub = f"  {os.path.basename(arquivo_texto)} | {motor.upper()} | {velocidade:.2f}x | {lang}"
    print(f"║{Colors.YELLOW}{sub:<{largura}}{Colors.RESET}{Colors.CYAN}║")
    print(f"╚{'═' * largura}╝{Colors.RESET}")
    print(f"  {Colors.YELLOW}[*] {t(lang, 'analysis')}:{Colors.RESET}")
    print(f"     • {t(lang, 'chars')}: {total_fala} | {t(lang, 'words')}: {total_palavras} | {t(lang, 'pauses')}: {total_silencio:.1f}s")
    print(f"     • {t(lang, 'est_dur')}: ~{tempo_est:.1f} min | {t(lang, 'mode_director') if tem_diretivas else t(lang, 'mode_linear')}")
    print()

    extensao = ".wav" if motor in ["kokoro", "sapi", "piper"] else ".mp3"
    arquivo_saida = gerar_nome_saida(arquivo_texto, extensao)

    kokoro_inst = None
    if motor == "kokoro" and KOKORO_DISPONIVEL and os.path.exists(KOKORO_MODELO_PATH) and os.path.exists(KOKORO_VOZES_PATH):
        kokoro_inst = Kokoro(KOKORO_MODELO_PATH, KOKORO_VOZES_PATH)

    piper_inst = None
    if motor == "piper" and PIPER_DISPONIVEL and os.path.exists(PIPER_MODELO_PATH) and os.path.exists(PIPER_CONFIG_PATH):
        piper_inst = PiperVoice.load(PIPER_MODELO_PATH, PIPER_CONFIG_PATH)

    elementos = []
    for item in timeline:
        if isinstance(item, SegmentoSilencio):
            elementos.append(item)
        elif isinstance(item, SegmentoFala):
            for sub in dividir_texto(item.texto):
                elementos.append(SegmentoFala(texto=sub, voz=item.voz, velocidade=item.velocidade, tom=item.tom))

    buffers_finais = []
    sr_final = 24000
    inicio_t = time.time()
    total_itens = len(elementos)

    print(f"  {Colors.YELLOW}>> {t(lang, 'rendering')}{Colors.RESET}")
    for i, item in enumerate(elementos, 1):
        barra = barra_progresso(i, total_itens)
        if isinstance(item, SegmentoSilencio):
            print(f"     {barra} [{i:02d}/{total_itens:02d}] {Colors.GRAY}[{item.segundos:.1f}s]{Colors.RESET}")
            buffers_finais.append(gerar_buffer_silencio(item.segundos, sr_final))
        else:
            previa = item.texto[:30] + ("..." if len(item.texto) > 30 else "")
            print(f"     {barra} [{i:02d}/{total_itens:02d}] {Colors.MAGENTA}\"{previa}\"{Colors.RESET}...", end=" ", flush=True)
            audio_buf, sr = await sintetizar_fala_bloco(item.texto, item.voz, motor, item.velocidade, item.tom, kokoro_inst, piper_inst, lang=lang)
            buffers_finais.append(audio_buf)
            sr_final = sr
            print(f"{Colors.GREEN}[OK]{Colors.RESET}")

    print(f"\n  {Colors.CYAN}[>>] {t(lang, 'consolidating')}{Colors.RESET}")
    audio_completo = mesclar_segmentos_audio(buffers_finais, sr_final)
    sf.write(arquivo_saida, audio_completo, sr_final, format=("MP3" if extensao == ".mp3" else "WAV"))

    duracao_total = time.time() - inicio_t
    tamanho_mb = os.path.getsize(arquivo_saida) / (1024 * 1024)
    dur_audio = len(audio_completo) / sr_final

    print()
    print(f"{Colors.GREEN}╔{'═' * largura}╗")
    msg = f"  [OK] {t(lang, 'done_title', sec=duracao_total)}"
    print(f"║{msg:<{largura}}║")
    print(f"╚{'═' * largura}╝{Colors.RESET}")
    print(f"  {Colors.YELLOW}[ARQUIVO] {t(lang, 'saved_file')}:{Colors.RESET} {os.path.basename(arquivo_saida)} ({tamanho_mb:.1f} MB)")
    print(f"  {Colors.YELLOW}[DURAÇÃO] {t(lang, 'final_dur')}:{Colors.RESET} {dur_audio:.1f}s (~{dur_audio/60:.1f} min)")
    print(f"  {Colors.YELLOW}[LOCAL]   {t(lang, 'location')}:{Colors.RESET} {os.path.abspath(arquivo_saida)}")
    return arquivo_saida


# ==================== AÇÕES RÁPIDAS ====================

def digitar_texto_interativo(pasta_raiz, lang):
    desenhar_etapa(lang, "1.1", 4, t(lang, "type_title"), t(lang, "type_sub"))
    linhas = []
    while True:
        try:
            linha = input("  > ")
            if linha.strip().upper() == "FIM":
                break
            if not linha and linhas and not linhas[-1]:
                break
            linhas.append(linha)
        except (EOFError, KeyboardInterrupt):
            break
    texto = "\n".join(linhas).strip()
    if not texto:
        return None
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    caminho = os.path.join(pasta_raiz, f"Texto_Digitado_{ts}.txt")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(texto)
    return caminho


def criar_roteiro_exemplo(pasta_raiz):
    caminho = os.path.join(pasta_raiz, "exemplo_roteiro_diretor.txt")
    conteudo = (
        "[inicio: 1.0s]\n"
        "[voz: francisca] Olá! Este é o StudioVox 1.0 em modo Diretor multi-vozes.\n"
        "[pausa: 0.8s]\n"
        "[voz: andrew] Now switching smoothly to English with neural intonation!\n"
        "[pausa: 0.8s]\n"
        "[voz: antonio] E voltando para o português com controle total de pausas e ritmo.\n"
        "[fim: 1.0s]\n"
    )
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)
    return caminho


# ==================== WIZARD INTERATIVO (ETAPAS 1–4) ====================

def listar_arquivos(pasta_raiz):
    textos, audios, videos = [], [], []
    for f in os.listdir(pasta_raiz):
        if f.startswith("_temp_"):
            continue
        ext = os.path.splitext(f)[1].lower()
        caminho = os.path.join(pasta_raiz, f)
        if os.path.isfile(caminho):
            if ext in (".txt", ".pdf"):
                textos.append(caminho)
            elif ext in AUDIO_EXTS:
                audios.append(caminho)
            elif ext in VIDEO_EXTS:
                videos.append(caminho)
    textos.sort()
    audios.sort()
    videos.sort()
    return textos, audios, videos


def escolher_conteudo_ou_operacao(pasta_raiz, lang):
    textos, audios, videos = listar_arquivos(pasta_raiz)
    desenhar_etapa(lang, 1, 4, t(lang, "step1_title"), t(lang, "step1_sub"))

    idx = 1
    mapa = {}

    print(f"  {Colors.CYAN}--- {t(lang, 'sec_texts')} ---{Colors.RESET}")
    if textos:
        for arq in textos:
            tam = os.path.getsize(arq)
            tam_str = f"{tam/1024:.1f} KB" if tam >= 1024 else f"{tam} B"
            pad = f" {Colors.GREEN}{t(lang, 'default_tag')}{Colors.RESET}" if idx == 1 else ""
            print(f"    {Colors.BOLD}{idx:2d}.{Colors.RESET} {Colors.MAGENTA}[TXT]{Colors.RESET}  {os.path.basename(arq):<38} ({tam_str}){pad}")
            mapa[str(idx)] = ("converter", arq)
            idx += 1
    else:
        print(f"    {Colors.GRAY}{t(lang, 'none_texts')}{Colors.RESET}")

    print(f"\n  {Colors.CYAN}--- {t(lang, 'sec_audios')} ---{Colors.RESET}")
    if audios:
        for arq in audios:
            tam_mb = os.path.getsize(arq) / (1024 * 1024)
            pad = f" {Colors.GREEN}{t(lang, 'default_tag')}{Colors.RESET}" if idx == 1 else ""
            print(f"    {Colors.BOLD}{idx:2d}.{Colors.RESET} {Colors.BLUE}[AUD]{Colors.RESET}  {os.path.basename(arq):<38} ({tam_mb:.1f} MB){pad}")
            mapa[str(idx)] = ("transcrever", arq)
            idx += 1
    else:
        print(f"    {Colors.GRAY}{t(lang, 'none_audios')}{Colors.RESET}")

    print(f"\n  {Colors.CYAN}--- {t(lang, 'sec_videos')} ---{Colors.RESET}")
    if videos:
        for arq in videos:
            tam_mb = os.path.getsize(arq) / (1024 * 1024)
            print(f"    {Colors.BOLD}{idx:2d}.{Colors.RESET} {Colors.YELLOW}[VID]{Colors.RESET}  {os.path.basename(arq):<38} ({tam_mb:.1f} MB)")
            mapa[str(idx)] = ("video", arq)
            idx += 1
    else:
        print(f"    {Colors.GRAY}{t(lang, 'none_videos')}{Colors.RESET}")

    print(f"\n  {Colors.CYAN}--- {t(lang, 'sec_actions')} ---{Colors.RESET}")
    print(f"    {Colors.BOLD} D.{Colors.RESET} {Colors.YELLOW}{t(lang, 'act_digit')}{Colors.RESET}")
    print(f"    {Colors.BOLD} R.{Colors.RESET} {Colors.YELLOW}{t(lang, 'act_script')}{Colors.RESET}")
    print(f"    {Colors.BOLD} L.{Colors.RESET} {Colors.CYAN}{t(lang, 'act_lang')}{Colors.RESET}")
    print(f"    {Colors.BOLD} A.{Colors.RESET} {Colors.YELLOW}{t(lang, 'act_refresh')}{Colors.RESET}")
    print(f"    {Colors.BOLD} S.{Colors.RESET} {Colors.RED}{t(lang, 'act_exit')}{Colors.RESET}")
    print()

    while True:
        try:
            resp = input(f"  {Colors.YELLOW}{t(lang, 'prompt_step1')}{Colors.RESET} ").strip().lower()
            if not resp:
                return mapa.get("1", ("digitar", None))
            if resp in ("s", "exit", "0"):
                return ("sair", None)
            if resp == "d":
                return ("digitar", None)
            if resp == "r":
                return ("roteiro", None)
            if resp == "l":
                return ("idioma", None)
            if resp == "a":
                return ("atualizar", None)
            if resp in mapa:
                return mapa[resp]
            print(f"  {Colors.RED}[!] {t(lang, 'invalid_opt')}{Colors.RESET}")
        except (EOFError, KeyboardInterrupt):
            return ("sair", None)


def escolher_motor(lang):
    info = get_lang_info(lang)
    kokoro_ok = KOKORO_DISPONIVEL and os.path.exists(KOKORO_MODELO_PATH) and os.path.exists(KOKORO_VOZES_PATH) and bool(info.get("kokoro_lang"))
    piper_ok = PIPER_DISPONIVEL and os.path.exists(PIPER_MODELO_PATH) and os.path.exists(PIPER_CONFIG_PATH) and lang == "pt-BR"

    desenhar_etapa(lang, 2, 4, t(lang, "step2_title"), t(lang, "step2_sub"))
    print(f"    {Colors.BOLD}1. Edge TTS      (Microsoft Online) — 9.2/10{Colors.RESET} {Colors.GREEN}{t(lang, 'default_tag')}{Colors.RESET}")
    print(f"    {Colors.BOLD if kokoro_ok else Colors.GRAY}2. Kokoro TTS    (Local AI Offline) — 8.8/10{'' if kokoro_ok else ' [' + t(lang, 'lang_unsupported') + ']'}{Colors.RESET}")
    print(f"    {Colors.BOLD if piper_ok else Colors.GRAY}3. Piper TTS     (Local Neural)     — 7.5/10{'' if piper_ok else ' [' + t(lang, 'lang_unsupported') + ']'}{Colors.RESET}")
    print(f"    {Colors.BOLD if GTTS_DISPONIVEL else Colors.GRAY}4. Google TTS    (gTTS Online)      — 6.5/10{Colors.RESET}")
    print(f"    {Colors.BOLD if PYTTSX3_DISPONIVEL else Colors.GRAY}5. Windows SAPI5 (Native Offline)   — 5.5/10{Colors.RESET}")
    print()

    while True:
        try:
            resp = input(f"  {Colors.YELLOW}{t(lang, 'prompt_step2')}{Colors.RESET} ").strip()
            if not resp or resp == "1":
                return "edge"
            if resp == "2" and kokoro_ok:
                return "kokoro"
            if resp == "3" and piper_ok:
                return "piper"
            if resp == "4" and GTTS_DISPONIVEL:
                return "gtts"
            if resp == "5" and PYTTSX3_DISPONIVEL:
                return "sapi"
            print(f"  {Colors.RED}[!] {t(lang, 'invalid_opt')}{Colors.RESET}")
        except (EOFError, KeyboardInterrupt):
            return "edge"


def escolher_voz(motor, lang):
    info = get_lang_info(lang)
    desenhar_etapa(lang, 3, 4, t(lang, "step3_title"), t(lang, "step3_sub", engine=motor.upper(), lang=info["name"]))

    if motor == "gtts":
        return "pt-br-google"
    if motor == "sapi":
        return "sapi_maria"
    if motor == "piper":
        return "piper_faber"

    voices = info.get("kokoro_voices", {}) if motor == "kokoro" else info.get("edge_voices", {})
    for k, v in voices.items():
        pad = f" {Colors.GREEN}{t(lang, 'default_tag')}{Colors.RESET}" if k == "1" else ""
        print(f"    {Colors.BOLD}{k}.{Colors.RESET} {v['nome']:<11} [{v['genero']}] | {v['badge']:<8} | {v['desc']}{pad}")
    print()

    try:
        resp = input(f"  {Colors.YELLOW}{t(lang, 'prompt_step3')}{Colors.RESET} ").strip()
        if resp in voices:
            return voices[resp]["id"]
    except (EOFError, KeyboardInterrupt):
        pass
    return voices["1"]["id"]


def escolher_velocidade(lang):
    desenhar_etapa(lang, 4, 4, t(lang, "step4_title"), t(lang, "step4_sub"))
    print(f"    {Colors.BOLD}1.{Colors.RESET} {t(lang, 'spd_1')} {Colors.GREEN}{t(lang, 'default_tag')}{Colors.RESET}")
    print(f"    {Colors.BOLD}2.{Colors.RESET} {t(lang, 'spd_2')}")
    print(f"    {Colors.BOLD}3.{Colors.RESET} {t(lang, 'spd_3')}")
    print(f"    {Colors.BOLD}4.{Colors.RESET} {t(lang, 'spd_4')}")
    print(f"    {Colors.BOLD}5.{Colors.RESET} {t(lang, 'spd_5')}")
    print()

    try:
        resp = input(f"  {Colors.YELLOW}{t(lang, 'prompt_step4')}{Colors.RESET} ").strip()
        if not resp or resp == "1":
            return 1.0
        if resp == "2":
            return 1.15
        if resp == "3":
            return 1.30
        if resp == "4":
            return 0.85
        if resp == "5":
            val = input(f"  {t(lang, 'prompt_spd_manual')} ").strip()
            return max(0.5, min(2.0, float(val.replace(",", "."))))
    except Exception:
        pass
    return 1.0


def menu_pos_producao(arquivo_gerado, lang):
    largura = 74
    print()
    print(f"{Colors.CYAN}╔{'═' * largura}╗")
    tit = f"  {t(lang, 'post_title')}"
    print(f"║{Colors.BOLD}{Colors.WHITE}{tit:<{largura}}{Colors.RESET}{Colors.CYAN}║")
    print(f"╚{'═' * largura}╝{Colors.RESET}")
    print(f"    {Colors.BOLD}1.{Colors.RESET} {t(lang, 'post_1')} {Colors.GREEN}{t(lang, 'default_tag')}{Colors.RESET}")
    print(f"    {Colors.BOLD}2.{Colors.RESET} {t(lang, 'post_2')}")
    print(f"    {Colors.BOLD}3.{Colors.RESET} {t(lang, 'post_3')}")
    print(f"    {Colors.BOLD}0.{Colors.RESET} {t(lang, 'post_0')}")
    print()

    while True:
        try:
            resp = input(f"  {Colors.YELLOW}{t(lang, 'prompt_post')}{Colors.RESET} ").strip().lower()
            if not resp or resp == "1":
                try:
                    os.startfile(arquivo_gerado)
                except Exception:
                    subprocess.Popen(["explorer", arquivo_gerado])
                continue
            if resp == "2":
                transcrever_audio(arquivo_gerado, lang=lang)
                return True
            if resp == "3":
                return True
            if resp == "0":
                return False
        except (EOFError, KeyboardInterrupt):
            return False


# ==================== MAIN LOOP ====================

async def main():
    inicio_sessao = time.time()
    pasta = PASTA_PROJETO

    # Modo CLI / Drag & Drop
    if len(sys.argv) > 1:
        alvo = sys.argv[1]
        if not os.path.isabs(alvo):
            alvo = os.path.join(os.getcwd(), alvo)
        ext = os.path.splitext(alvo)[1].lower()
        lang = "pt-BR"
        if ext in VIDEO_EXTS:
            mp3 = extrair_audio_de_video(alvo, lang=lang)
            if mp3:
                transcrever_audio(mp3, lang=lang)
            return
        if ext in AUDIO_EXTS:
            transcrever_audio(alvo, lang=lang)
            return
        info = get_lang_info(lang)
        arq = await processar(alvo, "edge", info["edge_voices"]["1"]["id"], 1.0, lang=lang)
        if arq:
            menu_pos_producao(arq, lang)
        return

    # Modo Interativo (10 idiomas)
    lang = escolher_idioma_inicial(Colors, default_lang="pt-BR")
    mostrar_banner(lang)

    while True:
        tipo_acao, alvo = escolher_conteudo_ou_operacao(pasta, lang)

        if tipo_acao == "sair":
            break
        if tipo_acao == "atualizar":
            continue
        if tipo_acao == "idioma":
            lang = escolher_idioma_inicial(Colors, default_lang=lang)
            mostrar_banner(lang)
            continue
        if tipo_acao == "roteiro":
            caminho = criar_roteiro_exemplo(pasta)
            print(f"\n  {Colors.GREEN}[OK] {os.path.basename(caminho)}{Colors.RESET}\n")
            continue
        if tipo_acao == "digitar":
            alvo = digitar_texto_interativo(pasta, lang)
            if not alvo:
                continue
            tipo_acao = "converter"

        if tipo_acao == "video" and alvo:
            print(f"\n  {Colors.CYAN}--- {t(lang, 'video_menu_title')} ---{Colors.RESET}")
            print(f"    1. {t(lang, 'video_1')}")
            print(f"    2. {t(lang, 'video_2')}")
            op = input(f"  {Colors.YELLOW}[Enter = 2]:{Colors.RESET} ").strip()
            mp3 = extrair_audio_de_video(alvo, lang=lang)
            if mp3 and op != "1":
                transcrever_audio(mp3, lang=lang)
            continue

        if tipo_acao == "transcrever" and alvo:
            transcrever_audio(alvo, lang=lang)
            resp = input(f"\n  {Colors.YELLOW}{t(lang, 'back_menu')}{Colors.RESET} ").strip().lower()
            if resp in ("n", "no", "nao", "não"):
                break
            continue

        if tipo_acao == "converter" and alvo:
            motor = escolher_motor(lang)
            voz = escolher_voz(motor, lang)
            velocidade = escolher_velocidade(lang)
            arq = await processar(alvo, motor, voz, velocidade, lang=lang)
            if arq:
                if not menu_pos_producao(arq, lang):
                    break
            else:
                break

    fim_agora = datetime.datetime.now()
    duracao = time.time() - inicio_sessao
    print(f"\n{Colors.CYAN}  [{t(lang, 'session_end')}] {fim_agora.strftime('%d/%m/%Y %H:%M:%S')} ({duracao:.1f}s){Colors.RESET}\n")
    input(f"  {Colors.GRAY}{t(lang, 'press_enter')}{Colors.RESET}")


if __name__ == "__main__":
    asyncio.run(main())
