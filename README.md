# PruebasLucas

App web para niños con Django: se muestra una letra o un número al azar, con la bandera
del idioma (español hispano o inglés de EE. UU.), y el niño debe elegir el sonido correcto
entre tres opciones. Lleva un score de aciertos y errores que se guarda en el navegador.

## Ejecutar en local

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py runserver
```

Abre http://127.0.0.1:8000/

## Audios (opcional, Azure Speech)

Sin audios, la app usa la voz del navegador. Para generar audios MP3 con una voz fija
(no se necesita servidor, ni se guarda la clave):

```powershell
$env:AZURE_SPEECH_KEY = "tu-clave"
$env:AZURE_SPEECH_REGION = "eastus"
python tools\generar_audios.py
```

Los archivos van a `pruebaslucas/static/pruebaslucas/audio/`. Hay que subirlos al repositorio
para que estén disponibles en el host.

## Variables de entorno en producción

| Variable | Valor |
|---|---|
| `DJANGO_DEBUG` | `0` |
| `DJANGO_SECRET_KEY` | una clave larga y aleatoria (obligatoria con `DJANGO_DEBUG=0`) |
| `DJANGO_ALLOWED_HOSTS` | dominios separados por comas, p. ej. `mi-app.onrender.com` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | opcional, p. ej. `https://mi-app.onrender.com` |

Generar una clave: `python -c "import secrets; print(secrets.token_urlsafe(60))"`

Comandos del host:
- Build: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- Start: `gunicorn config.wsgi`

## Contraseña de refrescar

El botón de refrescar (arriba a la derecha) pide la hora actual en 24 horas sin los dos puntos
(9:14 → `914`, 14:05 → `1405`). Reinicia el score y vuelve a "Mixto". Se comprueba en el
navegador, así que es una barrera para niños, no seguridad real.

## Publicar en Railway

1. Sube el proyecto a GitHub.
2. En [railway.com](https://railway.com): **New Project → Deploy from GitHub repo** y elige el repositorio.
   `railway.toml` ya trae el comando de build (`collectstatic`) y el de arranque (`gunicorn`).
3. En el servicio, pestaña **Variables**, añade:
   - `DJANGO_DEBUG` = `0`
   - `DJANGO_SECRET_KEY` = una clave larga y aleatoria (ver arriba cómo generarla)
4. En **Settings → Networking**, pulsa **Generate Domain**. El dominio generado se añade solo a
   `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` gracias a `RAILWAY_PUBLIC_DOMAIN`.
   Si usas un dominio propio, añádelo a `DJANGO_ALLOWED_HOSTS` y `DJANGO_CSRF_TRUSTED_ORIGINS`.

Cada `git push` a la rama conectada vuelve a desplegar. La base de datos SQLite no se usa para nada
y en Railway es temporal; no hace falta configurar una.
