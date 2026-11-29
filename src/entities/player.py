"""Jugador: se mueve con WASD y choca con las paredes del mapa."""
import pygame

import config


class Player:
    def __init__(self, x, y):
        # Hitbox de 12x12: un poco mas chica que un tile (16) para pasar por pasillos de 1 tile
        self.rect = pygame.Rect(0, 0, 12, 12)
        self.rect.center = (x, y)
        # Posicion exacta con decimales; el Rect solo guarda enteros
        self.posicion = pygame.Vector2(self.rect.topleft)
        self.imagen = self._cargar_imagen()
        
    def _cargar_imagen(self):
        """Carga la hoja del jugador y toma solo el primer frame (esquina superior izquierda)."""
        hoja = pygame.image.load(str(config.SPRITES / config.SPRITE_JUGADOR)).convert_alpha()
        tam = config.TAM_FRAME_JUGADOR
        return hoja.subsurface((0, 0, tam, tam))        
        
    def leer_direccion(self):
        """Convierte WASD en un vector de direccion de largo 1."""
        teclas = pygame.key.get_pressed()
        direccion = pygame.Vector2(
            teclas[pygame.K_d] - teclas[pygame.K_a],
            teclas[pygame.K_s] - teclas[pygame.K_w],
        )
        if direccion.length() > 0:
            direccion = direccion.normalize()  # en diagonal no va mas rapido
        return direccion

    def update(self, delta_tiempo, paredes):
        direccion = self.leer_direccion()
        desplazamiento = direccion * config.VELOCIDAD_JUGADOR * delta_tiempo

        # Se mueve y se corrige un eje a la vez: asi puede "deslizarse" junto a un muro
        self.posicion.x += desplazamiento.x
        self.rect.x = round(self.posicion.x)
        self._corregir_choques_x(paredes, desplazamiento.x)

        self.posicion.y += desplazamiento.y
        self.rect.y = round(self.posicion.y)
        self._corregir_choques_y(paredes, desplazamiento.y)

    def _corregir_choques_x(self, paredes, avance_x):
        for pared in paredes:
            if self.rect.colliderect(pared):
                if avance_x > 0:      # iba a la derecha: se pega al lado izquierdo de la pared
                    self.rect.right = pared.left
                elif avance_x < 0:    # iba a la izquierda
                    self.rect.left = pared.right
                self.posicion.x = self.rect.x

    def _corregir_choques_y(self, paredes, avance_y):
        for pared in paredes:
            if self.rect.colliderect(pared):
                if avance_y > 0:      # iba hacia abajo
                    self.rect.bottom = pared.top
                elif avance_y < 0:    # iba hacia arriba
                    self.rect.top = pared.bottom
                self.posicion.y = self.rect.y

    def draw(self, superficie):
        # La imagen se alinea por los pies con la hitbox (midbottom = centro de la base)
        rect_imagen = self.imagen.get_rect(midbottom=self.rect.midbottom)
        superficie.blit(self.imagen, rect_imagen)