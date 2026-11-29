"""Tablero de estadisticas: se usa al pausar, perder y ganar."""
import pygame

import config
from src.ui.text import texto_centrado, texto_en

ANCHO_PANEL = 420
ALTO_PANEL = 360
ALTO_RENGLON = 34


def dibujar_tablero(pantalla, titulo, datos, instrucciones):
    # 1) Oscurecer todo lo que hay detras
    sombra = pygame.Surface(pantalla.get_size(), pygame.SRCALPHA)
    sombra.fill((0, 0, 0, 170))  # el cuarto valor es la transparencia (0-255)
    pantalla.blit(sombra, (0, 0))

    # 2) Panel centrado con borde
    panel = pygame.Rect(0, 0, ANCHO_PANEL, ALTO_PANEL)
    panel.center = pantalla.get_rect().center
    pygame.draw.rect(pantalla, (30, 30, 40), panel, border_radius=8)
    pygame.draw.rect(pantalla, config.AMARILLO, panel, 2, border_radius=8)

    # 3) Titulo, un renglon por dato (etiqueta a la izquierda, valor a la derecha) e instrucciones
    texto_centrado(pantalla, titulo, 56, config.AMARILLO, panel.top + 45)
    y = panel.top + 100
    for etiqueta, valor in datos.items():
        texto_en(pantalla, etiqueta, 30, config.BLANCO, midleft=(panel.left + 40, y))
        texto_en(pantalla, str(valor), 30, config.BLANCO, midright=(panel.right - 40, y))
        y += ALTO_RENGLON
    texto_centrado(pantalla, instrucciones, 24, config.GRIS, panel.bottom - 25)