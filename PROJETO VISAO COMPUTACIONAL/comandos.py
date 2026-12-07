import subprocess
import time
import unicodedata
import webbrowser
from urllib.parse import quote_plus

import pyautogui
import pyperclip

import config

# frase -> teclas. A ordem importa: "fechar aba" vem antes de "fechar".
ATALHOS = {
    "fechar aba": ("ctrl", "w"),
    "nova aba": ("ctrl", "t"),
    "fechar": ("alt", "f4"),
    "minimizar": ("win", "down"),
    "maximizar": ("win", "up"),
    "trocar janela": ("alt", "tab"),
    "area de trabalho": ("win", "d"),
    "print": ("win", "shift", "s"),
    "copiar": ("ctrl", "c"),
    "colar": ("ctrl", "v"),
    "desfazer": ("ctrl", "z"),
    "enter": ("enter",),
}

PROGRAMAS = {  # nome falado -> comando do Windows
    "calculadora": "calc",
    "bloco de notas": "notepad",
    "paint": "mspaint",
    "explorador": "explorer",
    "chrome": "start chrome",
    "navegador": "start chrome",
    "configuracoes": "start ms-settings:",
}


def sem_acento(texto):
    texto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in texto if not unicodedata.combining(c)).lower()


def colar_texto(texto):
    pyperclip.copy(texto)
    time.sleep(0.05)
    pyautogui.hotkey("ctrl", "v")


def abrir_programa(nome):
    for artigo in ("o ", "a ", "os ", "as "):
        if sem_acento(nome).startswith(artigo):
            nome = nome[len(artigo) :]
    chave = sem_acento(nome)
    if chave in PROGRAMAS:
        subprocess.Popen(PROGRAMAS[chave], shell=True)
    else:
        pyautogui.press("win")
        time.sleep(0.5)
        colar_texto(nome)
        time.sleep(0.8)
        pyautogui.press("enter")


def tirar_palavra_de_ativacao(frase):
    palavras = config.PALAVRAS_DE_ATIVACAO
    if not palavras:
        return frase.strip()
    texto = sem_acento(frase)
    for palavra in palavras:
        palavra = sem_acento(palavra)
        pos = texto.find(palavra)
        if pos != -1:
            return frase[pos + len(palavra) :].strip(" ,.")
    return None


def executar_comando(frase, estado):
    original = tirar_palavra_de_ativacao(frase)
    if original is None:
        return None
    t = sem_acento(original)

    def depois_de(*verbos):
        for v in verbos:
            if t.startswith(v + " "):
                return original[len(v) + 1 :].strip()
        return None

    if nome := depois_de("abrir", "abre", "abra"):
        abrir_programa(nome)
        return f"abrindo {nome}"
    if busca := depois_de("pesquisar", "pesquisa", "procurar"):
        webbrowser.open("https://www.google.com/search?q=" + quote_plus(busca))
        return f"pesquisando {busca}"
    if busca := depois_de("tocar", "toca", "youtube"):
        webbrowser.open(
            "https://www.youtube.com/results?search_query=" + quote_plus(busca)
        )
        return f"youtube: {busca}"
    if texto := depois_de("digitar", "digita", "escrever"):
        colar_texto(texto)
        return "digitado"

    for frase_atalho, teclas in ATALHOS.items():
        if frase_atalho in t:
            pyautogui.hotkey(*teclas)
            return frase_atalho

    if "volume" in t:
        tecla = "volumeup" if ("aumenta" in t or "mais" in t) else "volumedown"
        pyautogui.press(tecla, presses=5)
        return tecla
    if "mudo" in t:
        pyautogui.press("volumemute")
        return "mudo"
    if "clique duplo" in t:
        pyautogui.doubleClick()
        return "clique duplo"
    if "botao direito" in t:
        pyautogui.rightClick()
        return "botao direito"
    if "mao" in t and ("pausa" in t or "desliga" in t or "desativa" in t):
        estado["mao_ativa"] = False
        return "mao pausada"
    if "mao" in t and ("ativa" in t or "liga" in t):
        estado["mao_ativa"] = True
        return "mao ativa"
    if "encerrar" in t:
        estado["sair"] = True
        return "encerrando"
    return f"nao entendi: {t}"
