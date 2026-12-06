"""Enemigo: se mueve segun la patrulla que recibe (patron Strategy) y se anima por estado."""
import math

import pygame

import config
from src.domain.vida import Vida
from src.infra.hoja_sprites import cargar_animaciones, contar_filas


def _definiciones_animacion(ruta):
    """Animaciones comunes + atacar y saltar si la hoja trae esas filas."""
    definiciones = dict(config.ANIMACIONES_ENEMIGO)  # copia, para no modificar la de config
    filas_en_hoja = contar_filas(ruta, config.TAM_FRAME_ENEMIGO)
    for nombre, fila in config.FILAS_EXTRA_ENEMIGO.items():
        if fila < filas_en_hoja:  # la hoja si tiene esa fila
            definiciones[nombre] = {"filas": [fila], "duracion_frame": 1.0}
    return definiciones


class Enemigo:
    def __init__(self, x, y, patrulla, tipo):
        datos = config.TIPOS_ENEMIGO[tipo]  # vida, daño, puntos e imagen de este tipo
        self.tipo = tipo
        self.rect = pygame.Rect(0, 0, 12, 12)
        self.rect.center = (x, y)
        self.posicion = pygame.Vector2(x, y)  # centro exacto con decimales
        self.patrulla = patrulla              # objeto que decide hacia donde moverse
        self.dano = datos["dano"]        # vida que le quita al jugador al tocarlo
        self.puntos = datos["puntos"]    # puntos que da al eliminarlo
        self.vida = Vida(datos["vida"])

        ruta = config.CARPETA_ENEMIGOS / datos["sprite"]
        self.animaciones = cargar_animaciones(ruta, config.TAM_FRAME_ENEMIGO, _definiciones_animacion(ruta))
        self.direccion = "abajo"
        self.estado = "quieto"
        self.se_movio = False

        # Temporizadores de efectos
        self.tiempo_golpeado = 0.0   # se ve rojo al recibir un balazo
        self.tiempo_ataque = 0.0     # embestida al tocar al jugador
        self.tiempo_salto = 0.0      # brinco de alerta

    def update(self, delta_tiempo, posicion_jugador, paredes):
        self.tiempo_golpeado = max(0, self.tiempo_golpeado - delta_tiempo)
        self.tiempo_ataque = max(0, self.tiempo_ataque - delta_tiempo)
        self.tiempo_salto = max(0, self.tiempo_salto - delta_tiempo)

        estado_patrulla_antes = getattr(self.patrulla, "estado", None)
        # El enemigo no sabe COMO patrulla: solo le pregunta a su patrulla cuanto moverse
        dx, dy = self.patrulla.calcular_movimiento(
            self.posicion.x, self.posicion.y, delta_tiempo, posicion_jugador
        )
        # Brinco de alerta: justo cuando su maquina de estados empieza a perseguir
        if estado_patrulla_antes != "PERSECUCION" and getattr(self.patrulla, "estado", None) == "PERSECUCION":
            self.tiempo_salto = config.DURACION_SALTO_ENEMIGO

        self._mover(dx, dy, paredes)
        self.se_movio = dx != 0 or dy != 0
        self._actualizar_direccion(dx, dy)
        self._actualizar_animacion(delta_tiempo)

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

    def _actualizar_animacion(self, delta_tiempo):
        """Elige la animacion segun el estado: saltar > atacar > caminar > quieto.

        Si la hoja no trae saltar o atacar, se usa caminar (el brinco y la embestida
        se siguen viendo porque se dibujan aparte, moviendo el sprite).
        """
        if self.tiempo_salto > 0 and ("saltar", self.direccion) in self.animaciones:
            nuevo_estado = "saltar"
        elif self.tiempo_ataque > 0 and ("atacar", self.direccion) in self.animaciones:
            nuevo_estado = "atacar"
        elif self.se_movio:
            nuevo_estado = "caminar"
        else:
            nuevo_estado = "quieto"
        if nuevo_estado != self.estado:
            self.estado = nuevo_estado
            self.animaciones[(self.estado, self.direccion)].reiniciar()
        self.animaciones[(self.estado, self.direccion)].update(delta_tiempo)

    def atacar(self):
        """Lo llama el nivel cuando el enemigo toca al jugador."""
        if self.tiempo_ataque <= 0:
            self.tiempo_ataque = config.DURACION_ATAQUE_ENEMIGO

    def recibir_golpe(self, dano):
        """Le quita vida. Regresa True si el golpe lo elimino."""
        self.vida.recibir_dano(dano)
        self.tiempo_golpeado = 0.2
        return self.vida.esta_muerto

    def draw(self, superficie):
        imagen = self.animaciones[(self.estado, self.direccion)].imagen
        if self.tiempo_golpeado > 0:  # daño: pintado de rojo
            imagen = imagen.copy()
            imagen.fill((255, 90, 90), special_flags=pygame.BLEND_RGB_MULT)

        embestida, altura = self._efectos_de_movimiento()
        if altura > 0:  # sombra en el piso mientras brinca
            sombra = pygame.Rect(0, 0, 10, 4)
            sombra.center = self.rect.midbottom
            pygame.draw.ellipse(superficie, (40, 40, 30), sombra)

        punto_pies = (self.rect.centerx + embestida[0], self.rect.bottom + embestida[1] - altura)
        rect_imagen = imagen.get_rect(midbottom=punto_pies)
        superficie.blit(imagen, rect_imagen)
        if self.vida.actual < self.vida.maxima:
            self._dibujar_barra_vida(superficie, rect_imagen)

    def _efectos_de_movimiento(self):
        """Regresa (embestida, altura): cuanto se adelanta al atacar y cuanto sube al brincar."""
        embestida = (0, 0)
        if self.tiempo_ataque > 0:
            progreso = 1 - self.tiempo_ataque / config.DURACION_ATAQUE_ENEMIGO
            avance = round(math.sin(progreso * math.pi) * config.DISTANCIA_EMBESTIDA)
            vector = {"abajo": (0, 1), "arriba": (0, -1), "izquierda": (-1, 0), "derecha": (1, 0)}[self.direccion]
            embestida = (vector[0] * avance, vector[1] * avance)
        altura = 0
        if self.tiempo_salto > 0:
            progreso = 1 - self.tiempo_salto / config.DURACION_SALTO_ENEMIGO
            altura = round(math.sin(progreso * math.pi) * config.ALTURA_SALTO_ENEMIGO)
        return embestida, altura

    def _dibujar_barra_vida(self, superficie, rect_imagen):
        """Barra pequeña sobre la cabeza, solo cuando ya recibio daño."""
        fondo = pygame.Rect(0, 0, 12, 2)
        fondo.midbottom = (rect_imagen.centerx, rect_imagen.top - 1)
        relleno = fondo.copy()
        relleno.width = round(fondo.width * self.vida.actual / self.vida.maxima)
        pygame.draw.rect(superficie, config.ROJO, fondo)
        pygame.draw.rect(superficie, (80, 220, 80), relleno)