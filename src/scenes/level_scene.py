"""Escena de un nivel: carga el mapa de Tiled, el jugador y los enemigos."""
import pygame

import config
from src.core.scene import Scene
from src.entities.player import Player
from src.entities.salida import Salida
from src.infra.fabrica_enemigos import crear_enemigo
from src.infra.map_loader import Mapa
from src.ui.text import texto_centrado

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
        self.balas = []
        self.salida = self._crear_salida()
        
    def _crear_salida(self):
        objeto = self.mapa.buscar_objeto("salida")
        if objeto is None:
            raise ValueError(f"El mapa nivel_{self.numero_nivel}.tmx no tiene el objeto 'salida'")
        return Salida(pygame.Rect(objeto.x, objeto.y, objeto.width, objeto.height))    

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
        if self._quiere_disparar():
            bala = self.jugador.disparar(self._mouse_en_mapa())
            if bala:
                self.balas.append(bala)

        for enemigo in self.enemigos:
            enemigo.update(delta_tiempo, self.jugador.rect.center, self.mapa.paredes)
        for bala in self.balas:
            bala.update(delta_tiempo, self.mapa.paredes)

        self._revisar_balas()
        self._revisar_golpes_enemigos()

        # Quitar de las listas lo que ya no existe
        self.balas = [bala for bala in self.balas if bala.viva]
        self.enemigos = [enemigo for enemigo in self.enemigos if not enemigo.vida.esta_muerto]
        
        self.salida.update(delta_tiempo, self.game.estado.enemigos_restantes)
        if self.salida.abierta and self.jugador.rect.colliderect(self.salida.rect):
            self._nivel_completado()

    def _nivel_completado(self):
        estado = self.game.estado
        if estado.avanzar_nivel():
            # Hay otro nivel: se carga con las mismas vidas, puntaje y tiempo
            self.game.escenas.cambiar(LevelScene(self.game, numero_nivel=estado.nivel_actual))
        else:
            from src.scenes.victory_scene import VictoryScene
            self.game.escenas.apilar(VictoryScene(self.game))  # era el ultimo nivel

    def _quiere_disparar(self):
        """Clic izquierdo o ESPACIO (se puede mantener presionado)."""
        return pygame.mouse.get_pressed()[0] or pygame.key.get_pressed()[pygame.K_SPACE]

    def _mouse_en_mapa(self):
        """Convierte la posicion del mouse en la ventana a coordenadas del mapa."""
        mouse_x, mouse_y = pygame.mouse.get_pos()
        ventana = pygame.display.get_surface()
        # El mapa escalado esta centrado: esta es su esquina superior izquierda en la ventana
        origen_x = (ventana.get_width() - self.mapa.ancho * config.ESCALA) / 2
        origen_y = (ventana.get_height() - self.mapa.alto * config.ESCALA) / 2
        return ((mouse_x - origen_x) / config.ESCALA, (mouse_y - origen_y) / config.ESCALA)

    def _revisar_balas(self):
        for bala in self.balas:
            for enemigo in self.enemigos:
                if bala.viva and not enemigo.vida.esta_muerto and bala.rect.colliderect(enemigo.rect):
                    bala.viva = False
                    if enemigo.recibir_golpe(config.DANO_BALA):
                        self.game.estado.enemigo_eliminado(puntos=config.PUNTOS_ENEMIGO)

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
        self.salida.draw(self.lienzo)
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
        for bala in self.balas:
            bala.draw(self.lienzo)

        # 2) Agrandar el lienzo y centrarlo en la ventana
        lienzo_escalado = pygame.transform.scale_by(self.lienzo, config.ESCALA)
        pantalla.fill(config.NEGRO)
        pantalla.blit(lienzo_escalado, lienzo_escalado.get_rect(center=pantalla.get_rect().center))

        # 3) Texto encima, a resolucion completa (temporal)
        estado = self.game.estado
        texto_centrado(pantalla, f"Nivel {self.numero_nivel}   Vidas: {estado.vidas}   Salud: {self.jugador.vida.actual}   Puntaje: {estado.puntaje}   Tiempo: {estado.tiempo_formateado()}   (P: pausa)", 26, config.BLANCO, 14)