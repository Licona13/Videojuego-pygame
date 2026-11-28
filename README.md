# Proyecto final: videojuego integrador en pygame

## Ejecutar
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Arquitectura
Arquitectura en capas inspirada en Clean Architecture: `src/domain` y `src/ai`
son Python puro (sin pygame); `core`, `scenes`, `entities`, `infra` y `ui` usan pygame.