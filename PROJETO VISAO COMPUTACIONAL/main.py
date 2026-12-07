import queue
import time
import threading
import cv2
import pyautogui

import config
from comandos import executar_comando, sem_acento
from gestos import Estabilizador, classificar_gesto
from mao import DetectorMao, desenhar_mao
from mouse import ControleMao
from voz import OuvinteVoz

JANELA = "Controle por mao e voz"
CORES = {
    "aberta": (0, 255, 0),
    "punho": (0, 0, 255),
    "pinca": (255, 200, 0),
    "paz": (255, 0, 255),
}
AJUDA = [
    "MAO ABERTA = mover   PINCA = clique",
    "PUNHO = arrastar     PAZ = rolar",
    "Fale: 'computador, abrir ...'",
    "q = sair   p = pausar mao   h = ajuda",
]


def escrever(frame, texto, x, y, escala=0.6, cor=(255, 255, 255)):
    cv2.putText(frame, texto, (x, y), cv2.FONT_HERSHEY_SIMPLEX, escala, (0, 0, 0), 4)
    cv2.putText(frame, texto, (x, y), cv2.FONT_HERSHEY_SIMPLEX, escala, cor, 1)


def desenhar_painel(frame, gesto, estado, status_voz):
    h, w = frame.shape[:2]
    x1, y1 = int(config.MARGEM_X * w), int(config.MARGEM_Y * h)
    cv2.rectangle(frame, (x1, y1), (w - x1, h - y1), (90, 90, 90), 1)

    mao = "MAO ON" if estado["mao_ativa"] else "MAO PAUSADA"
    escrever(frame, f"{mao} | gesto: {gesto or '-'}", 10, 25, 0.7)
    escrever(
        frame,
        f"{status_voz} >> {sem_acento(estado['ultimo'])[:50]}",
        10,
        52,
        0.55,
        (0, 255, 255),
    )
    if estado["ajuda"]:
        for i, linha in enumerate(AJUDA):
            escrever(frame, linha, 10, h - 90 + i * 24, 0.55)


def ler_terminal(fila):
    while True:
        texto = input()
        print("Executando em 3 segundos... clique na janela alvo")
        time.sleep(3)
        fila.put(texto)


def main():
    detector = DetectorMao()
    cam = cv2.VideoCapture(config.CAMERA, cv2.CAP_DSHOW)
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    cv2.namedWindow(JANELA, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(JANELA, 960, 720)
    largura_tela, _ = pyautogui.size()
    if config.SEGUNDO_MONITOR_A_DIREITA is True:
        cv2.moveWindow(JANELA, largura_tela + 40, 40)
    elif config.SEGUNDO_MONITOR_A_DIREITA is False:
        cv2.moveWindow(JANELA, -1000, 40)

    fila = queue.Queue()
    voz = OuvinteVoz(fila)
    voz.start()
    threading.Thread(target=ler_terminal, args=(fila,), daemon=True).start()

    controle = ControleMao()
    estab = Estabilizador(config.FRAMES_ESTAVEIS)
    estado = {"mao_ativa": True, "sair": False, "ajuda": True, "ultimo": ""}

    try:
        while not estado["sair"]:
            ok, frame = cam.read()
            if not ok:
                continue
            frame = cv2.flip(frame, 1)

            pontos = detector.detectar(frame)
            gesto = estab.atualizar(classificar_gesto(pontos) if pontos else None)

            if pontos and gesto and estado["mao_ativa"]:
                controle.atualizar(pontos, gesto)
            else:
                controle.mao_sumiu()

            while not fila.empty():
                frase = fila.get()
                print("Ouvi:", frase)
                feito = executar_comando(frase, estado)
                if feito:
                    estado["ultimo"] = feito

            if pontos:
                desenhar_mao(frame, pontos, CORES.get(gesto, (200, 200, 200)))
            desenhar_painel(frame, gesto, estado, voz.status)
            cv2.imshow(JANELA, frame)

            tecla = cv2.waitKey(1) & 0xFF
            if tecla in (ord("q"), 27):
                break
            if tecla == ord("p"):
                estado["mao_ativa"] = not estado["mao_ativa"]
            if tecla == ord("h"):
                estado["ajuda"] = not estado["ajuda"]
    except pyautogui.FailSafeException:
        print("Parada de emergência: mouse no canto da tela.")
    finally:
        controle.soltar()
        voz.rodando = False
        cam.release()
        detector.fechar()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
