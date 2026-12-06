"""Victoria: el jugador completo todos los niveles. Muestra el tablero de estadisticas."""
import pygame

from src.core.scene import Scene
from src.ui.tablero import dibujar_tablero


class VictoryScene(Scene):
    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_r:
                    from src.scenes.level_scene import LevelScene
                    self.game.estado.reiniciar()  # partida nueva desde el nivel 1
                    self.game.escenas.cambiar(LevelScene(self.game, numero_nivel=1))
                elif evento.key == pygame.K_m:
                    from src.scenes.menu_scene import MenuScene
                    self.game.escenas.cambiar(MenuScene(self.game))

    def draw(self, pantalla):
        self.game.escenas.debajo.draw(pantalla)  # el ultimo nivel congelado detras
        dibujar_tablero(pantalla, "¡VICTORIA!", self.game.estado.resumen(), "R: jugar de nuevo    M: menu")
    
    def on_enter(self):
        self.game.audio.efecto("victoria")
        self.game.audio.musica("victoria", en_bucle=False)    