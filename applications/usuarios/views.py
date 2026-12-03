from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.http import HttpResponseForbidden
from django.views.decorators.http import require_POST
from django.db import transaction
from .models import Usuario, Rol
from .forms import UsuarioForm, RegistroPublicoForm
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
            correo_anterior = Usuario.objects.get(
                pk=usuario.pk
            ).correo

            nueva_contrasena = form.cleaned_data.get(
                "contrasena_hash"
            )

            if form.cleaned_data["correo"] != correo_anterior:
                form.add_error(
                    "correo",
                    "El cambio de correo requiere actualizar la cuenta de acceso."
                )

            elif nueva_contrasena:
                User = get_user_model()

                with transaction.atomic():
                    cuentas = User.objects.select_for_update().filter(
                        email__iexact=correo_anterior
                    )

                    if cuentas.count() == 1:
                        cuenta = cuentas.get()
                        cuenta.set_password(nueva_contrasena)
                        cuenta.save(update_fields=["password"])

                        usuario = form.save(commit=False)
                        usuario.contrasena_hash = cuenta.password
                        usuario.save()

                        return redirect("usuarios:lista_usuarios")

                    form.add_error(
                        None,
                        "No se encontró una cuenta de acceso única asociada al usuario."
                    )

            else:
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

def registrar_cuenta(request):
    if request.method == "POST":
        form = RegistroPublicoForm(request.POST)

        if form.is_valid():
            User = get_user_model()
            correo = form.cleaned_data["correo"]

            if (
                User.objects.filter(email__iexact=correo).exists()
                or User.objects.filter(username__iexact=correo).exists()
            ):
                form.add_error(
                    "correo",
                    "Ya existe una cuenta con este correo."
                )
            else:
                with transaction.atomic():
                    rol = Rol.objects.get(
                        nombre_rol="Solicitante"
                    )

                    usuario = form.save(commit=False)
                    usuario.rol = rol

                    cuenta = User(
                        username=correo,
                        email=correo,
                        is_staff=False,
                        is_superuser=False,
                        is_active=False,
                    )

                    cuenta.set_password(
                        form.cleaned_data["contrasena_hash"]
                    )
                    cuenta.save()

                    usuario.contrasena_hash = cuenta.password
                    usuario.estado_cuenta = False
                    usuario.save()

                return render(
                    request,
                    "usuarios/registro_exitoso.html",
                )

    else:
        form = RegistroPublicoForm()

    return render(
        request,
        "usuarios/registro_publico.html",
        {"form": form},
    )


@login_required
@require_POST
def habilitar_usuario(request, usuario_id):
    if not _es_administrador_general(request.user):
        return HttpResponseForbidden(
            "Solo el Administrador general puede habilitar usuarios."
        )

    with transaction.atomic():
        usuario = get_object_or_404(
            Usuario.objects.select_for_update(),
            id_usuario=usuario_id,
        )

        User = get_user_model()

        cuentas = User.objects.select_for_update().filter(
            email__iexact=usuario.correo
        )

        if cuentas.count() != 1:
            return HttpResponseForbidden(
                "No se encontró una cuenta de acceso única."
            )

        cuenta = cuentas.get()

        if cuenta.is_superuser or cuenta.is_staff:
            return HttpResponseForbidden(
                "Esta cuenta requiere administración especial."
            )

        cuenta.is_active = True
        cuenta.save(update_fields=["is_active"])

        usuario.estado_cuenta = True
        usuario.save(update_fields=["estado_cuenta"])

    return redirect("usuarios:lista_usuarios")
