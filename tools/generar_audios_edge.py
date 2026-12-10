r"""Genera los audios (MP3) con edge-tts: gratis, sin cuenta, sin clave y sin tarjeta.

Usa las voces neuronales de Microsoft Edge. Es un servicio no oficial; sirve para generar
los archivos una sola vez y luego no se necesita nada más.

Uso (PowerShell, desde la carpeta del proyecto):
    .\.venv\Scripts\python.exe -m pip install -r tools\requirements.txt
    .\.venv\Scripts\python.exe tools\generar_audios_edge.py

Opciones:
    --dry-run       lista lo que generaría sin llamar al servicio
    --force         regenera aunque el archivo ya exista
    --misma-voz     usa la voz multilingüe de Andrew en los dos idiomas (ver nota abajo)

Nota sobre --misma-voz: una voz multilingüe decide el idioma a partir del texto. Con palabras
sueltas como "be" o "ele" puede equivocarse, así que por defecto se usa una voz masculina
distinta para cada idioma, que siempre acierta. Revisa los audios si usas --misma-voz.

Los audios van a pruebaslucas/static/pruebaslucas/audio/<idioma>/<clave>.mp3
"""
import truststore

# Usa el almacén de certificados de Windows (necesario en redes que inspeccionan el tráfico).
truststore.inject_into_ssl()

import asyncio  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import edge_tts  # noqa: E402

from generar_audios import clips  # noqa: E402  (mismos textos que el script de Azure)

VOCES = {"es": "es-MX-JorgeNeural", "en": "en-US-GuyNeural"}
VOZ_MULTILINGUE = "en-US-AndrewMultilingualNeural"
VELOCIDAD = "-20%"


async def sintetizar(texto, voz, archivo):
    for intento in range(3):
        try:
            await edge_tts.Communicate(texto, voz, rate=VELOCIDAD).save(str(archivo))
            if archivo.stat().st_size > 0:
                return
        except Exception as e:  # red o servicio: se reintenta
            if intento == 2:
                raise
            print(f"  reintento ({e.__class__.__name__})", flush=True)
        await asyncio.sleep(1.5)
    raise RuntimeError(f"Audio vacío: {archivo}")


async def main():
    dry = "--dry-run" in sys.argv
    force = "--force" in sys.argv
    misma_voz = "--misma-voz" in sys.argv
    destino = Path(__file__).resolve().parent.parent / "pruebaslucas" / "static" / "pruebaslucas" / "audio"

    todos = list(clips())
    if dry:
        for idioma, nombre, texto in todos[:5]:
            print(f"{idioma}/{nombre}.mp3  <-  {texto!r}  ({VOZ_MULTILINGUE if misma_voz else VOCES[idioma]})")
        print(f"... {len(todos)} audios en total.")
        return

    hechos = saltados = 0
    for idioma, nombre, texto in todos:
        archivo = destino / idioma / f"{nombre}.mp3"
        if archivo.exists() and archivo.stat().st_size > 0 and not force:
            saltados += 1
            continue
        archivo.parent.mkdir(parents=True, exist_ok=True)
        await sintetizar(texto, VOZ_MULTILINGUE if misma_voz else VOCES[idioma], archivo)
        hechos += 1
        if hechos % 25 == 0:
            print(f"{hechos} generados...", flush=True)
        await asyncio.sleep(0.1)

    print(f"\nGenerados: {hechos}. Ya existentes (saltados): {saltados}.")


if __name__ == "__main__":
    asyncio.run(main())
