"""Escena de un nivel: carga el mapa de Tiled, el jugador y los enemigos."""
import pygame

import config
from src.core.scene import Scene
from src.infra.fabrica_enemigos import crear_enemigo
from src.infra.map_loader import Mapa
from src.ui.text import texto_centrado
from src.entities.player import Player


# Color del circulo de deteccion segun el estado del enemigo (solo con F1)
COLOR_ESTADO = {"PATRULLA": (80, 200, 80), "PERSECUCION": (230, 50, 50), "REGRESO": (80, 140, 230)}


class LevelScene(Scene):
    def __init__(self, game, numero_nivel):
        super().__init__(game)
        self.numero_nivel = numero_nivel
        self.mapa = Mapa(f"nivel_{numero_nivel}.tmx")
        # El nivel se dibuja a tamaño real en el lienzo y luego se agranda
        self.lienzo = pygame.Surface((self.mapa.ancho, self.mapa.alto))
        self.mostrar_paredes = False  # F1 para ver las colisiones
        inicio = self.mapa.buscar_objeto("jugador")
        self.inicio_jugador = (inicio.x, inicio.y)  # para reaparecer ahi
        self.jugador = Player(*self.inicio_jugador)
         
        self.enemigos = [crear_enemigo(objeto) for objeto in self.mapa.objetos_de_capa("enemigos")]
        self.game.estado.iniciar_nivel(total_enemigos=len(self.enemigos))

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
        
        for enemigo in self.enemigos:
            enemigo.update(delta_tiempo, self.jugador.rect.center, self.mapa.paredes)
            
        self._revisar_golpes_enemigos()
            
    def _revisar_golpes_enemigos(self):
        for enemigo in self.enemigos:
            if self.jugador.rect.colliderect(enemigo.rect):
                if self.jugador.recibir_golpe(enemigo.dano):
                    self._jugador_murio()
                return  # maximo un golpe por frame

    def _jugador_murio(self):
        estado = self.game.estado
        estado.perder_vida()
        if estado.es_game_over:
            from src.scenes.game_over_scene import GameOverScene
            self.game.escenas.apilar(GameOverScene(self.game))  # el nivel queda congelado detras
        else:
            self.jugador.reaparecer(*self.inicio_jugador)            
            
    def draw(self, pantalla):
        # 1) Dibujar el mundo en el lienzo (pixeles reales del mapa)
        self.lienzo.fill(config.NEGRO)
        self.lienzo.blit(self.mapa.imagen, (0, 0))
        if self.mostrar_paredes:
            for pared in self.mapa.paredes:
                pygame.draw.rect(self.lienzo, config.ROJO, pared, 1)
            for enemigo in self.enemigos:
                pygame.draw.lines(self.lienzo, config.AMARILLO, False, enemigo.patrulla.puntos_ruta())
                if hasattr(enemigo.patrulla, "estado"):  # solo los de maquina de estados
                    color = COLOR_ESTADO[enemigo.patrulla.estado]
                    pygame.draw.circle(self.lienzo, color, enemigo.rect.center, enemigo.patrulla.radio_deteccion, 1)
                    pygame.draw.circle(self.lienzo, config.GRIS, enemigo.rect.center, enemigo.patrulla.radio_perdida, 1)    
                    if len(enemigo.patrulla.rastro) > 1:  # camino de migas de pan
                        pygame.draw.lines(self.lienzo, color, False, enemigo.patrulla.rastro)
                        
        for enemigo in self.enemigos:
            enemigo.draw(self.lienzo)
        self.jugador.draw(self.lienzo)
        
        # 2) Agrandar el lienzo y centrarlo en la ventana
        lienzo_escalado = pygame.transform.scale_by(self.lienzo, config.ESCALA)
        pantalla.fill(config.NEGRO)
        pantalla.blit(lienzo_escalado, lienzo_escalado.get_rect(center=pantalla.get_rect().center))

        # 3) Texto encima, a resolucion completa (temporal)
        estado = self.game.estado
        texto_centrado(pantalla, f"Nivel {self.numero_nivel}   Vidas: {estado.vidas}   Salud: {self.jugador.vida.actual}   Tiempo: {estado.tiempo_formateado()}   (P: pausa)", 26, config.BLANCO, 14)