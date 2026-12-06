"""Salida del nivel: se abre sin enemigos (y con llave, si el nivel la pide)."""

import math

import pygame

import config


class Salida:
    def __init__(self, rect, requiere_llave=False):
        self.rect = rect
        self.requiere_llave = requiere_llave
        self.abierta = False
        self.tiempo = 0.0  # para el efecto de brillo

    def update(self, delta_tiempo, enemigos_restantes, llaves):
        tiene_llave = llaves > 0 or not self.requiere_llave
        self.abierta = enemigos_restantes == 0 and tiene_llave
        self.tiempo += delta_tiempo

    def draw(self, superficie):
        # Superficie semitransparente del tamaño de la salida
        capa = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        if self.abierta:
            brillo = 90 + int(70 * abs(math.sin(self.tiempo * 3)))  # sube y baja con el tiempo
            capa.fill((80, 220, 80, brillo))
            color_borde = (80, 220, 80)
        else:
            capa.fill((200, 40, 40, 70))
            color_borde = config.ROJO
        superficie.blit(capa, self.rect)
        pygame.draw.rect(superficie, color_borde, self.rect, 1)