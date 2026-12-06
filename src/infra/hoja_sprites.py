"""Recorta una hoja de sprites en animaciones por direccion."""
import pygame

from src.entities.animacion import Animacion

# Columna de la hoja que corresponde a cada direccion (formato de Ninja Adventure)
COLUMNA_DIRECCION = {"abajo": 0, "arriba": 1, "izquierda": 2, "derecha": 3}


def cargar_animaciones(ruta, tam_frame, definiciones):
    """Regresa un diccionario {(nombre, direccion): Animacion}.

    definiciones: {"caminar": {"filas": [0, 1, 2, 3], "duracion_frame": 0.12}, ...}
    """
    hoja = pygame.image.load(str(ruta)).convert_alpha()
    animaciones = {}
    for nombre, datos in definiciones.items():
        for direccion, columna in COLUMNA_DIRECCION.items():
            frames = [
                hoja.subsurface((columna * tam_frame, fila * tam_frame, tam_frame, tam_frame))
                for fila in datos["filas"]
            ]
            animaciones[(nombre, direccion)] = Animacion(frames, datos["duracion_frame"])
    return animaciones