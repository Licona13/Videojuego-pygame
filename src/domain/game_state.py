"""Estado global de la partida (Python puro, sin pygame)."""

from src.domain.inventario import Inventario

class GameState:
    VIDAS_INICIALES = 3
    TOTAL_NIVELES = 5
    MUNICION_INICIAL = 20

    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        """Deja todo como al empezar una partida nueva."""
        self.vidas = self.VIDAS_INICIALES
        self.muertes = 0
        self.enemigos_restantes = 0
        self.puntaje = 0
        self.tiempo_jugado = 0.0  # en segundos
        self.nivel_actual = 1
        self.inventario = Inventario(self.MUNICION_INICIAL)  # se conserva entre niveles
        
    # --- Tiempo ---
    def sumar_tiempo(self, delta_tiempo):
        self.tiempo_jugado += delta_tiempo

    def tiempo_formateado(self):
        """Convierte los segundos jugados a texto mm:ss (ej. 125 -> '02:05')."""
        minutos, segundos = divmod(int(self.tiempo_jugado), 60)
        return f"{minutos:02d}:{segundos:02d}"

    # --- Niveles ---
    def iniciar_nivel(self, total_enemigos):
        self.enemigos_restantes = total_enemigos

    def avanzar_nivel(self):
        """Pasa al siguiente nivel. Regresa False si ya era el último (victoria)."""
        if self.nivel_actual >= self.TOTAL_NIVELES:
            return False
        self.nivel_actual += 1
        return True

    # --- Enemigos y puntaje ---
    def enemigo_eliminado(self, puntos=100):
        if self.enemigos_restantes > 0:
            self.enemigos_restantes -= 1
        self.puntaje += puntos

    def sumar_puntos(self, puntos):
        self.puntaje += puntos

    # --- Vidas ---
    def perder_vida(self):
        self.vidas -= 1
        self.muertes += 1

    @property
    def es_game_over(self):
        return self.vidas <= 0

    # --- Para el tablero ---
    def resumen(self):
        """Datos listos para mostrar en el tablero (pausa, game over, victoria)."""
        return {
            "Nivel": f"{self.nivel_actual} / {self.TOTAL_NIVELES}",
            "Vidas": self.vidas,
            "Muertes": self.muertes,
            "Enemigos restantes": self.enemigos_restantes,
            "Puntaje": self.puntaje,
            "Tiempo": self.tiempo_formateado(),
        }