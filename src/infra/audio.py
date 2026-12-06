"""Audio: musica de fondo y efectos de sonido con pygame.mixer.

Si falta un archivo o la computadora no tiene audio, el juego sigue sin ese sonido.
"""
import pygame

import config


class Audio:
    def __init__(self):
        self.activo = pygame.mixer.get_init() is not None  # False si no hay tarjeta de sonido
        self.efectos = {}
        self.musica_actual = None
        if self.activo:
            self._cargar_efectos()

    def _cargar_efectos(self):
        for nombre, archivo in config.EFECTOS.items():
            ruta = config.SONIDOS / archivo
            try:
                sonido = pygame.mixer.Sound(str(ruta))
            except (FileNotFoundError, pygame.error):
                print(f"[audio] No se encontro el efecto '{nombre}': {ruta}")
                continue
            sonido.set_volume(config.VOLUMEN_EFECTOS)
            self.efectos[nombre] = sonido

    def efecto(self, nombre):
        """Reproduce un efecto corto. Si no existe, no hace nada."""
        if nombre in self.efectos:
            self.efectos[nombre].play()

    def musica(self, momento, en_bucle=True):
        """Cambia la musica de fondo. Si ya esta sonando esa pista, no la reinicia."""
        if not self.activo or momento not in config.PISTAS_MUSICA:
            return
        archivo = config.PISTAS_MUSICA[momento]
        if archivo == self.musica_actual:
            return  # ej. al salir de la pausa, la musica del nivel sigue donde iba
        try:
            pygame.mixer.music.load(str(config.MUSICA / archivo))
        except (FileNotFoundError, pygame.error):
            print(f"[audio] No se encontro la musica de '{momento}': {config.MUSICA / archivo}")
            return
        pygame.mixer.music.set_volume(config.VOLUMEN_MUSICA)
        pygame.mixer.music.play(-1 if en_bucle else 0)  # -1 = repetir para siempre
        self.musica_actual = archivo

    def detener_musica(self):
        if self.activo:
            pygame.mixer.music.fadeout(500)  # se apaga en medio segundo
        self.musica_actual = None