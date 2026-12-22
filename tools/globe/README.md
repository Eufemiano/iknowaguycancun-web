# STILL SNOWING AT HOME? — esfera de nieve 3D (Blender + Python)
1. `python3.13 -m venv v && v/bin/pip install bpy==5.3.1`
2. `v/bin/python scene.py fr 720 1280 8 0:168:1` (168 cuadros, ~75 min con 2 CPU; se puede reanudar)
3. `python3 audio.py` (música original) y `python3 compose.py salida.mp4`

## Versión "clima de la semana" (christmas-forecast-globe-v1)
Después del paso 2: `v/bin/python week.py wk 648 1152 6 126:436:2` (clima por día en ST/TL), `python3 interp.py`, `python3 audio2.py`, `python3 compose2.py salida.mp4`. Los textos de cada día están en compose2.py.
