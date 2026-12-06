"""Animacion: una lista de frames que se van turnando con el tiempo."""


class Animacion:
    def __init__(self, frames, duracion_frame):
        self.frames = frames                  # lista de imagenes
        self.duracion_frame = duracion_frame  # segundos que dura cada frame
        self.tiempo = 0.0

    def reiniciar(self):
        self.tiempo = 0.0

    def update(self, delta_tiempo):
        self.tiempo += delta_tiempo

    @property
    def imagen(self):
        """El frame que toca segun el tiempo; con % vuelve a empezar al terminar."""
        indice = int(self.tiempo / self.duracion_frame) % len(self.frames)
        return self.frames[indice]