"""Patrulla tipo 2: recorrer una lista de puntos en orden y volver a empezar. Python puro."""
from src.ai.movimiento import avanzar_hacia


class PatrullaWaypoints:
    def __init__(self, puntos, velocidad):
        if len(puntos) < 3:
            raise ValueError("La patrulla por waypoints necesita al menos 3 puntos")
        self.puntos = puntos
        self.velocidad = velocidad
        self.indice_objetivo = 1  # empieza en el punto 0 y camina hacia el 1

    def calcular_movimiento(self, x, y, delta_tiempo, posicion_jugador=None):
        objetivo = self.puntos[self.indice_objetivo]
        dx, dy, llego = avanzar_hacia(x, y, objetivo, self.velocidad * delta_tiempo)
        if llego:
            # Siguiente punto; el % hace que despues del ultimo regrese al 0
            self.indice_objetivo = (self.indice_objetivo + 1) % len(self.puntos)
        return dx, dy

    def puntos_ruta(self):
        """La ruta completa, cerrando el ciclo con el primer punto (para F1)."""
        return self.puntos + [self.puntos[0]]