"""Game: inicializa pygame y corre el ciclo principal."""
import pygame

import config
from src.core.scene_manager import SceneManager
from src.domain.game_state import GameState
from src.infra.audio import Audio

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(config.TITULO)
        self.pantalla = pygame.display.set_mode((config.ANCHO, config.ALTO))
        self.reloj = pygame.time.Clock()
        self.corriendo = True
        self.escenas = SceneManager()
        self.estado = GameState()  # única instancia, compartida por todas las escenas
        self.audio = Audio()       # musica y efectos, compartidos igual que el estado
        
        # Import aquí para evitar import circular (las escenas importan Game)
        from src.scenes.menu_scene import MenuScene
        self.escenas.cambiar(MenuScene(self))

    def salir(self):
        self.corriendo = False

    def run(self):
        while self.corriendo and self.escenas.actual:
            delta_tiempo = self.reloj.tick(config.FPS) / 1000  # segundos desde el frame anterior
            eventos = pygame.event.get()
            for evento in eventos:
                if evento.type == pygame.QUIT:
                    self.salir()

            escena = self.escenas.actual
            escena.handle_events(eventos)
            escena.update(delta_tiempo)
            # La escena pudo cambiar durante update; dibujamos la vigente
            if self.escenas.actual:
                self.escenas.actual.draw(self.pantalla)
            pygame.display.flip()

        pygame.quit()