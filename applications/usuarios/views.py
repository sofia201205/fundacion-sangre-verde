from django.http import FileResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.http import HttpResponseForbidden
from django.core.exceptions import PermissionDenied
from django.views.decorators.http import require_POST
from django.db import transaction
from .models import Usuario, Rol
from .forms import GestionUsuarioForm, RegistroPublicoForm, PerfilUsuarioForm
from django.contrib.auth.models import Permission
from django.contrib import messages
from applications.voluntarios.models import Profesional
from applications.solicitudes.models import VinculoProfesional

def _sincronizar_rol(usuario, cuenta, area):
    rol = usuario.rol.nombre_rol.strip().lower()

    permisos = Permission.objects.filter(
        content_type__app_label="solicitudes",
        content_type__model="solicitud",
        codename__in=[
            "view_solicitud",
            "change_solicitud",
        ],
    )

    if rol in ["coordinador de área", "administrador general"]:
        cuenta.user_permissions.add(*permisos)
    else:
        cuenta.user_permissions.remove(*permisos)

    if rol == "coordinador de área":
        usuario.area_coordinacion = area
    else:
        usuario.area_coordinacion = None

    usuario.save(update_fields=["area_coordinacion"])

    if rol == "profesional":
        vinculo, _ = VinculoProfesional.objects.get_or_create(
            user=cuenta,
            defaults={"usuario": usuario},
        )

        if vinculo.usuario_id != usuario.pk:
            raise PermissionDenied

        Profesional.objects.update_or_create(
            usuario=usuario,
            defaults={
                "area": area,
                "activo": usuario.estado_cuenta and cuenta.is_active,
            },
        )
    else:
        Profesional.objects.filter(
            usuario=usuario
        ).update(activo=False)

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
        raise PermissionDenied
    usuarios = Usuario.objects.select_related("rol").all()

    return render(
        request,
        "usuarios/lista_usuarios.html",
        {"usuarios": usuarios},
    )


@login_required
def crear_usuario(request):
    if not _es_administrador_general(request.user):
        raise PermissionDenied

    if request.method == "POST":
        form = GestionUsuarioForm(request.POST)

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
                    usuario = form.save(commit=False)

                    cuenta = User(
                        username=correo,
                        email=correo,
                        is_active=usuario.estado_cuenta,
                        is_staff=False,
                        is_superuser=False,
                    )

                    cuenta.set_password(
                        form.cleaned_data["contrasena_hash"]
                    )
                    cuenta.save()

                    usuario.contrasena_hash = cuenta.password
                    usuario.save()

                    _sincronizar_rol(
                        usuario,
                        cuenta,
                        form.cleaned_data["area_atencion"],
                    )

                messages.success(
                    request,
                    "Usuario creado correctamente."
                )

                return redirect("usuarios:lista_usuarios")
    else:
        form = GestionUsuarioForm()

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
        raise PermissionDenied

    usuario = get_object_or_404(
        Usuario,
        id_usuario=usuario_id,
    )

    correo_anterior = usuario.correo
    rol_anterior = usuario.rol_id

    if request.method == "POST":
        form = GestionUsuarioForm(
            request.POST,
            instance=usuario,
        )

        if form.is_valid():
            if form.cleaned_data["correo"] != correo_anterior:
                form.add_error(
                    "correo",
                    "No se permite cambiar el correo de acceso."
                )
            else:
                User = get_user_model()

                with transaction.atomic():
                    cuentas = User.objects.select_for_update().filter(
                        email__iexact=correo_anterior
                    )

                    if cuentas.count() != 1:
                        form.add_error(
                            None,
                            "No se encontró una cuenta de acceso única."
                        )
                    else:
                        cuenta = cuentas.get()

                        if (
                            cuenta.is_superuser or cuenta.is_staff
                        ) and (
                            not request.user.is_superuser
                            or form.cleaned_data["rol"].pk != rol_anterior
                        ):
                            form.add_error(
                                None,
                                "Esta cuenta requiere administración especial."
                            )
                        else:
                            usuario = form.save(commit=False)

                            nueva_contrasena = form.cleaned_data.get(
                                "contrasena_hash"
                            )

                            if nueva_contrasena:
                                cuenta.set_password(nueva_contrasena)
                                cuenta.save(update_fields=["password"])
                                usuario.contrasena_hash = cuenta.password

                            usuario.save()

                            _sincronizar_rol(
                                usuario,
                                cuenta,
                                form.cleaned_data["area_atencion"],
                            )

                            messages.success(
                                request,
                                "Usuario actualizado correctamente."
                            )

                            return redirect("usuarios:lista_usuarios")
    else:
        form = GestionUsuarioForm(instance=usuario)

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
        form = RegistroPublicoForm(request.POST, request.FILES)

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


