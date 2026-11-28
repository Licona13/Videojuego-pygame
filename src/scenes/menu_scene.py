"""Pantalla de inicio."""
import pygame

import config
from src.core.scene import Scene
from src.ui.text import texto_centrado


class MenuScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.tiempo_parpadeo = 0  # segundos acumulados, para hacer parpadear el texto

    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:
                    from src.scenes.level_scene import LevelScene
                    self.game.estado.reiniciar()  # partida nueva: vidas, puntaje y tiempo en cero
                    self.game.escenas.cambiar(LevelScene(self.game, numero_nivel=1))
                elif evento.key == pygame.K_ESCAPE:
                    self.game.salir()

    def update(self, delta_tiempo):
        self.tiempo_parpadeo += delta_tiempo

    def draw(self, pantalla):
        pantalla.fill(config.NEGRO)
        texto_centrado(pantalla, "MI VIDEOJUEGO", 80, config.AMARILLO, 200)
        if int(self.tiempo_parpadeo * 2) % 2 == 0:
            texto_centrado(pantalla, "Presiona ENTER para jugar", 36, config.BLANCO, 360)
        texto_centrado(pantalla, "ESC para salir", 28, config.GRIS, 420)