"""Patrulla tipo 1: ir y venir entre dos puntos (A <-> B). Python puro, sin pygame."""
import math


class PatrullaAB:
    def __init__(self, punto_a, punto_b, velocidad):
        self.punto_a = punto_a
        self.punto_b = punto_b
        self.velocidad = velocidad
        self.objetivo = punto_b  # empieza caminando hacia B

    def calcular_movimiento(self, x, y, delta_tiempo):
        """Regresa cuanto debe moverse el enemigo (dx, dy) en este frame."""
        dx = self.objetivo[0] - x
        dy = self.objetivo[1] - y
        distancia = math.hypot(dx, dy)   # distancia en linea recta al objetivo
        paso = self.velocidad * delta_tiempo

        if distancia <= paso:
            # Llega en este frame: se queda justo en el punto y cambia de objetivo
            self.objetivo = self.punto_a if self.objetivo == self.punto_b else self.punto_b
            return dx, dy

        # Avanza "paso" pixeles en direccion al objetivo
        return dx / distancia * paso, dy / distancia * paso

    def puntos_ruta(self):
        """Puntos de la ruta, para dibujarla al depurar (F1)."""
        return [self.punto_a, self.punto_b]