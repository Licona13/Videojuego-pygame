"""Convierte los objetos de la capa 'enemigos' de Tiled en enemigos del juego."""
import config
from src.ai.patrulla_ab import PatrullaAB
from src.ai.patrulla_estados import PatrullaEstados
from src.ai.patrulla_waypoints import PatrullaWaypoints
from src.entities.enemigo import Enemigo


def crear_enemigo(objeto):
    propiedades = objeto.properties  # atributos personalizados definidos en Tiled
    tipo = propiedades.get("tipo", config.TIPO_ENEMIGO_POR_DEFECTO)
    if tipo not in config.TIPOS_ENEMIGO:
        raise ValueError(f"Tipo de enemigo desconocido en Tiled: '{tipo}'. Usa uno de {list(config.TIPOS_ENEMIGO)}")
    tipo_patrulla = propiedades.get("patrulla", "ab")
    # La velocidad de Tiled tiene prioridad; si no hay, se usa la del tipo de enemigo
    velocidad = propiedades.get("velocidad", config.TIPOS_ENEMIGO[tipo]["velocidad"])

    if tipo_patrulla == "ab":
        patrulla = _crear_patrulla_ab(objeto, velocidad)
    elif tipo_patrulla == "waypoints":
        patrulla = _crear_patrulla_waypoints(objeto, velocidad)
    elif tipo_patrulla == "estados":
        # Su ruta normal: waypoints si en Tiled es una polilinea, A-B si es un punto
        if hasattr(objeto, "points"):
            ruta = _crear_patrulla_waypoints(objeto, velocidad)
        else:
            ruta = _crear_patrulla_ab(objeto, velocidad)
        patrulla = PatrullaEstados(
            ruta,
            radio_deteccion=propiedades.get("radio_deteccion", 64),
            radio_perdida=propiedades.get("radio_perdida", 112),
            velocidad_persecucion=propiedades.get("velocidad_persecucion", velocidad * 1.8),
        )
    else:
        raise ValueError(f"Tipo de patrulla desconocido en Tiled: '{tipo_patrulla}'")

    return Enemigo(objeto.x, objeto.y, patrulla, tipo)

def _crear_patrulla_ab(objeto, velocidad):
    distancia = objeto.properties.get("distancia", 64)
    eje = objeto.properties.get("eje", "x")
    inicio = (objeto.x, objeto.y)
    if eje == "x":
        fin = (objeto.x + distancia, objeto.y)
    else:
        fin = (objeto.x, objeto.y + distancia)
    return PatrullaAB(inicio, fin, velocidad)


def _crear_patrulla_waypoints(objeto, velocidad):
    # Polilinea de Tiled: pytmx ya entrega los puntos en coordenadas del mapa
    puntos = [(punto.x, punto.y) for punto in objeto.points]
    return PatrullaWaypoints(puntos, velocidad)