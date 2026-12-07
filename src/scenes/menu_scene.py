"""Pantalla de inicio: lista de niveles para elegir con teclado o mouse."""

import pygame

import config
from src.core.scene import Scene
from src.ui.text import texto_centrado

ANCHO_OPCION = 420
ALTO_OPCION = 40
PRIMERA_OPCION_Y = 220  # centro vertical de la primera opcion
SEPARACION = 50  # distancia entre el centro de una opcion y la siguiente


def _oscurecer(color, factor=0.25):
    """Version oscura de un color (para el fondo de las opciones no seleccionadas)."""
    return tuple(int(canal * factor) for canal in color)


class MenuScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.seleccion = 0  # indice en la lista (0 = nivel 1)
        # Un rectangulo por nivel: sirve para dibujarlo y para saber si el mouse esta encima
        centro_x = config.ANCHO // 2
        self.opciones = []
        for indice in range(len(config.NOMBRES_NIVELES)):
            rect = pygame.Rect(0, 0, ANCHO_OPCION, ALTO_OPCION)
            rect.center = (centro_x, PRIMERA_OPCION_Y + indice * SEPARACION)
            self.opciones.append(rect)

    def on_enter(self):
        self.game.audio.musica("menu")

    def handle_events(self, eventos):
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_UP:
                    self.seleccion = max(0, self.seleccion - 1)
                elif evento.key == pygame.K_DOWN:
                    self.seleccion = min(len(self.opciones) - 1, self.seleccion + 1)
                elif evento.key == pygame.K_RETURN:
                    self._empezar(self.seleccion + 1)
                elif evento.key == pygame.K_ESCAPE:
                    self.game.salir()

            elif evento.type == pygame.MOUSEMOTION:
                indice = self._opcion_bajo(evento.pos)
                if indice is not None:
                    self.seleccion = (
                        indice  # al pasar el mouse por encima se selecciona
                    )

            elif (
                evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
            ):  # clic izquierdo
                indice = self._opcion_bajo(evento.pos)
                if indice is not None:
                    self._empezar(indice + 1)

    def _opcion_bajo(self, posicion):
        """Indice de la opcion que esta bajo esa posicion, o None si no hay ninguna."""
        for indice, rect in enumerate(self.opciones):
            if rect.collidepoint(posicion):
                return indice
        return None

    def _empezar(self, numero_nivel):
        from src.scenes.level_scene import LevelScene

        estado = self.game.estado
        estado.reiniciar()  # partida nueva: vidas, puntaje, tiempo e inventario iniciales
        estado.nivel_actual = numero_nivel
        self.game.escenas.cambiar(LevelScene(self.game, numero_nivel=numero_nivel))

    def draw(self, pantalla):
        pantalla.fill(config.NEGRO)
        texto_centrado(pantalla, "MI VIDEOJUEGO", 80, config.AMARILLO, 110)

        for indice, rect in enumerate(self.opciones):
            texto = f"{indice + 1}. {config.NOMBRES_NIVELES[indice]}"
            color = config.COLORES_NIVELES[indice]
            if indice == self.seleccion:
                # Seleccionada: un poco mas grande, rellena de su color y con borde blanco
                rect_grande = rect.inflate(
                    16, 8
                )  # inflate agranda el rect sin moverle el centro
                pygame.draw.rect(pantalla, color, rect_grande, border_radius=10)
                pygame.draw.rect(
                    pantalla, config.BLANCO, rect_grande, 3, border_radius=10
                )
                texto_centrado(pantalla, texto, 36, config.NEGRO, rect.centery)
            else:
                # Sin seleccionar: fondo oscuro de su color, borde y texto de su color
                pygame.draw.rect(pantalla, _oscurecer(color), rect, border_radius=10)
                pygame.draw.rect(pantalla, color, rect, 2, border_radius=10)
                texto_centrado(pantalla, texto, 30, color, rect.centery)

        texto_centrado(
            pantalla,
            "Flechas + ENTER o clic para jugar    ESC para salir",
            26,
            config.GRIS,
            520,
        )
