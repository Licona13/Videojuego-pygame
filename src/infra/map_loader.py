"""Carga un mapa de Tiled (.tmx) con pytmx y lo prepara para el juego."""
import pygame
import pytmx

import config


class Mapa:
    def __init__(self, nombre_archivo):
        ruta = config.MAPAS / nombre_archivo
        self.tmx = pytmx.load_pygame(str(ruta))
        self.ancho_tile = self.tmx.tilewidth
        self.alto_tile = self.tmx.tileheight
        self.ancho = self.tmx.width * self.ancho_tile   # ancho total en pixeles
        self.alto = self.tmx.height * self.alto_tile
        self.imagen = self._dibujar_capas()
        self.paredes = self._leer_paredes()

    def _dibujar_capas(self):
        """Dibuja todas las capas de tiles UNA sola vez en una superficie."""
        imagen_mapa = pygame.Surface((self.ancho, self.alto), pygame.SRCALPHA)
        for capa in self.tmx.visible_layers:
            if isinstance(capa, pytmx.TiledTileLayer):
                for columna, fila, imagen_tile in capa.tiles():
                    imagen_mapa.blit(imagen_tile, (columna * self.ancho_tile, fila * self.alto_tile))
        return imagen_mapa

    def _leer_paredes(self):
        """Cada tile ocupado en la capa 'paredes' se vuelve un rectangulo solido."""
        capa_paredes = self.tmx.get_layer_by_name("paredes")
        return [
            pygame.Rect(columna * self.ancho_tile, fila * self.alto_tile, self.ancho_tile, self.alto_tile)
            for columna, fila, gid in capa_paredes
            if gid != 0  # gid 0 = casilla vacia
        ]

    def buscar_objeto(self, nombre):
        """Busca un objeto por nombre en las capas de objetos (ej. 'jugador')."""
        for objeto in self.tmx.objects:
            if objeto.name == nombre:
                return objeto
        return None
    
    def objetos_de_capa(self, nombre_capa):
        """Regresa los objetos de una capa de objetos (lista vacia si la capa no existe)."""
        try:
            return list(self.tmx.get_layer_by_name(nombre_capa))
        except ValueError:
            return []