from django.shortcuts import render
from .models import Usuario


def lista_usuarios(request):
    usuarios = Usuario.objects.select_related("rol").all()

    return render(
        request,
        "usuarios/lista_usuarios.html",
        {"usuarios": usuarios},
    )