"""Patrulla tipo 3: maquina de estados PATRULLA -> PERSECUCION -> REGRESO. Python puro."""
import math

from src.ai.movimiento import avanzar_hacia

PATRULLA = "PATRULLA"
PERSECUCION = "PERSECUCION"
REGRESO = "REGRESO"

DISTANCIA_MIGA = 8  # cada cuantos pixeles deja una "miga de pan" al perseguir


class PatrullaEstados:
    def __init__(self, patrulla_base, radio_deteccion, radio_perdida, velocidad_persecucion):
        if radio_deteccion >= radio_perdida:
            raise ValueError("radio_deteccion debe ser menor que radio_perdida")
        self.patrulla_base = patrulla_base  # la ruta normal (A-B o waypoints)
        self.radio_deteccion = radio_deteccion
        self.radio_perdida = radio_perdida
        self.velocidad_persecucion = velocidad_persecucion
        self.estado = PATRULLA
        self.rastro = []  # migas de pan: el camino que recorrio al perseguir

    def calcular_movimiento(self, x, y, delta_tiempo, posicion_jugador=None):
        distancia_jugador = math.inf
        if posicion_jugador is not None:
            distancia_jugador = math.hypot(posicion_jugador[0] - x, posicion_jugador[1] - y)

        self._actualizar_estado(x, y, distancia_jugador)

        if self.estado == PATRULLA:
            return self.patrulla_base.calcular_movimiento(x, y, delta_tiempo)

        if self.estado == PERSECUCION:
            self._dejar_miga(x, y)
            paso = self.velocidad_persecucion * delta_tiempo
            dx, dy, _ = avanzar_hacia(x, y, posicion_jugador, paso)
            return dx, dy

        # REGRESO: recorre las migas al reves, de la mas reciente a la primera
        paso = self.patrulla_base.velocidad * delta_tiempo
        dx, dy, llego = avanzar_hacia(x, y, self.rastro[-1], paso)
        if llego:
            self.rastro.pop()  # ya llego a esta miga: la quita y va por la anterior
            if not self.rastro:  # llego a la primera: el punto donde dejo su ruta
                self.estado = PATRULLA
        return dx, dy

    def _actualizar_estado(self, x, y, distancia_jugador):
        """Las transiciones de la maquina de estados."""
        if self.estado in (PATRULLA, REGRESO) and distancia_jugador < self.radio_deteccion:
            if self.estado == PATRULLA:
                self.rastro = [(x, y)]  # primera miga: donde dejo su ruta
            self.estado = PERSECUCION
        elif self.estado == PERSECUCION and distancia_jugador > self.radio_perdida:
            self.estado = REGRESO

    def _dejar_miga(self, x, y):
        """Guarda la posicion actual, borrando los lazos (vueltas) del camino."""
        for indice, (miga_x, miga_y) in enumerate(self.rastro):
            if math.hypot(x - miga_x, y - miga_y) < DISTANCIA_MIGA:
                # Esta cerca de una miga que ya existia: todo lo posterior fue una vuelta
                del self.rastro[indice + 1:]
                return
        self.rastro.append((x, y))  # lugar nuevo: deja una miga

    def puntos_ruta(self):
        return self.patrulla_base.puntos_ruta()