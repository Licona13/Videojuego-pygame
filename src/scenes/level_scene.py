"""Escena de un nivel (por ahora solo muestra las estadísticas)."""
import pygame

import config
from src.core.scene import Scene
from src.ui.text import texto_centrado


class LevelScene(Scene):
    def __init__(self, game, numero_nivel):
        super().__init__(game)
        self.numero_nivel = numero_nivel

    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                from src.scenes.menu_scene import MenuScene
                self.game.escenas.cambiar(MenuScene(self.game))

    def update(self, delta_tiempo):
        self.game.estado.sumar_tiempo(delta_tiempo)

    def draw(self, pantalla):
        estado = self.game.estado
        pantalla.fill((30, 30, 45))
        texto_centrado(pantalla, f"NIVEL {self.numero_nivel}", 64, config.BLANCO, 250)
        texto_centrado(pantalla, f"Vidas: {estado.vidas}   Puntaje: {estado.puntaje}   Tiempo: {estado.tiempo_formateado()}", 32, config.AMARILLO, 320)
        texto_centrado(pantalla, "ESC para volver al menú", 28, config.GRIS, 400)