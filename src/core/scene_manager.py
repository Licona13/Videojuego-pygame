"""Administra las escenas como una pila.

- cambiar(escena): reemplaza todo (menú -> nivel, nivel -> game over).
- apilar(escena):  pone una escena encima (nivel -> pausa).
- quitar():        regresa a la escena de abajo (pausa -> nivel).
"""


class SceneManager:
    def __init__(self):
        self._pila = []

    @property
    def actual(self):
        return self._pila[-1] if self._pila else None

    @property
    def debajo(self):
        """Escena bajo la actual (la pausa la dibuja de fondo)."""
        return self._pila[-2] if len(self._pila) > 1 else None

    def cambiar(self, escena):
        self._pila = [escena]
        escena.on_enter()

    def apilar(self, escena):
        self._pila.append(escena)
        escena.on_enter()

    def quitar(self):
        if self._pila:
            self._pila.pop()
        if self.actual:
            self.actual.on_enter()