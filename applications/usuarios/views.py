from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.http import HttpResponseForbidden
from django.views.decorators.http import require_POST

from .models import Usuario
from .forms import UsuarioForm
from applications.solicitudes.models import VinculoProfesional


def _es_administrador_general(user):
    """Verifica si el usuario autenticado es Administrador general.
    Primero busca el perfil Usuario vinculado por correo electronico.
    Si no hay perfil, cae back a is_superuser (convención Django).
    """
    if not user or not getattr(user, "is_authenticated", False):
        return False
    # Intento 1: por correo y perfil Usuario
    try:
        correo = getattr(user, "email", None)
        if correo:
            usuario = Usuario.objects.get(correo=correo)
            if usuario.rol.nombre_rol.strip().lower() == "administrador general":
                return True
    except Usuario.DoesNotExist:
        pass
    except Exception:
        pass
    # Intento 2: usuario superusuario (Django admin convention)
    if user.is_superuser:
        return True
    return False


@login_required
def lista_usuarios(request):
    if not _es_administrador_general(request.user):
        return HttpResponseForbidden("Acceso denegado. Solo el Administrador general puede consultar usuarios.")
    usuarios = Usuario.objects.select_related("rol").all()

    return render(
        request,
        "usuarios/lista_usuarios.html",
        {"usuarios": usuarios},
    )


@login_required
def crear_usuario(request):
    if not _es_administrador_general(request.user):
        return HttpResponseForbidden("Acceso denegado. Solo el Administrador general puede crear usuarios.")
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


@login_required
def editar_usuario(request, usuario_id):
    if not _es_administrador_general(request.user):
        return HttpResponseForbidden("Acceso denegado. Solo el Administrador general puede editar usuarios.")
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
@login_required
@require_POST
def deshabilitar_usuario(request, usuario_id):
    if not _es_administrador_general(request.user):
        return HttpResponseForbidden(
            "Acceso denegado. Solo el Administrador general puede deshabilitar usuarios."
        )

    usuario = get_object_or_404(
        Usuario,
        id_usuario=usuario_id,
    )

    # Deshabilitar el usuario interno sin borrar su historial
    usuario.estado_cuenta = False
    usuario.save(update_fields=["estado_cuenta"])

    # Deshabilitar también su cuenta Django para impedir el inicio de sesión
    User = get_user_model()
    cuentas = User.objects.filter(username=usuario.correo)

    if not cuentas.exists():
        cuentas = User.objects.filter(email=usuario.correo)

    cuentas.update(is_active=False)

    return redirect("usuarios:lista_usuarios")