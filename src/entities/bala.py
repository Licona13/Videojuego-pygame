"""Bala: avanza en linea recta y muere al chocar con una pared o al acabarse su tiempo."""
import pygame

import config


class Bala:
    def __init__(self, posicion, direccion):
        self.posicion = pygame.Vector2(posicion)
        self.velocidad = direccion * config.VELOCIDAD_BALA  # direccion de largo 1 * rapidez
        self.rect = pygame.Rect(0, 0, 4, 4)
        self.rect.center = posicion
        self.tiempo_vida = config.DURACION_BALA
        self.viva = True  # cuando es False, el nivel la elimina

    def update(self, delta_tiempo, paredes):
        self.posicion += self.velocidad * delta_tiempo
        self.rect.center = (round(self.posicion.x), round(self.posicion.y))
        self.tiempo_vida -= delta_tiempo
        if self.tiempo_vida <= 0 or self.rect.collidelist(paredes) != -1:
            self.viva = False

    def draw(self, superficie):
        pygame.draw.circle(superficie, config.AMARILLO, self.rect.center, 2)