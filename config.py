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
ESCALA = 2     # cuanto se agranda el mapa al dibujarlo (16 px -> 32 px en pantalla)