# HOW FAR IS ...? — generador de reels con mapa animado

1. Copia `chichen.json` y cambia destino, ruta (lon, lat), km, minutos, contexto, fotos y palabra clave.
2. Gráficos (mapa + tarjetas + cierre): `NODE_PATH=$(npm root -g) node render.js destino.json gfx.mp4`
   Cuadros de prueba: `node render.js destino.json stills 0.5 4 8.3`
3. Gancho y audio: `python3 hook_audio.py "HOW FAR IS|DESTINO?" "From Cancún, by road." hook.png beat.wav DUR 2.5 FIN_MAPA CORTES BPM`
4. Gancho sobre un clip real de media/raw (2.5 s) con ffmpeg, concat con gfx.mp4 y luego el audio con loudnorm -14 LUFS.
Mapa trazado a mano (aproximado). Verifica km y tiempos antes de publicar. Tapa las placas del clip del gancho.
