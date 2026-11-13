from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model

from .models import Usuario
from .forms import UsuarioForm
from applications.solicitudes.models import VinculoProfesional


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
            usuario = form.save()

            # Contraseña que escribió la persona al registrarse
            contrasena = form.cleaned_data.get("contrasena_hash")

            # Crear también la cuenta que usa Django para iniciar sesión
            User = get_user_model()

            cuenta, creada = User.objects.get_or_create(
                username=usuario.correo,
                defaults={
                    "email": usuario.correo,
                },
            )

            # Guardar la contraseña en la cuenta Django
            if contrasena:
                cuenta.set_password(contrasena)
                cuenta.email = usuario.correo
                cuenta.save()

            # Si el usuario es Profesional, crear su vínculo automáticamente
            if (
                usuario.rol
                and usuario.rol.nombre_rol.strip().lower() == "profesional"
            ):
                VinculoProfesional.objects.get_or_create(
                    user=cuenta,
                    defaults={
                        "usuario": usuario,
                    },
                )

            return redirect("solicitudes:ingresar")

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
    usuario = get_object_or_404(
        Usuario,
        id_usuario=usuario_id,
    )

    if request.method == "POST":
        form = UsuarioForm(
            request.POST,
            instance=usuario,
        )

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