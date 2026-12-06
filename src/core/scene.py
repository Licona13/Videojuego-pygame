"""Clase base de todas las escenas (menú, nivel, pausa, game over, victoria)."""


class Scene:
    def __init__(self, game):
        self.game = game

    def on_enter(self):
        """Se llama cuando la escena se vuelve la activa (ej. iniciar música)."""

    def on_enter(self):
        self.game.audio.musica("menu")
        
    def handle_events(self, eventos):
        pass

    def update(self, delta_tiempo):
        pass

    def draw(self, pantalla):
        pass