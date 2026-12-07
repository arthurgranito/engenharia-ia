from math import hypot

import config

PULSO, POLEGAR, CENTRO_PALMA = 0, 4, 9
DEDOS = {
    "indicador": (8, 6),
    "medio": (12, 10),
    "anelar": (16, 14),
    "mindinho": (20, 18),
}


def dist(a, b):
    return hypot(a.x - b.x, a.y - b.y)


def dedo_esticado(pontos, ponta, meio):
    pulso = pontos[PULSO]
    return dist(pulso, pontos[ponta]) > dist(pulso, pontos[meio]) * 1.05


def classificar_gesto(pontos):
    esticado = {nome: dedo_esticado(pontos, p, m) for nome, (p, m) in DEDOS.items()}
    quantos = sum(esticado.values())

    tamanho_mao = dist(pontos[PULSO], pontos[CENTRO_PALMA])
    pinca = dist(pontos[POLEGAR], pontos[8]) / tamanho_mao
    outros = esticado["medio"] + esticado["anelar"] + esticado["mindinho"]

    if quantos == 0:
        return "punho"
    if pinca < config.LIMIAR_PINCA and outros >= 2:
        return "pinca"
    if (
        esticado["indicador"]
        and esticado["medio"]
        and not esticado["anelar"]
        and not esticado["mindinho"]
    ):
        return "paz"
    return "aberta"


class Estabilizador:
    def __init__(self, frames):
        self.frames = frames
        self.atual = None
        self.candidato = None
        self.contagem = 0

    def atualizar(self, gesto):
        if gesto == self.atual:
            self.candidato, self.contagem = None, 0
        elif gesto == self.candidato:
            self.contagem += 1
            if self.contagem >= self.frames:
                self.atual, self.candidato, self.contagem = gesto, None, 0
        else:
            self.candidato, self.contagem = gesto, 1
        return self.atual
