"""Patrulla tipo 1: ir y venir entre dos puntos (A <-> B). Python puro, sin pygame."""
from src.ai.movimiento import avanzar_hacia


class PatrullaAB:
    def __init__(self, punto_a, punto_b, velocidad):
        self.punto_a = punto_a
        self.punto_b = punto_b
        self.velocidad = velocidad
        self.objetivo = punto_b  # empieza caminando hacia B

    def calcular_movimiento(self, x, y, delta_tiempo, posicion_jugador=None):
        """Regresa cuanto debe moverse el enemigo (dx, dy) en este frame."""
        dx, dy, llego = avanzar_hacia(x, y, self.objetivo, self.velocidad * delta_tiempo)
        if llego:
            self.objetivo = self.punto_a if self.objetivo == self.punto_b else self.punto_b
        return dx, dy

    def puntos_ruta(self):
        """Puntos de la ruta, para dibujarla al depurar (F1)."""
        return [self.punto_a, self.punto_b]