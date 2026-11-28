"""Utilidad para dibujar texto centrado."""
import pygame

_fuentes_cargadas = {}  # tamaño -> fuente ya creada


def fuente(tamano):
    if tamano not in _fuentes_cargadas:
        _fuentes_cargadas[tamano] = pygame.font.Font(None, tamano)
    return _fuentes_cargadas[tamano]


def texto_centrado(pantalla, texto, tamano, color, y):
    imagen_texto = fuente(tamano).render(texto, True, color)
    rect_texto = imagen_texto.get_rect(center=(pantalla.get_width() // 2, y))
    pantalla.blit(imagen_texto, rect_texto)