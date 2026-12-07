import os
import time
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision

MODELO_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)
MODELO = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task"
)

CONEXOES = [
    (0, 1),
    (1, 2),
    (2, 3),
    (3, 4),
    (0, 5),
    (5, 6),
    (6, 7),
    (7, 8),
    (5, 9),
    (9, 10),
    (10, 11),
    (11, 12),
    (9, 13),
    (13, 14),
    (14, 15),
    (15, 16),
    (13, 17),
    (17, 18),
    (18, 19),
    (19, 20),
    (0, 17),
]


def baixar_modelo():
    if not os.path.exists(MODELO):
        print("Baixando o modelo da mão (só na primeira vez)...")
        urllib.request.urlretrieve(MODELO_URL, MODELO)


class DetectorMao:
    def __init__(self):
        baixar_modelo()
        opcoes = vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=MODELO),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.6,
            min_tracking_confidence=0.5,
        )
        self.detector = vision.HandLandmarker.create_from_options(opcoes)
        self.ultimo_ts = 0

    def detectar(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        imagem = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        ts = max(int(time.monotonic() * 1000), self.ultimo_ts + 1)
        self.ultimo_ts = ts
        resultado = self.detector.detect_for_video(imagem, ts)
        if resultado.hand_landmarks:
            return resultado.hand_landmarks[0]
        return None

    def fechar(self):
        self.detector.close()


def desenhar_mao(frame, pontos, cor=(0, 255, 0)):
    h, w = frame.shape[:2]
    px = [(int(p.x * w), int(p.y * h)) for p in pontos]
    for a, b in CONEXOES:
        cv2.line(frame, px[a], px[b], cor, 2)
    for p in px:
        cv2.circle(frame, p, 4, (255, 255, 255), -1)
    cv2.circle(frame, px[9], 10, cor, 2)
