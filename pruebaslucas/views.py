import random
import string

from django.shortcuts import render


def home(request):
    letra = random.choice(string.ascii_letters + string.digits)
    idioma = random.choice(["es", "en"])
    return render(request, "pruebaslucas/home.html", {"letra": letra, "idioma": idioma})
