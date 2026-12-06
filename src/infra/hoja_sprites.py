"""Recorta una hoja de sprites en animaciones por direccion."""

import pygame

from src.entities.animacion import Animacion

# Columna de la hoja que corresponde a cada direccion (formato de Ninja Adventure)
COLUMNA_DIRECCION = {"abajo": 0, "arriba": 1, "izquierda": 2, "derecha": 3}

_hojas_cargadas = (
    {}
)  # ruta -> imagen completa, para leer cada PNG del disco una sola vez


def _cargar_hoja(ruta):
    if ruta not in _hojas_cargadas:
        _hojas_cargadas[ruta] = pygame.image.load(str(ruta)).convert_alpha()
    return _hojas_cargadas[ruta]


def cargar_animaciones(ruta, tam_frame, definiciones):
    """Regresa un diccionario {(nombre, direccion): Animacion}.

    definiciones: {"caminar": {"filas": [0, 1, 2, 3], "duracion_frame": 0.12}, ...}
    """
    hoja = _cargar_hoja(ruta)

    animaciones = {}  # objetos Animacion nuevos: cada personaje lleva su propio tiempo
    for nombre, datos in definiciones.items():
        for direccion, columna in COLUMNA_DIRECCION.items():
            frames = [
                hoja.subsurface(
                    (columna * tam_frame, fila * tam_frame, tam_frame, tam_frame)
                )
                for fila in datos["filas"]
            ]
            animaciones[(nombre, direccion)] = Animacion(
                frames, datos["duracion_frame"]
            )
    return animaciones


def contar_filas(ruta, tam_frame):
    """Cuantas filas de frames tiene una hoja (para saber que animaciones trae)."""
    return _cargar_hoja(ruta).get_height() // tam_frame
