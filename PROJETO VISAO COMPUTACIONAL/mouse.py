import ctypes
import time

import pyautogui

import config
from gestos import CENTRO_PALMA

pyautogui.PAUSE = 0
pyautogui.FAILSAFE = True


def area_dos_monitores():
    u = ctypes.windll.user32
    return (
        u.GetSystemMetrics(76),
        u.GetSystemMetrics(77),
        u.GetSystemMetrics(78),
        u.GetSystemMetrics(79),
    )


class ControleMao:
    def __init__(self):
        self.x0, self.y0, self.largura, self.altura = area_dos_monitores()
        self.x = self.y = None
        # usados no passo 6:
        self.arrastando = False
        self.ultimo_clique = 0
        self.scroll_y = None
        self.scroll_resto = 0.0
        self.gesto_anterior = None

    def _para_tela(self, x, y):
        nx = (x - config.MARGEM_X) / (1 - 2 * config.MARGEM_X)
        ny = (y - config.MARGEM_Y) / (1 - 2 * config.MARGEM_Y)
        nx = min(max(nx, 0), 1)
        ny = min(max(ny, 0), 1)
        return (
            self.x0 + 5 + nx * (self.largura - 11),
            self.y0 + 5 + ny * (self.altura - 11),
        )

    def _mover(self, pontos):
        alvo_x, alvo_y = self._para_tela(pontos[CENTRO_PALMA].x, pontos[CENTRO_PALMA].y)
        if self.x is None:
            self.x, self.y = alvo_x, alvo_y
        self.x += (alvo_x - self.x) * config.SUAVIZACAO
        self.y += (alvo_y - self.y) * config.SUAVIZACAO
        pyautogui.moveTo(int(self.x), int(self.y))

    def soltar(self):
        if self.arrastando:
            pyautogui.mouseUp()
            self.arrastando = False

    def mao_sumiu(self):
        self.soltar()
        self.gesto_anterior = None
        self.scroll_y = None

    def atualizar(self, pontos, gesto):
        entrou = gesto != self.gesto_anterior

        if gesto != "punho":
            self.soltar()
        if gesto != "paz":
            self.scroll_y = None

        if gesto == "aberta":
            self._mover(pontos)

        elif gesto == "punho":
            if entrou:
                pyautogui.mouseDown()
                self.arrastando = True
            self._mover(pontos)

        elif gesto == "pinca":
            agora = time.time()
            if entrou and agora - self.ultimo_clique > config.INTERVALO_CLIQUE:
                pyautogui.click()
                self.ultimo_clique = agora

        elif gesto == "paz":
            y = pontos[CENTRO_PALMA].y
            if self.scroll_y is not None:
                self.scroll_resto += (self.scroll_y - y) * config.VELOCIDADE_SCROLL
                passos = int(self.scroll_resto)
                if passos:
                    pyautogui.scroll(passos)
                    self.scroll_resto -= passos
            self.scroll_y = y

        self.gesto_anterior = gesto
