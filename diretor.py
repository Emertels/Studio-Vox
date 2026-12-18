# ============================================================
#  DIRETOR.PY - Motor Modular de Roteiro e Diretivas de Audio
#  Permite ditar regras no texto (pausas, vozes, timing, etc.)
#  e executa cada instrucao com precisao cirurgica.
# ============================================================

import re
import os
import numpy as np

# ==================== REGISTRO DE DIRETIVAS ====================
REGISTRO_DIRETIVAS = {}

def registrar_diretiva(*nomes):
    """Decorator para registrar handlers de diretivas de forma modular."""
    def decorator(func):
        for nome in nomes:
            REGISTRO_DIRETIVAS[nome.lower().strip()] = func
        return func
    return decorator


def parse_tempo_segundos(valor_str):
    """Converte strings como '3s', '500ms', '1.5', '2 segundos' em float (segundos)."""
    if not valor_str:
        return 0.0
    s = str(valor_str).strip().lower()
    
    # Tratamento de milissegundos
    m_ms = re.search(r'([\d\.,]+)\s*ms', s)
    if m_ms:
        val = float(m_ms.group(1).replace(',', '.'))
        return max(0.0, val / 1000.0)
    
    # Tratamento de segundos
    m_s = re.search(r'([\d\.,]+)', s)
    if m_s:
        val = float(m_s.group(1).replace(',', '.'))
        return max(0.0, val)
    
    return 0.0


# ==================== IMPLEMENTACAO DAS DIRETIVAS ====================

@registrar_diretiva("inicio", "delay_inicio", "pre_roll", "silencio_inicio")
def diretiva_inicio(param, estado, contexto):
    """Define silêncio inicial antes da primeira fala."""
    segundos = parse_tempo_segundos(param)
    estado["silencio_inicio"] = segundos


@registrar_diretiva("fim", "delay_fim", "post_roll", "silencio_fim")
def diretiva_fim(param, estado, contexto):
    """Define silêncio final após a última fala."""
    segundos = parse_tempo_segundos(param)
    estado["silencio_fim"] = segundos


@registrar_diretiva("pausa", "silencio", "espera", "respiro")
def diretiva_pausa(param, estado, contexto):
    """Insere uma pausa exata na linha do tempo."""
    segundos = parse_tempo_segundos(param)
    if segundos > 0:
        contexto["adicionar_silencio"](segundos)


@registrar_diretiva("voz", "narrador", "personagem", "locutor")
def diretiva_voz(param, estado, contexto):
    """Altera a voz atual para as próximas falas."""
    if param:
        p = param.strip().lower()
        # Normalização de nomes conhecidos
        mapa_vozes = {
            "andrew": "en-US-AndrewMultilingualNeural",
            "antonio": "pt-BR-AntonioNeural",
            "francisca": "pt-BR-FranciscaNeural",
            "thalita": "pt-BR-ThalitaMultilingualNeural",
            "brian": "en-US-BrianMultilingualNeural",
            "alex": "pm_alex",
            "dora": "pf_dora",
            "maria": "sapi_maria",
            "faber": "piper_faber",
            "google": "gtts_pt"
        }
        estado["voz"] = mapa_vozes.get(p, param.strip())


@registrar_diretiva("velocidade", "ritmo", "speed")
def diretiva_velocidade(param, estado, contexto):
    """Altera a velocidade da fala."""
    p = param.strip().lower()
    if p in ["lento", "lenta"]:
        estado["velocidade"] = 0.85
    elif p in ["rapido", "rapida", "acelerado"]:
        estado["velocidade"] = 1.15
    elif p in ["normal", "padrao"]:
        estado["velocidade"] = 1.0
    else:
        m = re.search(r'([\d\.,]+)', p)
        if m:
            val = float(m.group(1).replace(',', '.'))
            if 0.5 <= val <= 2.0:
                estado["velocidade"] = val


@registrar_diretiva("tom", "pitch")
def diretiva_tom(param, estado, contexto):
    """Altera o tom da fala."""
    p = param.strip().lower()
    if p in ["grave", "baixo", "solene"]:
        estado["tom"] = "-4Hz"
    elif p in ["agudo", "alto"]:
        estado["tom"] = "+4Hz"
    elif p in ["normal", "padrao"]:
        estado["tom"] = "+0Hz"
    elif re.match(r'^[+-]?\d+hz$', p):
        estado["tom"] = p


# ==================== ESTRUTURAS DE DADOS ====================

