"""Inventario del jugador: lo que se recoge, se acumula y se pierde. Python puro."""


class Inventario:
    def __init__(self, municion_inicial):
        self.municion = municion_inicial
        self.botiquines = 0
        self.llaves = 0

    def agregar(self, tipo, cantidad=1):
        if tipo == "municion":
            self.municion += cantidad
        elif tipo == "botiquin":
            self.botiquines += cantidad
        elif tipo == "llave":
            self.llaves += cantidad

    # Cada "usar" regresa True si habia y se gasto uno, o False si no tenia
    def usar_municion(self):
        if self.municion <= 0:
            return False
        self.municion -= 1
        return True

    def usar_botiquin(self):
        if self.botiquines <= 0:
            return False
        self.botiquines -= 1
        return True

    def usar_llave(self):
        if self.llaves <= 0:
            return False
        self.llaves -= 1
        return True

    def perder_al_morir(self):
        """Castigo al perder una vida: se pierden los botiquines y la mitad de la municion."""
        self.botiquines = 0
        self.municion //= 2