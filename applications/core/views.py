from django.shortcuts import render


def informacion_institucional(request):
    return render(request, "core/informacion_institucional.html")


def contenidos_publicos(request):
    return render(request, "core/contenidos_publicos.html")