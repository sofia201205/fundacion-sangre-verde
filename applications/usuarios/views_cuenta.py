from django.shortcuts import render


def login(request):
    return render(request, "cuentas/login.html")


def registro(request):
    return render(request, "cuentas/registro.html")


def perfil(request):
    return render(request, "cuentas/perfil.html")

def editar_perfil(request):
    return render(request, "cuentas/editar_perfil.html")