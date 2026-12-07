import threading

import speech_recognition as sr


class OuvinteVoz(threading.Thread):
    def __init__(self, fila):
        super().__init__(daemon=True)
        self.fila = fila
        self.status = "voz: iniciando"
        self.rodando = True

    def run(self):
        r = sr.Recognizer()
        r.dynamic_energy_threshold = True
        try:
            mic = sr.Microphone()
        except Exception:
            self.status = "voz: sem microfone"
            return

        with mic as fonte:
            self.status = "voz: calibrando"
            r.adjust_for_ambient_noise(fonte, duration=1)
            self.status = "voz: ouvindo"
            while self.rodando:
                try:
                    audio = r.listen(fonte, timeout=1, phrase_time_limit=5)
                except sr.WaitTimeoutError:
                    continue
                try:
                    texto = r.recognize_google(audio, language="pt-BR")
                except sr.UnknownValueError:
                    continue
                except sr.RequestError:
                    self.status = "voz: sem internet"
                    continue
                self.status = "voz: ouvindo"
                self.fila.put(texto)
