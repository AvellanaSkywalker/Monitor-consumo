from collections import deque


def resumir(filas):
    ventana = deque()
    suma = 0
    mejor = inicio = anterior = None
    validos = 0
    temperaturas = []
    for minuto, potencia, temperatura in filas:
        if temperatura is not None:
            temperaturas.append(temperatura)
        if anterior != minuto - 1 or potencia is None:
            ventana.clear()
            suma = 0
        anterior = minuto
        if potencia is None:
            continue
        validos += 1
        ventana.append(potencia)
        suma += potencia
        if len(ventana) > 30:
            suma -= ventana.popleft()
        if len(ventana) == 30 and (mejor is None or suma > mejor + 1e-8):
            mejor, inicio = suma, minuto - 29
    media = sum(temperaturas) / 1440 if validos == len(temperaturas) == 1440 else None
    return inicio, None if mejor is None else mejor / 60000, validos, media
