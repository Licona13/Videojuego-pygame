"""Jugador: se mueve con WASD, salta, dispara y se anima segun lo que esta haciendo."""

import math

import pygame

import config
from src.domain.vida import Vida
from src.entities.bala import Bala
from src.infra.hoja_sprites import cargar_animaciones


class Player:
    def __init__(self, x, y):
        # Hitbox de 12x12: un poco mas chica que un tile (16) para pasar por pasillos de 1 tile
        self.rect = pygame.Rect(0, 0, 12, 12)
        self.rect.center = (x, y)
        # Posicion exacta con decimales; el Rect solo guarda enteros
        self.posicion = pygame.Vector2(self.rect.topleft)
        self.vida = Vida(config.VIDA_JUGADOR)

        # Animaciones
        self.animaciones = cargar_animaciones(
            config.SPRITES / config.SPRITE_JUGADOR,
            config.TAM_FRAME_JUGADOR,
            config.ANIMACIONES_JUGADOR,
        )
        self.direccion = "abajo"  # hacia donde mira
        self.estado = "quieto"  # quieto, caminar, atacar o saltar
        self.se_movio = False

        # Temporizadores: mientras sean mayores que 0, el efecto esta activo
        self.tiempo_invulnerable = 0.0
        self.tiempo_recarga = 0.0
        self.tiempo_velocidad = 0.0
        self.tiempo_salto = 0.0
        self.tiempo_ataque = 0.0
        self.tiempo_dano = 0.0
        self.tiempo_recarga_golpe = 0.0
        self.tiempo_corte = 0.0  # mientras sea mayor que 0 se dibuja el arco del corte

    def leer_direccion(self):
        """Convierte WASD o las flechas en un vector de direccion de largo 1."""
        teclas = pygame.key.get_pressed()
        derecha = teclas[pygame.K_d] or teclas[pygame.K_RIGHT]
        izquierda = teclas[pygame.K_a] or teclas[pygame.K_LEFT]
        abajo = teclas[pygame.K_s] or teclas[pygame.K_DOWN]
        arriba = teclas[pygame.K_w] or teclas[pygame.K_UP]
        direccion = pygame.Vector2(derecha - izquierda, abajo - arriba)
        if direccion.length() > 0:
            direccion = direccion.normalize()  # en diagonal no va mas rapido
        return direccion

    @property
    def en_el_aire(self):
        return self.tiempo_salto > 0

    def update(self, delta_tiempo, paredes):
        self._bajar_temporizadores(delta_tiempo)

        direccion = self.leer_direccion()
        self.se_movio = direccion.length() > 0
        if self.se_movio:
            self.direccion = self._direccion_principal(direccion)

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

        self._actualizar_animacion(delta_tiempo)

    def _bajar_temporizadores(self, delta_tiempo):
        self.tiempo_invulnerable = max(0, self.tiempo_invulnerable - delta_tiempo)
        self.tiempo_recarga = max(0, self.tiempo_recarga - delta_tiempo)
        self.tiempo_velocidad = max(0, self.tiempo_velocidad - delta_tiempo)
        self.tiempo_salto = max(0, self.tiempo_salto - delta_tiempo)
        self.tiempo_ataque = max(0, self.tiempo_ataque - delta_tiempo)
        self.tiempo_dano = max(0, self.tiempo_dano - delta_tiempo)
        self.tiempo_recarga_golpe = max(0, self.tiempo_recarga_golpe - delta_tiempo)
        self.tiempo_corte = max(0, self.tiempo_corte - delta_tiempo)

    @staticmethod
    def _direccion_principal(vector):
        """Reduce un vector a una de las 4 direcciones de la hoja (el eje que mas pesa)."""
        if abs(vector.x) > abs(vector.y):
            return "derecha" if vector.x > 0 else "izquierda"
        return "abajo" if vector.y > 0 else "arriba"

    def _actualizar_animacion(self, delta_tiempo):
        """Maquina de estados de la animacion: decide que animacion toca ahora."""
        if self.en_el_aire:
            nuevo_estado = "saltar"
        elif self.tiempo_ataque > 0:
            nuevo_estado = "atacar"
        elif self.se_movio:
            nuevo_estado = "caminar"
        else:
            nuevo_estado = "quieto"

        if nuevo_estado != self.estado:
            self.estado = nuevo_estado
            self.animaciones[
                (self.estado, self.direccion)
            ].reiniciar()  # empieza desde el frame 0
        self.animaciones[(self.estado, self.direccion)].update(delta_tiempo)

    def _corregir_choques_x(self, paredes, avance_x):
        for pared in paredes:
            if self.rect.colliderect(pared):
                if (
                    avance_x > 0
                ):  # iba a la derecha: se pega al lado izquierdo de la pared
                    self.rect.right = pared.left
                elif avance_x < 0:  # iba a la izquierda
                    self.rect.left = pared.right
                self.posicion.x = self.rect.x

    def _corregir_choques_y(self, paredes, avance_y):
        for pared in paredes:
            if self.rect.colliderect(pared):
                if avance_y > 0:  # iba hacia abajo
                    self.rect.bottom = pared.top
                elif avance_y < 0:  # iba hacia arriba
                    self.rect.top = pared.bottom
                self.posicion.y = self.rect.y

    def saltar(self):
        """Empieza un salto. Regresa True si salto (False si ya estaba en el aire)."""
        if self.en_el_aire:
            return False
        self.tiempo_salto = config.DURACION_SALTO
        return True

    def disparar(self, objetivo):
        """Crea una bala hacia el objetivo (x, y). Regresa None si aun esta recargando."""
        if self.tiempo_recarga > 0:
            return None
        direccion = pygame.Vector2(objetivo) - self.rect.center
        if direccion.length() == 0:
            return None  # el mouse esta justo encima del jugador: no hay direccion
        self.tiempo_recarga = config.CADENCIA_DISPARO
        self.tiempo_ataque = config.DURACION_ATAQUE
        self.direccion = self._direccion_principal(
            direccion
        )  # voltea hacia donde dispara
        return Bala(self.rect.center, direccion.normalize())

    def golpear(self):
        """Golpe cuerpo a cuerpo. Regresa el rectangulo que alcanza el golpe, o None si recarga."""
        if self.tiempo_recarga_golpe > 0:
            return None
        self.tiempo_recarga_golpe = config.CADENCIA_GOLPE
        self.tiempo_ataque = (
            config.DURACION_ATAQUE
        )  # usa la misma pose de ataque que el disparo
        self.tiempo_corte = config.DURACION_CORTE
        return self.zona_golpe()

    def zona_golpe(self):
        """Rectangulo pegado al jugador, del lado hacia donde mira."""
        alcance = config.ALCANCE_GOLPE
        zona = pygame.Rect(0, 0, alcance, alcance)
        if self.direccion == "derecha":
            zona.midleft = self.rect.midright
        elif self.direccion == "izquierda":
            zona.midright = self.rect.midleft
        elif self.direccion == "arriba":
            zona.midbottom = self.rect.midtop
        else:  # abajo
            zona.midtop = self.rect.midbottom
        return zona.union(
            self.rect
        )  # incluye al jugador: pega aunque el enemigo este encima

    def activar_velocidad(self):
        self.tiempo_velocidad = config.DURACION_POWERUP

    def recibir_golpe(self, dano):
        """Aplica el daño si no es invulnerable ni esta en el aire. Regresa True si lo mato."""
        if self.tiempo_invulnerable > 0 or self.en_el_aire:
            return False
        self.vida.recibir_dano(dano)
        self.tiempo_invulnerable = config.TIEMPO_INVULNERABLE
        self.tiempo_dano = config.DURACION_DANO
        return self.vida.esta_muerto

    def reaparecer(self, x, y):
        """Vuelve al punto de inicio con la vida llena."""
        self.rect.center = (x, y)
        self.posicion.update(self.rect.topleft)
        self.vida.llenar()
        self.tiempo_invulnerable = config.TIEMPO_INVULNERABLE_REAPARECER
        self.tiempo_salto = 0
        self.direccion = "abajo"

    def draw(self, superficie):
        imagen = self.animaciones[(self.estado, self.direccion)].imagen

        # Daño: el frame actual pintado de rojo
        if self.tiempo_dano > 0:
            imagen = imagen.copy()
            imagen.fill((255, 90, 90), special_flags=pygame.BLEND_RGB_MULT)
        # Parpadeo: mientras es invulnerable (y ya no esta rojo), no se dibuja en algunos momentos
        elif (
            self.tiempo_invulnerable > 0 and int(self.tiempo_invulnerable * 10) % 2 == 0
        ):
            return

        altura = 0
        if self.en_el_aire:
            # progreso va de 0 a 1 durante el salto; sin() hace una curva que sube y baja
            progreso = 1 - self.tiempo_salto / config.DURACION_SALTO
            altura = round(math.sin(progreso * math.pi) * config.ALTURA_SALTO)
            # Sombra en el piso: se queda abajo mientras el sprite sube
            sombra = pygame.Rect(0, 0, 10, 4)
            sombra.center = self.rect.midbottom
            pygame.draw.ellipse(superficie, (40, 40, 30), sombra)

        # La imagen se alinea por los pies con la hitbox, y sube "altura" pixeles si salta
        rect_imagen = imagen.get_rect(
            midbottom=(self.rect.centerx, self.rect.bottom - altura)
        )
        superficie.blit(imagen, rect_imagen)

        if self.tiempo_corte > 0:
            self._dibujar_corte(superficie)

    def _dibujar_corte(self, superficie):
        """Arco blanco frente al jugador mientras dura el golpe."""
        # Angulos en radianes: 0 = derecha y crecen en sentido contrario al reloj
        rangos = {
            "derecha": (-1.0, 1.0),
            "arriba": (0.6, 2.5),
            "izquierda": (2.1, 4.2),
            "abajo": (3.7, 5.7),
        }
        inicio, fin = rangos[self.direccion]
        caja = pygame.Rect(0, 0, 30, 30)
        caja.center = self.rect.center
        pygame.draw.arc(superficie, config.BLANCO, caja, inicio, fin, 2)
