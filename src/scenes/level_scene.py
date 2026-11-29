"""Escena de un nivel: carga el mapa de Tiled, el jugador y los dibuja."""
import pygame

import config
from src.core.scene import Scene
from src.infra.map_loader import Mapa
from src.ui.text import texto_centrado
from src.entities.player import Player


class LevelScene(Scene):
    def __init__(self, game, numero_nivel):
        super().__init__(game)
        self.numero_nivel = numero_nivel
        self.mapa = Mapa(f"nivel_{numero_nivel}.tmx")
        # El nivel se dibuja a tamaño real en el lienzo y luego se agranda
        self.lienzo = pygame.Surface((self.mapa.ancho, self.mapa.alto))
        self.mostrar_paredes = False  # F1 para ver las colisiones
        inicio = self.mapa.buscar_objeto("jugador")
        self.jugador = Player(inicio.x, inicio.y)

    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    from src.scenes.menu_scene import MenuScene
                    self.game.escenas.cambiar(MenuScene(self.game))
                elif evento.key == pygame.K_F1:
                    self.mostrar_paredes = not self.mostrar_paredes
                elif evento.key == pygame.K_p:
                    from src.scenes.pause_scene import PauseScene
                    self.game.escenas.apilar(PauseScene(self.game))
                    
    def update(self, delta_tiempo):
        self.game.estado.sumar_tiempo(delta_tiempo)
        self.jugador.update(delta_tiempo, self.mapa.paredes)

    def draw(self, pantalla):
        # 1) Dibujar el mundo en el lienzo (pixeles reales del mapa)
        self.lienzo.fill(config.NEGRO)
        self.lienzo.blit(self.mapa.imagen, (0, 0))
        if self.mostrar_paredes:
            for pared in self.mapa.paredes:
                pygame.draw.rect(self.lienzo, config.ROJO, pared, 1)

        self.jugador.draw(self.lienzo)
        
        # 2) Agrandar el lienzo y centrarlo en la ventana
        lienzo_escalado = pygame.transform.scale_by(self.lienzo, config.ESCALA)
        pantalla.fill(config.NEGRO)
        pantalla.blit(lienzo_escalado, lienzo_escalado.get_rect(center=pantalla.get_rect().center))

        # 3) Texto encima, a resolucion completa (temporal)
        estado = self.game.estado
        texto_centrado(pantalla, f"Nivel {self.numero_nivel}   Vidas: {estado.vidas}   Tiempo: {estado.tiempo_formateado()}   (P: pausa)", 26, config.BLANCO, 14)