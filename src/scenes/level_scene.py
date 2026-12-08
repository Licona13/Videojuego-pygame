"""Escena de un nivel: carga el mapa de Tiled, el jugador, los enemigos y los objetos."""

import math

import pygame

import config
from src.core.scene import Scene
from src.entities.objeto import Objeto
from src.entities.player import Player
from src.entities.salida import Salida
from src.infra.fabrica_enemigos import crear_enemigo
from src.infra.map_loader import Mapa
from src.ui.hud import dibujar_hud

# Color del circulo de deteccion segun el estado del enemigo (solo con F1)
COLOR_ESTADO = {
    "PATRULLA": (80, 200, 80),
    "PERSECUCION": (230, 50, 50),
    "REGRESO": (80, 140, 230),
}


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

        self.enemigos = [
            crear_enemigo(objeto) for objeto in self.mapa.objetos_de_capa("enemigos")
        ]
        self.game.estado.iniciar_nivel(total_enemigos=len(self.enemigos))
        self.balas = []
        self.salida = self._crear_salida()
        self.objetos = [
            self._crear_objeto(objeto)
            for objeto in self.mapa.objetos_de_capa("recolectables")
        ]

    def on_enter(self):
        # Al volver de la pausa no se reinicia, porque Audio ignora la misma pista
        self.game.audio.musica(f"nivel_{self.numero_nivel}")

    def _crear_salida(self):
        objeto = self.mapa.buscar_objeto("salida")
        if objeto is None:
            raise ValueError(
                f"El mapa nivel_{self.numero_nivel}.tmx no tiene el objeto 'salida'"
            )
        requiere_llave = objeto.properties.get("requiere_llave", False)
        return Salida(
            pygame.Rect(objeto.x, objeto.y, objeto.width, objeto.height), requiere_llave
        )

    def _crear_objeto(self, objeto_tiled):
        """El Nombre del objeto en Tiled es su tipo; 'cantidad' es opcional."""
        tipo = objeto_tiled.name
        cantidad_por_defecto = config.MUNICION_POR_CAJA if tipo == "municion" else 1
        cantidad = objeto_tiled.properties.get("cantidad", cantidad_por_defecto)
        return Objeto(tipo, objeto_tiled.x, objeto_tiled.y, cantidad)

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
                elif evento.key == pygame.K_e:
                    self._usar_botiquin()
                elif evento.key == pygame.K_SPACE:
                    if self.jugador.saltar():
                        self.game.audio.efecto("salto")
                elif evento.key == pygame.K_f:
                    self._golpear()

            elif (
                evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 3
            ):  # clic derecho
                self._golpear()

    def _golpear(self):
        """Ataque cuerpo a cuerpo: daña a todos los enemigos que esten dentro de la zona."""
        zona = self.jugador.golpear()
        if zona is None:
            return  # aun no puede volver a golpear
        self.game.audio.efecto("ataque_cuerpo")
        for enemigo in self.enemigos:
            if not enemigo.vida.esta_muerto and zona.colliderect(enemigo.rect):
                self._danar_enemigo(enemigo, config.DANO_GOLPE)

    def _usar_botiquin(self):
        vida = self.jugador.vida
        # Solo si le falta vida, para no desperdiciar el botiquin
        if vida.actual < vida.maxima and self.game.estado.inventario.usar_botiquin():
            vida.curar(config.CURACION_BOTIQUIN)
            self.game.audio.efecto("curar")

    def update(self, delta_tiempo):
        estado = self.game.estado
        estado.sumar_tiempo(delta_tiempo)
        self.jugador.update(delta_tiempo, self.mapa.paredes)
        if self._quiere_disparar() and estado.inventario.municion > 0:
            bala = self.jugador.disparar(self._mouse_en_mapa())
            if bala:  # puede ser None si aun esta recargando
                estado.inventario.usar_municion()
                self.balas.append(bala)
                self.game.audio.efecto("disparo")

        for enemigo in self.enemigos:
            enemigo.update(delta_tiempo, self.jugador.rect.center, self.mapa.paredes)
        for bala in self.balas:
            bala.update(delta_tiempo, self.mapa.paredes)
        for objeto in self.objetos:
            objeto.update(delta_tiempo)

        self._revisar_balas()
        self._revisar_golpes_enemigos()
        self._revisar_objetos()

        # Quitar de las listas lo que ya no existe
        self.balas = [bala for bala in self.balas if bala.viva]
        self.enemigos = [
            enemigo for enemigo in self.enemigos if not enemigo.vida.esta_muerto
        ]
        self.objetos = [objeto for objeto in self.objetos if not objeto.recogido]

        estaba_abierta = self.salida.abierta
        self.salida.update(
            delta_tiempo, estado.enemigos_restantes, estado.inventario.llaves
        )
        if self.salida.abierta and not estaba_abierta:
            self.game.audio.efecto("salida_abierta")
        if self.salida.abierta and self.jugador.rect.colliderect(self.salida.rect):
            self._nivel_completado()

    def _revisar_objetos(self):
        estado = self.game.estado
        for objeto in self.objetos:
            if not objeto.recogido and self.jugador.rect.colliderect(objeto.rect):
                objeto.recogido = True
                estado.sumar_puntos(config.PUNTOS_OBJETO)
                self.game.audio.efecto("recoger")
                if objeto.tipo == "velocidad":
                    self.jugador.activar_velocidad()  # el power-up se usa al instante
                else:
                    estado.inventario.agregar(objeto.tipo, objeto.cantidad)

    def _nivel_completado(self):
        estado = self.game.estado
        if self.salida.requiere_llave:
            estado.inventario.usar_llave()  # la llave se queda en la puerta
        if estado.avanzar_nivel():
            # Hay otro nivel: se carga con las mismas vidas, puntaje, tiempo e inventario
            self.game.escenas.cambiar(
                LevelScene(self.game, numero_nivel=estado.nivel_actual)
            )
        else:
            from src.scenes.victory_scene import VictoryScene

            self.game.escenas.apilar(VictoryScene(self.game))  # era el ultimo nivel

    def _quiere_disparar(self):
        """Clic izquierdo (se puede mantener presionado). ESPACIO ahora es para saltar."""
        return pygame.mouse.get_pressed()[0]

    def _mouse_en_mapa(self):
        """Convierte la posicion del mouse en la ventana a coordenadas del mapa."""
        mouse_x, mouse_y = pygame.mouse.get_pos()
        ventana = pygame.display.get_surface()
        # El mapa escalado esta centrado: esta es su esquina superior izquierda en la ventana
        origen_x = (ventana.get_width() - self.mapa.ancho * config.ESCALA) / 2
        origen_y = (ventana.get_height() - self.mapa.alto * config.ESCALA) / 2
        return (
            (mouse_x - origen_x) / config.ESCALA,
            (mouse_y - origen_y) / config.ESCALA,
        )

    def _revisar_balas(self):
        for bala in self.balas:
            for enemigo in self.enemigos:
                if (
                    bala.viva
                    and not enemigo.vida.esta_muerto
                    and bala.rect.colliderect(enemigo.rect)
                ):
                    bala.viva = False
                    self._danar_enemigo(enemigo, config.DANO_BALA)

    def _danar_enemigo(self, enemigo, dano):
        """Lo usan las balas y el golpe: quita vida, suma puntos si lo elimina y suena."""
        if enemigo.recibir_golpe(dano):
            self.game.estado.enemigo_eliminado(puntos=enemigo.puntos)
            self.game.audio.efecto("enemigo_eliminado")
        else:
            self.game.audio.efecto("golpe_enemigo")

    def _revisar_golpes_enemigos(self):
        for enemigo in self.enemigos:
            if self.jugador.rect.colliderect(enemigo.rect):
                enemigo.atacar()  # animacion de embestida
                vida_antes = self.jugador.vida.actual
                murio = self.jugador.recibir_golpe(enemigo.dano)
                if self.jugador.vida.actual < vida_antes:  # el golpe si hizo daño
                    self.game.audio.efecto("dano_jugador")
                if murio:
                    self._jugador_murio()
                return  # maximo un golpe por frame

    def _jugador_murio(self):
        estado = self.game.estado
        estado.perder_vida()
        if estado.es_game_over:
            from src.scenes.game_over_scene import GameOverScene

            self.game.escenas.apilar(
                GameOverScene(self.game)
            )  # el nivel queda congelado detras
        else:
            estado.inventario.perder_al_morir()
            self.jugador.reaparecer(*self.inicio_jugador)

    def _mensaje_hud(self):
        """Aviso en la segunda linea del HUD, segun lo que este pasando."""
        estado = self.game.estado
        if (
            self.salida.requiere_llave
            and estado.enemigos_restantes == 0
            and estado.inventario.llaves == 0
        ):
            return "La salida necesita una llave"
        if self.jugador.tiempo_velocidad > 0:
            return f"Velocidad x{config.MULTIPLICADOR_VELOCIDAD}: {math.ceil(self.jugador.tiempo_velocidad)} s"
        if estado.inventario.municion == 0:
            return "Sin balas: busca municion"
        return ""

    def draw(self, pantalla):
        # 1) Dibujar el mundo en el lienzo (pixeles reales del mapa)
        self.lienzo.fill(config.NEGRO)
        self.lienzo.blit(self.mapa.imagen, (0, 0))
        self.salida.draw(self.lienzo)
        for objeto in self.objetos:
            objeto.draw(self.lienzo)
        if self.mostrar_paredes:
            for pared in self.mapa.paredes:
                pygame.draw.rect(self.lienzo, config.ROJO, pared, 1)
            for enemigo in self.enemigos:
                pygame.draw.lines(
                    self.lienzo, config.AMARILLO, False, enemigo.patrulla.puntos_ruta()
                )
                if hasattr(
                    enemigo.patrulla, "estado"
                ):  # solo los de maquina de estados
                    color = COLOR_ESTADO[enemigo.patrulla.estado]
                    pygame.draw.circle(
                        self.lienzo,
                        color,
                        enemigo.rect.center,
                        enemigo.patrulla.radio_deteccion,
                        1,
                    )
                    pygame.draw.circle(
                        self.lienzo,
                        config.GRIS,
                        enemigo.rect.center,
                        enemigo.patrulla.radio_perdida,
                        1,
                    )
                    if len(enemigo.patrulla.rastro) > 1:  # camino de migas de pan
                        pygame.draw.lines(
                            self.lienzo, color, False, enemigo.patrulla.rastro
                        )

        for enemigo in self.enemigos:
            enemigo.draw(self.lienzo)
        self.jugador.draw(self.lienzo)
        for bala in self.balas:
            bala.draw(self.lienzo)

        # 2) Agrandar el lienzo y centrarlo en la ventana
        lienzo_escalado = pygame.transform.scale_by(self.lienzo, config.ESCALA)
        pantalla.fill(config.NEGRO)
        pantalla.blit(
            lienzo_escalado, lienzo_escalado.get_rect(center=pantalla.get_rect().center)
        )

        # 3) HUD encima, a resolucion completa
        dibujar_hud(pantalla, self.game.estado, self.jugador, self._mensaje_hud())
