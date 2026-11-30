"""Convierte los objetos de la capa 'enemigos' de Tiled en enemigos del juego."""
import config
from src.ai.patrulla_ab import PatrullaAB
from src.ai.patrulla_waypoints import PatrullaWaypoints
from src.entities.enemigo import Enemigo


def crear_enemigo(objeto):
    propiedades = objeto.properties  # propiedades personalizadas definidas en Tiled
    tipo_patrulla = propiedades.get("patrulla", "ab")
    velocidad = propiedades.get("velocidad", config.VELOCIDAD_ENEMIGO)
    inicio = (objeto.x, objeto.y)

    if tipo_patrulla == "ab":
        distancia = propiedades.get("distancia", 64)
        eje = propiedades.get("eje", "x")
        if eje == "x":
            fin = (objeto.x + distancia, objeto.y)
        else:
            fin = (objeto.x, objeto.y + distancia)
        patrulla = PatrullaAB(inicio, fin, velocidad)
    elif tipo_patrulla == "waypoints":
        # Polilinea de Tiled: pytmx ya entrega los puntos en coordenadas del mapa
        puntos = [(punto.x, punto.y) for punto in objeto.points]
        patrulla = PatrullaWaypoints(puntos, velocidad)
    else:
        raise ValueError(f"Tipo de patrulla desconocido en Tiled: '{tipo_patrulla}'")

    return Enemigo(objeto.x, objeto.y, patrulla)