"""Calculo compartido por todas las patrullas. Python puro, sin pygame."""
import math


def avanzar_hacia(x, y, objetivo, paso):
    """Regresa (dx, dy, llego): cuanto moverse hacia el objetivo sin pasarse de el."""
    dx = objetivo[0] - x
    dy = objetivo[1] - y
    distancia = math.hypot(dx, dy)  # distancia en linea recta al objetivo

    if distancia <= paso:
        return dx, dy, True  # llega en este frame: se queda justo en el punto

    return dx / distancia * paso, dy / distancia * paso, False