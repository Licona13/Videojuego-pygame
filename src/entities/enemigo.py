"""Enemigo: se mueve segun la patrulla que recibe (patron Strategy)."""
import pygame

import config

# Columna de la hoja que corresponde a cada direccion
COLUMNA_DIRECCION = {"abajo": 0, "arriba": 1, "izquierda": 2, "derecha": 3}


class Enemigo:
    def __init__(self, x, y, patrulla):
        self.rect = pygame.Rect(0, 0, 12, 12)
        self.rect.center = (x, y)
        self.posicion = pygame.Vector2(x, y)  # centro exacto con decimales
        self.patrulla = patrulla              # objeto que decide hacia donde moverse
        self.imagenes = self._cargar_imagenes()
        self.direccion = "abajo"
        self.dano = config.DANO_ENEMIGO  # vida que le quita al jugador al tocarlo

    def _cargar_imagenes(self):
        """Toma la primera fila de la hoja: un frame por direccion."""
        hoja = pygame.image.load(str(config.SPRITES / config.SPRITE_ENEMIGO)).convert_alpha()
        tam = config.TAM_FRAME_ENEMIGO
        return {
            direccion: hoja.subsurface((columna * tam, 0, tam, tam))
            for direccion, columna in COLUMNA_DIRECCION.items()
        }

    def update(self, delta_tiempo, posicion_jugador, paredes):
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
            self.dano = config.DANO_ENEMIGO  # vida que le quita al jugador al tocarlo

    def draw(self, superficie):
        imagen = self.imagenes[self.direccion]
        superficie.blit(imagen, imagen.get_rect(midbottom=self.rect.midbottom))