@login_required(login_url="/solicitudes/ingresar/")
def perfil_usuario(request):
    usuario = get_object_or_404(
    Usuario,
    correo__iexact=request.user.email,
    estado_cuenta=True,
    rol__nombre_rol__iexact="Solicitante",
)

    return render(
        request,
        "cuentas/perfil.html",
        {"usuario": usuario},
    )


@login_required(login_url="/solicitudes/ingresar/")
def editar_perfil_usuario(request):
    usuario = get_object_or_404(
    Usuario,
    correo__iexact=request.user.email,
    estado_cuenta=True,
    rol__nombre_rol__iexact="Solicitante",
)

    if request.method == "POST":
        form = PerfilUsuarioForm(
            request.POST,
            instance=usuario,
        )

        if form.is_valid():
            nuevo_correo = form.cleaned_data["correo"]

            User = get_user_model()

            correo_en_uso = User.objects.filter(
                email__iexact=nuevo_correo
            ).exclude(
                pk=request.user.pk
            ).exists()

            usuario_en_uso = User.objects.filter(
                username__iexact=nuevo_correo
            ).exclude(
                pk=request.user.pk
            ).exists()

            perfil_en_uso = Usuario.objects.filter(
            correo__iexact=nuevo_correo
            ).exclude(
             pk=usuario.pk
            ).exists()

            if correo_en_uso or usuario_en_uso or perfil_en_uso:
                form.add_error(
                    "correo",
                    "Ya existe una cuenta con este correo.",
                )
            else:
                with transaction.atomic():
                    usuario = form.save()

                    if request.user.email != nuevo_correo:
                        request.user.email = nuevo_correo
                        request.user.username = nuevo_correo
                        request.user.save(
                            update_fields=["email", "username"]
                        )

                    messages.success(
                        request,
                        "Tus datos fueron actualizados correctamente.",
                    )

                return redirect("usuarios:perfil_usuario")
    else:
        form = PerfilUsuarioForm(instance=usuario)

    return render(
        request,
        "cuentas/editar_perfil.html",
        {
            "form": form,
            "usuario": usuario,
        },
    )
@login_required
def descargar_documento_registro(request, usuario_id, tipo):
    if not _es_administrador_general(request.user):
        return HttpResponseForbidden(
            "No tienes permisos para ver los documentos de registro."
        )

    campos = {
        "ticar": "documento_ticar",
        "cedula": "documento_cedula",
    }

    if tipo not in campos:
        raise Http404("Documento no encontrado.")

    usuario = get_object_or_404(Usuario, pk=usuario_id)
    documento = getattr(usuario, campos[tipo])

    if not documento:
        raise Http404("El usuario no adjuntó este documento.")

    try:
        archivo = documento.open("rb")
    except (OSError, ValueError):
        raise Http404("El archivo no está disponible.")

    respuesta = FileResponse(
        archivo,
        as_attachment=True,
        filename=documento.name.rsplit("/", 1)[-1],
        content_type="application/octet-stream",
    )
    respuesta["Cache-Control"] = "private, no-store"
    return respuesta
