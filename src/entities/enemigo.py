"""Enemigo: se mueve segun la patrulla que recibe (patron Strategy)."""
import pygame

import config
from src.domain.vida import Vida

# Columna de la hoja que corresponde a cada direccion
COLUMNA_DIRECCION = {"abajo": 0, "arriba": 1, "izquierda": 2, "derecha": 3}


_hojas_cargadas = {}  # tipo -> imagenes por direccion, para no cargar el PNG en cada enemigo


def _imagenes_de(tipo):
    """Recorta la primera fila de la hoja del tipo: un frame por direccion."""
    if tipo not in _hojas_cargadas:
        ruta = config.CARPETA_ENEMIGOS / config.TIPOS_ENEMIGO[tipo]["sprite"]
        hoja = pygame.image.load(str(ruta)).convert_alpha()
        tam = config.TAM_FRAME_ENEMIGO
        _hojas_cargadas[tipo] = {
            direccion: hoja.subsurface((columna * tam, 0, tam, tam))
            for direccion, columna in COLUMNA_DIRECCION.items()
        }
    return _hojas_cargadas[tipo]

class Enemigo:
    def __init__(self, x, y, patrulla, tipo):
        datos = config.TIPOS_ENEMIGO[tipo]  # vida, daño, puntos e imagen de este tipo
        self.tipo = tipo
        self.rect = pygame.Rect(0, 0, 12, 12)
        self.rect.center = (x, y)
        self.posicion = pygame.Vector2(x, y)  # centro exacto con decimales
        self.patrulla = patrulla              # objeto que decide hacia donde moverse
        self.imagenes = _imagenes_de(tipo)
        self.direccion = "abajo"
        self.dano = datos["dano"]        # vida que le quita al jugador al tocarlo
        self.puntos = datos["puntos"]    # puntos que da al eliminarlo
        self.vida = Vida(datos["vida"])
        self.tiempo_golpeado = 0.0       # para el parpadeo al recibir un balazo

    def update(self, delta_tiempo, posicion_jugador, paredes):
        if self.tiempo_golpeado > 0:
            self.tiempo_golpeado -= delta_tiempo
        # El enemigo no sabe COMO patrulla: solo le pregunta a su patrulla cuanto moverse
        dx, dy = self.patrulla.calcular_movimiento(
            self.posicion.x, self.posicion.y, delta_tiempo, posicion_jugador
        )
        self._mover(dx, dy, paredes)
        self._actualizar_direccion(dx, dy)

    def _mover(self, dx, dy, paredes):
        """Igual que el jugador: se mueve un eje a la vez y no atraviesa paredes."""
        self.posicion.x += dx
        self.rect.centerx = round(self.posicion.x)
        for pared in paredes:
            if self.rect.colliderect(pared):
                if dx > 0:
                    self.rect.right = pared.left
                elif dx < 0:
                    self.rect.left = pared.right
                self.posicion.x = self.rect.centerx

        self.posicion.y += dy
        self.rect.centery = round(self.posicion.y)
        for pared in paredes:
            if self.rect.colliderect(pared):
                if dy > 0:
                    self.rect.bottom = pared.top
                elif dy < 0:
                    self.rect.top = pared.bottom
                self.posicion.y = self.rect.centery

    def _actualizar_direccion(self, dx, dy):
        """Mira hacia el eje en el que mas se mueve."""
        if dx == 0 and dy == 0:
            return  # quieto: conserva la ultima direccion
        if abs(dx) > abs(dy):
            self.direccion = "derecha" if dx > 0 else "izquierda"
        else:
            self.direccion = "abajo" if dy > 0 else "arriba"

    def recibir_golpe(self, dano):
        """Le quita vida. Regresa True si el golpe lo elimino."""
        self.vida.recibir_dano(dano)
        self.tiempo_golpeado = 0.2
        return self.vida.esta_muerto

    def draw(self, superficie):
        imagen = self.imagenes[self.direccion]
        rect_imagen = imagen.get_rect(midbottom=self.rect.midbottom)
        # Parpadeo corto al recibir un balazo
        if not (self.tiempo_golpeado > 0 and int(self.tiempo_golpeado * 20) % 2 == 0):
            superficie.blit(imagen, rect_imagen)
        if self.vida.actual < self.vida.maxima:
            self._dibujar_barra_vida(superficie, rect_imagen)

    def _dibujar_barra_vida(self, superficie, rect_imagen):
        """Barra pequeña sobre la cabeza, solo cuando ya recibio daño."""
        fondo = pygame.Rect(0, 0, 12, 2)
        fondo.midbottom = (rect_imagen.centerx, rect_imagen.top - 1)
        relleno = fondo.copy()
        relleno.width = round(fondo.width * self.vida.actual / self.vida.maxima)
        pygame.draw.rect(superficie, config.ROJO, fondo)
        pygame.draw.rect(superficie, (80, 220, 80), relleno)