r"""Genera los audios (MP3) de letras y números con Azure Speech.

Uso (PowerShell, desde la carpeta del proyecto):
    $env:AZURE_SPEECH_KEY = "tu-clave"
    $env:AZURE_SPEECH_REGION = "eastus"      # la región de tu recurso de Speech
    .\.venv\Scripts\python.exe tools\generar_audios.py

Opciones:
    --dry-run   solo lista lo que generaría, sin llamar a Azure
    --force     regenera aunque el archivo ya exista

La clave se lee del entorno y nunca se guarda en ningún archivo.
Los audios van a pruebaslucas/static/pruebaslucas/audio/<idioma>/<clave>.mp3
"""
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

# La misma voz masculina multilingüe para los dos idiomas.
VOZ = "en-US-AndrewMultilingualNeural"
IDIOMAS = {"es": "es-MX", "en": "en-US"}
VELOCIDAD = "-20%"  # equivale al rate 0.8 de la voz del navegador

# Nombre de cada letra (debe coincidir con NOMBRES en home.html).
LETRAS = {
    "es": {
        "a": "a", "b": "be", "c": "ce", "d": "de", "e": "e", "f": "efe", "g": "ge", "h": "hache",
        "i": "i", "j": "jota", "k": "ka", "l": "ele", "m": "eme", "n": "ene", "o": "o", "p": "pe",
        "q": "cu", "r": "erre", "s": "ese", "t": "te", "u": "u", "v": "uve", "w": "uve doble",
        "x": "equis", "y": "i griega", "z": "zeta",
    },
    "en": {
        "a": "ay", "b": "bee", "c": "see", "d": "dee", "e": "ee", "f": "eff", "g": "gee", "h": "aitch",
        "i": "eye", "j": "jay", "k": "kay", "l": "el", "m": "em", "n": "en", "o": "oh", "p": "pee",
        "q": "cue", "r": "are", "s": "ess", "t": "tee", "u": "you", "v": "vee", "w": "double you",
        "x": "ex", "y": "why", "z": "zee",
    },
}

ES_MENOR_30 = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve",
               "diez", "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete",
               "dieciocho", "diecinueve", "veinte", "veintiuno", "veintidós", "veintitrés",
               "veinticuatro", "veinticinco", "veintiséis", "veintisiete", "veintiocho", "veintinueve"]
ES_DECENAS = ["", "", "", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"]
EN_MENOR_20 = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
               "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
               "eighteen", "nineteen"]
EN_DECENAS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def numero_en_palabras(n, idioma):
    if idioma == "es":
        if n < 30:
            return ES_MENOR_30[n]
        if n == 100:
            return "cien"
        u = n % 10
        return ES_DECENAS[n // 10] + (" y " + ES_MENOR_30[u] if u else "")
    if n < 20:
        return EN_MENOR_20[n]
    if n == 100:
        return "one hundred"
    u = n % 10
    return EN_DECENAS[n // 10] + (" " + EN_MENOR_20[u] if u else "")


def clips():
    """Devuelve (idioma, clave_archivo, texto) de todos los audios."""
    for idioma in IDIOMAS:
        for letra, texto in LETRAS[idioma].items():
            yield idioma, letra, texto
        for n in range(101):
            yield idioma, str(n), numero_en_palabras(n, idioma)


def sintetizar(texto, idioma, clave, region):
    lang = IDIOMAS[idioma]
    ssml = (
        "<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='{lang}'>"
        "<voice name='{voz}'><lang xml:lang='{lang}'>"
        "<prosody rate='{vel}'>{texto}</prosody></lang></voice></speak>"
    ).format(lang=lang, voz=VOZ, vel=VELOCIDAD, texto=escape(texto))
    req = urllib.request.Request(
        f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1",
        data=ssml.encode("utf-8"),
        headers={
            "Ocp-Apim-Subscription-Key": clave,
            "Content-Type": "application/ssml+xml",
            "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
            "User-Agent": "pruebaslucas-audio",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def main():
    dry = "--dry-run" in sys.argv
    force = "--force" in sys.argv
    raiz = Path(__file__).resolve().parent.parent
    destino = raiz / "pruebaslucas" / "static" / "pruebaslucas" / "audio"

    todos = list(clips())
    if dry:
        for idioma, nombre, texto in todos:
            print(f"{idioma}/{nombre}.mp3  <-  {texto!r}")
        print(f"\n{len(todos)} audios, {sum(len(t) for _, _, t in todos)} caracteres.")
        return

    clave = os.environ.get("AZURE_SPEECH_KEY")
    region = os.environ.get("AZURE_SPEECH_REGION")
    if not clave or not region:
        sys.exit("Faltan AZURE_SPEECH_KEY y/o AZURE_SPEECH_REGION en el entorno.")

    hechos = saltados = 0
    for idioma, nombre, texto in todos:
        archivo = destino / idioma / f"{nombre}.mp3"
        if archivo.exists() and not force:
            saltados += 1
            continue
        try:
            audio = sintetizar(texto, idioma, clave, region)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                sys.exit(f"Azure rechazó la clave o la región (HTTP {e.code}). Revísalas.")
            sys.exit(f"Error de Azure en {idioma}/{nombre} (HTTP {e.code}): {e.reason}")
        except urllib.error.URLError as e:
            sys.exit(f"No se pudo conectar con Azure: {e.reason}")
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_bytes(audio)
        hechos += 1
        print(f"ok {idioma}/{nombre}.mp3", flush=True)
        time.sleep(0.15)  # respeta el límite de peticiones del plan gratuito

    print(f"\nGenerados: {hechos}. Ya existentes (saltados): {saltados}.")


if __name__ == "__main__":
    main()
