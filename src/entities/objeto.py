"""Objeto recolectable (botiquin, municion, llave, power-up) colocado en Tiled."""
import math

import pygame

import config

_imagenes_cargadas = {}  # tipo -> imagen, para no cargar el mismo PNG varias veces


def _imagen_de(tipo):
    if tipo not in config.SPRITES_OBJETOS:
        raise ValueError(f"Objeto desconocido en Tiled: '{tipo}'. Usa uno de {list(config.SPRITES_OBJETOS)}")
    if tipo not in _imagenes_cargadas:
        ruta = config.CARPETA_OBJETOS / config.SPRITES_OBJETOS[tipo]
        _imagenes_cargadas[tipo] = pygame.image.load(str(ruta)).convert_alpha()
    return _imagenes_cargadas[tipo]


class Objeto:
    def __init__(self, tipo, x, y, cantidad=1):
        self.tipo = tipo
        self.cantidad = cantidad
        self.imagen = _imagen_de(tipo)
        self.rect = pygame.Rect(0, 0, 12, 12)
        self.rect.center = (x, y)
        self.tiempo = 0.0
        self.recogido = False  # cuando es True, el nivel lo elimina

    def update(self, delta_tiempo):
        self.tiempo += delta_tiempo

    def draw(self, superficie):
        # Flota: sube y baja 2 pixeles para que se note que se puede recoger
        flotar = round(math.sin(self.tiempo * 4) * 2)
        rect_imagen = self.imagen.get_rect(center=(self.rect.centerx, self.rect.centery + flotar))
        superficie.blit(self.imagen, rect_imagen)