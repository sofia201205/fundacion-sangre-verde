from django.shortcuts import render, redirect, get_object_or_404
from .models import Usuario
from .forms import UsuarioForm

def lista_usuarios(request):
    usuarios = Usuario.objects.select_related("rol").all()

    return render(
        request,
        "usuarios/lista_usuarios.html",
        {"usuarios": usuarios},
    )
def crear_usuario(request):
    if request.method == "POST":
        form = UsuarioForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("usuarios:lista_usuarios")
    else:
        form = UsuarioForm()

    return render(
        request,
        "usuarios/formulario_usuario.html",
        {
            "form": form,
            "titulo": "Registrar usuario",
        },
    )


def editar_usuario(request, usuario_id):
    usuario = get_object_or_404(Usuario, id_usuario=usuario_id)

    if request.method == "POST":
        form = UsuarioForm(request.POST, instance=usuario)

        if form.is_valid():
            form.save()
            return redirect("usuarios:lista_usuarios")
    else:
        form = UsuarioForm(instance=usuario)

    return render(
        request,
        "usuarios/formulario_usuario.html",
        {
            "form": form,
            "titulo": "Editar usuario",
        },
    )