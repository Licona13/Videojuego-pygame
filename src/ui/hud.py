"""HUD: la informacion que se ve siempre mientras se juega."""
import pygame

import config
from src.ui.text import texto_en

ALTO_BARRA = 34


def dibujar_hud(pantalla, estado, jugador, mensaje=""):
    # Franja oscura semitransparente arriba
    franja = pygame.Surface((pantalla.get_width(), ALTO_BARRA), pygame.SRCALPHA)
    franja.fill((0, 0, 0, 150))
    pantalla.blit(franja, (0, 0))

    centro_y = ALTO_BARRA // 2
    inventario = estado.inventario
    izquierda = (
        f"Vidas: {estado.vidas}    Salud: {jugador.vida.actual}/{jugador.vida.maxima}    "
        f"Balas: {inventario.municion}    Botiquines: {inventario.botiquines}    Llaves: {inventario.llaves}"
    )
    derecha = f"Nivel {estado.nivel_actual}    Puntaje: {estado.puntaje}    {estado.tiempo_formateado()}"
    texto_en(pantalla, izquierda, 24, config.BLANCO, midleft=(12, centro_y))
    texto_en(pantalla, derecha, 24, config.AMARILLO, midright=(pantalla.get_width() - 12, centro_y))

    # Segunda linea opcional: avisos (power-up activo, salida que pide llave...)
    if mensaje:
        texto_en(pantalla, mensaje, 24, config.AMARILLO, midtop=(pantalla.get_width() // 2, ALTO_BARRA + 4))