class SegmentoFala:
    def __init__(self, texto, voz, velocidade=1.0, tom="+0Hz"):
        self.texto = texto.strip()
        self.voz = voz
        self.velocidade = velocidade
        self.tom = tom

    def __repr__(self):
        return f"<SegmentoFala voz={self.voz} vel={self.velocidade} len={len(self.texto)}>"


class SegmentoSilencio:
    def __init__(self, segundos):
        self.segundos = float(segundos)

    def __repr__(self):
        return f"<SegmentoSilencio {self.segundos:.2f}s>"


# ==================== PARSER DE ROTEIRO ====================

class RoteiroParser:
    def __init__(self, voz_padrao, velocidade_padrao=1.0, tom_padrao="+0Hz"):
        self.voz_padrao = voz_padrao
        self.velocidade_padrao = velocidade_padrao
        self.tom_padrao = tom_padrao

    def analisar(self, texto_bruto):
        """Analisa o texto e converte em uma lista cronológica de Segmentos."""
        if not texto_bruto:
            return []

        # Estado dinâmico do diretor
        estado = {
            "voz": self.voz_padrao,
            "velocidade": self.velocidade_padrao,
            "tom": self.tom_padrao,
            "silencio_inicio": 0.0,
            "silencio_fim": 0.0,
        }

        timeline = []

        def adicionar_silencio(s):
            if s > 0:
                timeline.append(SegmentoSilencio(s))

        contexto = {
            "adicionar_silencio": adicionar_silencio
        }

        # 1. Tratar bloco [config] ... [/config] no topo se houver
        texto_limpo = texto_bruto
        m_config = re.search(r'\[config\](.*?)\[/config\]', texto_bruto, re.DOTALL | re.IGNORECASE)
        if m_config:
            linhas_cfg = m_config.group(1).strip().split('\n')
            for linha in linhas_cfg:
                if ':' in linha:
                    chave, valor = linha.split(':', 1)
                    chave = chave.strip().lower()
                    valor = valor.strip()
                    if chave in REGISTRO_DIRETIVAS:
                        REGISTRO_DIRETIVAS[chave](valor, estado, contexto)
            # Remove o bloco de config do texto falado
            texto_limpo = texto_bruto[:m_config.start()] + texto_bruto[m_config.end():]

        # 2. Tokenizar o texto procurando por [comando: valor] ou [comando]
        # Regex captura colchetes
        pattern = re.compile(r'\[([a-zA-Z_À-ÿ]+)(?:\s*[:=]\s*([^\]]+))?\]')

        pos_atual = 0
        texto_acumulado = []

        for match in pattern.finditer(texto_limpo):
            inicio, fim = match.span()
            comando = match.group(1).lower().strip()
            param = match.group(2).strip() if match.group(2) else ""

            # Verifica se o comando corresponde a uma diretiva registrada
            if comando in REGISTRO_DIRETIVAS:
                # Salva o texto falado acumulado antes da diretiva
                bloco_texto = texto_limpo[pos_atual:inicio].strip()
                if bloco_texto:
                    timeline.append(SegmentoFala(
                        texto=bloco_texto,
                        voz=estado["voz"],
                        velocidade=estado["velocidade"],
                        tom=estado["tom"]
                    ))

                # Executa a diretiva registrada
                REGISTRO_DIRETIVAS[comando](param, estado, contexto)
                pos_atual = fim

        # Texto restante após a última diretiva
        resto = texto_limpo[pos_atual:].strip()
        if resto:
            timeline.append(SegmentoFala(
                texto=resto,
                voz=estado["voz"],
                velocidade=estado["velocidade"],
                tom=estado["tom"]
            ))

        # Inserir silêncio inicial se configurado
        if estado["silencio_inicio"] > 0:
            timeline.insert(0, SegmentoSilencio(estado["silencio_inicio"]))

        # Inserir silêncio final se configurado
        if estado["silencio_fim"] > 0:
            timeline.append(SegmentoSilencio(estado["silencio_fim"]))

        return timeline


# ==================== GERADOR E MONTADOR DE AUDIO ====================

def gerar_buffer_silencio(segundos, sample_rate=24000):
    """Gera um array numpy de zeros para representar silêncio exato."""
    num_amostras = int(segundos * sample_rate)
    return np.zeros(num_amostras, dtype=np.float32)


def mesclar_segmentos_audio(lista_buffers, sample_rate=24000):
    """Concatena com precisão todos os buffers na memória."""
    if not lista_buffers:
        return np.zeros(0, dtype=np.float32)
    return np.concatenate(lista_buffers)
