"""Puntos de vida de cualquier personaje (jugador o enemigo). Python puro, sin pygame."""


class Vida:
    def __init__(self, maxima):
        self.maxima = maxima
        self.actual = maxima

    def recibir_dano(self, cantidad):
        self.actual = max(0, self.actual - cantidad)  # nunca baja de 0

    def curar(self, cantidad):
        self.actual = min(self.maxima, self.actual + cantidad)  # nunca pasa del maximo

    def llenar(self):
        self.actual = self.maxima

    @property
    def esta_muerto(self):
        return self.actual <= 0