import random
import string

from django.shortcuts import render


def _juego(request, seccion):
    letra = random.choice(string.ascii_letters + string.digits)
    idioma = random.choice(["es", "en"])
    return render(request, "pruebaslucas/home.html", {"letra": letra, "idioma": idioma, "seccion": seccion})


def home(request):
    return _juego(request, "pronunciation")


def math(request):
    return render(request, "pruebaslucas/math.html", {"seccion": "math"})
