"""Pausa: congela el nivel y muestra el tablero de estadisticas."""
import pygame

from src.core.scene import Scene
from src.ui.tablero import dibujar_tablero


class PauseScene(Scene):
    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.game.escenas.quitar()  # regresa al nivel tal como estaba
                elif evento.key == pygame.K_m:
                    from src.scenes.menu_scene import MenuScene
                    self.game.escenas.cambiar(MenuScene(self.game))

    def draw(self, pantalla):
        # Primero el nivel congelado (la escena de abajo en la pila), luego el tablero encima
        self.game.escenas.debajo.draw(pantalla)
        dibujar_tablero(pantalla, "PAUSA", self.game.estado.resumen(), "P: continuar    M: menu")