import queue

from voz import OuvinteVoz

fila = queue.Queue()
voz = OuvinteVoz(fila)
voz.start()
print("Fale alguma coisa (Ctrl+C pra sair)")
while True:
    print("Ouvi:", fila.get())
