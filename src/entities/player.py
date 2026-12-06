"""Jugador: se mueve con WASD y choca con las paredes del mapa."""
import pygame

import config
from src.domain.vida import Vida
from src.entities.bala import Bala


class Player:
    def __init__(self, x, y):
        # Hitbox de 12x12: un poco mas chica que un tile (16) para pasar por pasillos de 1 tile
        self.rect = pygame.Rect(0, 0, 12, 12)
        self.rect.center = (x, y)
        # Posicion exacta con decimales; el Rect solo guarda enteros
        self.posicion = pygame.Vector2(self.rect.topleft)
        self.imagen = self._cargar_imagen()
        self.vida = Vida(config.VIDA_JUGADOR)
        self.tiempo_invulnerable = 0.0  # mientras sea mayor que 0, no recibe daño
        self.tiempo_recarga = 0.0       # mientras sea mayor que 0, no puede disparar
        self.tiempo_velocidad = 0.0     # segundos que le quedan al power-up de velocidad
        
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
        if self.tiempo_invulnerable > 0:
            self.tiempo_invulnerable -= delta_tiempo
        if self.tiempo_recarga > 0:
            self.tiempo_recarga -= delta_tiempo  
        if self.tiempo_velocidad > 0:
            self.tiempo_velocidad -= delta_tiempo              

        direccion = self.leer_direccion()
        velocidad = config.VELOCIDAD_JUGADOR
        if self.tiempo_velocidad > 0:
            velocidad *= config.MULTIPLICADOR_VELOCIDAD
        desplazamiento = direccion * velocidad * delta_tiempo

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
                
    def disparar(self, objetivo):
        """Crea una bala hacia el objetivo (x, y). Regresa None si aun esta recargando."""
        if self.tiempo_recarga > 0:
            return None
        direccion = pygame.Vector2(objetivo) - self.rect.center
        if direccion.length() == 0:
            return None  # el mouse esta justo encima del jugador: no hay direccion
        self.tiempo_recarga = config.CADENCIA_DISPARO
        return Bala(self.rect.center, direccion.normalize()) 
     
    def activar_velocidad(self):
        self.tiempo_velocidad = config.DURACION_POWERUP              

    def recibir_golpe(self, dano):
        """Aplica el daño si no es invulnerable. Regresa True si el golpe lo mato."""
        if self.tiempo_invulnerable > 0:
            return False
        self.vida.recibir_dano(dano)
        self.tiempo_invulnerable = config.TIEMPO_INVULNERABLE
        return self.vida.esta_muerto

    def reaparecer(self, x, y):
        """Vuelve al punto de inicio con la vida llena."""
        self.rect.center = (x, y)
        self.posicion.update(self.rect.topleft)
        self.vida.llenar()
        self.tiempo_invulnerable = config.TIEMPO_INVULNERABLE_REAPARECER

    def draw(self, superficie):
        # Parpadeo: mientras es invulnerable, no se dibuja en algunos momentos
        if self.tiempo_invulnerable > 0 and int(self.tiempo_invulnerable * 10) % 2 == 0:
            return
        # La imagen se alinea por los pies con la hitbox (midbottom = centro de la base)
        rect_imagen = self.imagen.get_rect(midbottom=self.rect.midbottom)
        superficie.blit(self.imagen, rect_imagen)