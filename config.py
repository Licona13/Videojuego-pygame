"""Configuración global del juego (constantes)."""

from pathlib import Path

# --- Ventana ---
ANCHO = 960
ALTO = 640
FPS = 60
TITULO = "Videojuego Final"

# --- Rutas ---
BASE_DIR = Path(__file__).resolve().parent
ASSETS = BASE_DIR / "assets"
MAPAS = ASSETS / "maps"
SPRITES = ASSETS / "sprites"
SONIDOS = ASSETS / "sounds"
MUSICA = ASSETS / "music"
FUENTES = ASSETS / "fonts"

# --- Colores ---
NEGRO = (0, 0, 0)
BLANCO = (255, 255, 255)
GRIS = (120, 120, 120)
AMARILLO = (255, 215, 0)
ROJO = (200, 40, 40)

# --- Mapas (Tiled) ---
TAM_TILE = 16  # pixeles por tile en Tiled
ESCALA = 2  # cuanto se agranda el mapa al dibujarlo (16 px -> 32 px en pantalla)

# --- Jugador ---
VELOCIDAD_JUGADOR = 90  # pixeles del mapa por segundo
SPRITE_JUGADOR = "jugador.png"  # archivo dentro de assets/sprites
TAM_FRAME_JUGADOR = 16  # ancho y alto de cada frame en la hoja
# Filas de la hoja que forman cada animacion (las columnas son las 4 direcciones)
ANIMACIONES_JUGADOR = {
    "quieto": {"filas": [0], "duracion_frame": 1.0},
    "caminar": {"filas": [0, 1, 2, 3], "duracion_frame": 0.12},
    "atacar": {"filas": [4], "duracion_frame": 0.15},
    "saltar": {"filas": [5], "duracion_frame": 0.5},
}
DURACION_SALTO = 0.5  # segundos en el aire
ALTURA_SALTO = 18  # pixeles que sube el sprite en el punto mas alto
DURACION_ATAQUE = 0.15  # segundos que se ve la pose de ataque al disparar
DURACION_DANO = 0.3  # segundos que se ve rojo al recibir un golpe

# --- Enemigos ---
CARPETA_ENEMIGOS = SPRITES / "enemigos"
TAM_FRAME_ENEMIGO = 16
TIPO_ENEMIGO_POR_DEFECTO = "calavera"  # si en Tiled no se indica 'tipo'
TIPOS_ENEMIGO = {
    # tipo:      imagen,              vida (balas), velocidad, daño al jugador, puntos
    "calavera": {
        "sprite": "calavera.png",
        "vida": 3,
        "velocidad": 40,
        "dano": 25,
        "puntos": 100,
    },
    "llama": {
        "sprite": "llama.png",
        "vida": 2,
        "velocidad": 60,
        "dano": 20,
        "puntos": 120,
    },
    "salvaje": {
        "sprite": "salvaje.png",
        "vida": 6,
        "velocidad": 28,
        "dano": 40,
        "puntos": 200,
    },
    "sapo": {
        "sprite": "sapo.png",
        "vida": 3,
        "velocidad": 45,
        "dano": 25,
        "puntos": 100,
    },
    "monje": {
        "sprite": "monje.png",
        "vida": 4,
        "velocidad": 52,
        "dano": 30,
        "puntos": 150,
    },
}
# Animaciones que comparten todos los enemigos (filas de su hoja)
ANIMACIONES_ENEMIGO = {
    "quieto": {"filas": [0], "duracion_frame": 1.0},
    "caminar": {"filas": [0, 1, 2, 3], "duracion_frame": 0.15},
}
# Si la hoja de un enemigo tiene 6 filas o mas (formato de personaje), se usan tambien:
FILAS_EXTRA_ENEMIGO = {"atacar": 4, "saltar": 5}
DURACION_ATAQUE_ENEMIGO = 0.3  # segundos que dura la embestida al tocar al jugador
DISTANCIA_EMBESTIDA = 4  # pixeles que se adelanta al atacar
DURACION_SALTO_ENEMIGO = 0.4  # brinco de alerta al detectar al jugador
ALTURA_SALTO_ENEMIGO = 6


# --- Vida y daño ---
VIDA_JUGADOR = 100
TIEMPO_INVULNERABLE = 1.0  # segundos sin recibir daño despues de un golpe
TIEMPO_INVULNERABLE_REAPARECER = 2.0  # al reaparecer, un poco mas de proteccion

# --- Disparo ---
VELOCIDAD_BALA = 220  # pixeles del mapa por segundo
DURACION_BALA = 1.5  # segundos antes de desaparecer si no choca
CADENCIA_DISPARO = 0.3  # segundos minimos entre un disparo y otro
DANO_BALA = 1

# --- Ataque cuerpo a cuerpo ---
DANO_GOLPE = 3  # mas fuerte que una bala, pero hay que estar cerca
ALCANCE_GOLPE = 14  # pixeles que alcanza el golpe frente al jugador
CADENCIA_GOLPE = 0.4  # segundos minimos entre un golpe y otro
DURACION_CORTE = 0.15  # segundos que se ve el arco del corte


# --- Objetos recolectables ---
CARPETA_OBJETOS = SPRITES / "objetos"
SPRITES_OBJETOS = {  # tipo de objeto (Nombre en Tiled) -> imagen
    "botiquin": "botiquin.png",
    "municion": "municion.png",
    "llave": "llave.png",
    "velocidad": "velocidad.png",
}
MUNICION_POR_CAJA = 15
CURACION_BOTIQUIN = 50
DURACION_POWERUP = 8.0  # segundos que dura el power-up de velocidad
MULTIPLICADOR_VELOCIDAD = 1.6
PUNTOS_OBJETO = 10

# --- Audio ---
VOLUMEN_MUSICA = 0.3  # de 0.0 a 1.0
VOLUMEN_EFECTOS = 0.4
PISTAS_MUSICA = {  # momento del juego -> archivo en assets/music
    "menu": "38 - Intro.ogg",
    "nivel_1": "4 - Village.ogg",
    "nivel_2": "37 - Dark Forest.ogg",
    "nivel_3": "18 - Aquatic.ogg",
    "nivel_4": "28 - Tension.ogg",
    "nivel_5": "24 - Final Area.ogg",
    "victoria": "25 - End Theme 2.ogg",
}
EFECTOS = {  # accion -> archivo en assets/sounds
    "disparo": "Launch.wav",
    "golpe_enemigo": "Hit7.wav",
    "enemigo_eliminado": "Impact3.wav",
    "dano_jugador": "Slash2.wav",
    "ataque_cuerpo": "Slash2.wav",
    "salto": "Jump3.wav",
    "recoger": "Accept.wav",
    "curar": "Heal2.wav",
    "salida_abierta": "Whoosh2.wav",
    "victoria": "Success4.wav",
    "game_over": "GameOver2.wav",
}

# --- Menu ---
NOMBRES_NIVELES = [  # en orden: nivel 1, nivel 2...
    "Aldea abandonada",
    "Campamento en el bosque",
    "Pueblo",
    "Desierto",
    "Fortaleza",
]
COLORES_NIVELES = [  # un color por nivel, que combine con su zona
    (110, 190, 90),  # aldea: verde pasto
    (60, 150, 100),  # bosque: verde oscuro
    (230, 140, 60),  # pueblo: naranja de tejas
    (225, 190, 90),  # desierto: arena
    (150, 110, 200),  # fortaleza: morado piedra
]
