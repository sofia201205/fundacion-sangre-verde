import logging
import re
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .models import CoincidenciaPermuta, DocumentoPermuta, SolicitudPermuta, validar_archivo_ticar

logger = logging.getLogger(__name__)


def _enviar_correo_seguro(subject, message, recipient_list):
    try:
        enviados = send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            fail_silently=False,
        )
        return enviados > 0
    except Exception:
        logger.exception("Error enviando correo a %s", recipient_list)
        return False


# MAR04 y MAR06: Crear solicitud de permuta y notificar al administrador (RF28)
@login_required
def crear_solicitud_permuta(request):
    contexto = {}

    if request.method == 'POST':
        ciudad_origen = request.POST.get('ciudad_origen', '').strip()
        ciudad_destino = request.POST.get('ciudad_destino', '').strip()
        grado = request.POST.get('grado', '').strip()
        credencial = request.FILES.get('credencial_ticar')

        contexto = {
            'ciudad_origen': ciudad_origen,
            'ciudad_destino': ciudad_destino,
            'grado': grado,
        }

        if not (ciudad_origen and ciudad_destino and grado and credencial):
            messages.error(request, 'Todos los campos y la credencial TICAR son obligatorios.')
            return render(request, 'permutas/crear_permuta.html', contexto)

        patron_ciudad = re.compile(r'^[A-Za-zÁÉÍÓÚáéíóúÑñÜü\s\-\.]{3,60}$')
        if not patron_ciudad.match(ciudad_origen) or not patron_ciudad.match(ciudad_destino):
            messages.error(request, 'Las ciudades ingresadas contienen caracteres inválidos. Usa solo letras (ej. Santiago, Coquimbo).')
            return render(request, 'permutas/crear_permuta.html', contexto)

        if ciudad_origen.lower() == ciudad_destino.lower():
            messages.error(request, 'La ciudad de origen y la ciudad de destino no pueden ser iguales.')
            return render(request, 'permutas/crear_permuta.html', contexto)

        try:
            validar_archivo_ticar(credencial)
        except ValidationError as exc:
            messages.error(request, exc.message)
            return render(request, 'permutas/crear_permuta.html', contexto)

        estado_correo = {'ok': False}

        with transaction.atomic():
            permuta = SolicitudPermuta.objects.create(
                solicitante=request.user,
                ciudad_origen=ciudad_origen,
                ciudad_destino=ciudad_destino,
                grado=grado,
                estado='pendiente',
            )
            doc = DocumentoPermuta(permuta=permuta, archivo=credencial)
            doc.full_clean()
            doc.save()

            def _notificar_creacion():
                estado_correo['ok'] = _enviar_correo_seguro(
                    subject="Nueva solicitud de permuta pendiente de revisión",
                    message=f"El funcionario {request.user.get_full_name()} ({request.user.email}) ha registrado una solicitud de permuta de {ciudad_origen} a {ciudad_destino}.",
                    recipient_list=[settings.DEFAULT_FROM_EMAIL],
                )

            transaction.on_commit(_notificar_creacion)

        if estado_correo['ok']:
            messages.success(request, 'Solicitud registrada en estado "Pendiente de revisión". Te notificaremos por correo cuando sea validada.')
        else:
            messages.warning(request, 'Solicitud registrada en estado "Pendiente de revisión", pero no se pudo enviar el correo de aviso al administrador.')
        return redirect('lista_permutas')

    return render(request, 'permutas/crear_permuta.html', contexto)


# MAR07, MAR08 y MAR09: Ver permutas aprobadas, coincidencias y datos de contacto (RF30-RF33)
@login_required
def lista_permutas(request):
    permutas_aprobadas = SolicitudPermuta.objects.filter(estado='aprobada').select_related('solicitante').order_by('-fecha_creacion')
    mis_solicitudes = SolicitudPermuta.objects.filter(solicitante=request.user).order_by('-fecha_creacion')

    coincidencias = CoincidenciaPermuta.objects.filter(
        Q(permuta_1__solicitante=request.user) | Q(permuta_2__solicitante=request.user),
        permuta_1__estado='aprobada',
        permuta_2__estado='aprobada',
    ).select_related('permuta_1__solicitante', 'permuta_2__solicitante')

    permutas_compatibles = []
    for c in coincidencias:
        otra_permuta = c.permuta_2 if c.permuta_1.solicitante == request.user else c.permuta_1
        permutas_compatibles.append(otra_permuta)

    return render(request, 'permutas/lista_permutas.html', {
        'permutas_aprobadas': permutas_aprobadas,
        'permutas_compatibles': permutas_compatibles,
        'mis_solicitudes': mis_solicitudes,
    })


def aprobar_solicitud_permuta(permuta_id, campos_extra=None, notificar=True):
    estado_correo = {'ok': False}

    with transaction.atomic():
        permuta = SolicitudPermuta.objects.select_for_update().get(pk=permuta_id)
        if permuta.estado != 'pendiente':
            return False, permuta, False

        if campos_extra:
            for campo, valor in campos_extra.items():
                setattr(permuta, campo, valor)

        permuta.estado = 'aprobada'
        permuta.motivo_rechazo = ''
        permuta.full_clean()
        permuta.save()

        if notificar:
            def _post_aprobacion():
                estado_correo['ok'] = _enviar_correo_seguro(
                    subject="Tu solicitud de permuta fue aprobada",
                    message=f"Hola {permuta.solicitante.first_name}, tu solicitud de permuta ({permuta.ciudad_origen} -> {permuta.ciudad_destino}) ya está publicada en el banco.",
                    recipient_list=[permuta.solicitante.email],
                )
                detectar_y_notificar_coincidencias(permuta)

            transaction.on_commit(_post_aprobacion)

    return True, permuta, estado_correo['ok']


def rechazar_solicitud_permuta(permuta_id, motivo, campos_extra=None, notificar=True):
    estado_correo = {'ok': False}

    with transaction.atomic():
        permuta = SolicitudPermuta.objects.select_for_update().get(pk=permuta_id)
        if permuta.estado != 'pendiente':
            return False, permuta, False

        if campos_extra:
            for campo, valor in campos_extra.items():
                setattr(permuta, campo, valor)

        permuta.estado = 'rechazada'
        permuta.motivo_rechazo = motivo
        permuta.full_clean()
        permuta.save()

        if notificar:
            def _post_rechazo():
                estado_correo['ok'] = _enviar_correo_seguro(
                    subject="Tu solicitud de permuta fue rechazada",
                    message=f"Hola {permuta.solicitante.first_name}, tu solicitud fue rechazada por el siguiente motivo:\n\n{motivo}\n\nPuedes ingresar una nueva solicitud corrigiendo los antecedentes.",
                    recipient_list=[permuta.solicitante.email],
                )

            transaction.on_commit(_post_rechazo)

    return True, permuta, estado_correo['ok']


def rechazar_solicitud_permuta(permuta_id, motivo, campos_extra=None):
    estado_correo = {'ok': False}

    with transaction.atomic():
        permuta = SolicitudPermuta.objects.select_for_update().get(pk=permuta_id)
        if permuta.estado != 'pendiente':
            return False, permuta, False

        if campos_extra:
            for campo, valor in campos_extra.items():
                setattr(permuta, campo, valor)

        permuta.estado = 'rechazada'
        permuta.motivo_rechazo = motivo
        permuta.full_clean()
        permuta.save()

        def _post_rechazo():
            estado_correo['ok'] = _enviar_correo_seguro(
                subject="Tu solicitud de permuta fue rechazada",
                message=f"Hola {permuta.solicitante.first_name}, tu solicitud fue rechazada por el siguiente motivo:\n\n{motivo}\n\nPuedes ingresar una nueva solicitud corrigiendo los antecedentes.",
                recipient_list=[permuta.solicitante.email],
            )

        transaction.on_commit(_post_rechazo)

    return True, permuta, estado_correo['ok']

# MAR05 y MAR06: Revisión administrativa (Aprobar o Rechazar con motivo) (RF29)
@login_required
@permission_required('permutas.revisar_permuta', raise_exception=True)
def revisar_permutas_admin(request):
    pendientes = SolicitudPermuta.objects.filter(
        estado='pendiente'
    ).select_related('solicitante').prefetch_related('documentos').order_by('fecha_creacion')

    if request.method == 'POST':
        permuta_id = request.POST.get('permuta_id')
        accion = request.POST.get('accion')
        motivo = request.POST.get('motivo', '').strip()
        get_object_or_404(SolicitudPermuta, pk=permuta_id)

        if accion == 'aprobar':
            procesada, permuta, correo_ok = aprobar_solicitud_permuta(permuta_id)
            if not procesada:
                messages.warning(request, f'Esta solicitud ya fue revisada anteriormente (estado actual: {permuta.get_estado_display()}).')
            elif correo_ok:
                messages.success(request, 'Permuta aprobada, publicada y verificada para coincidencias.')
            else:
                messages.warning(request, 'Permuta aprobada y publicada, pero falló el envío del correo de notificación.')

        elif accion == 'rechazar':
            if not motivo:
                messages.error(request, 'Debes indicar un motivo obligatorio para rechazar la solicitud.')
                return redirect('revisar_permutas_admin')

            procesada, permuta, correo_ok = rechazar_solicitud_permuta(permuta_id, motivo)
            if not procesada:
                messages.warning(request, f'Esta solicitud ya fue revisada anteriormente (estado actual: {permuta.get_estado_display()}).')
            elif correo_ok:
                messages.info(request, 'Solicitud rechazada y notificada al funcionario.')
            else:
                messages.warning(request, 'Solicitud rechazada, pero no se pudo enviar el correo de notificación al funcionario.')

        return redirect('revisar_permutas_admin')

    return render(request, 'permutas/revisar_admin.html', {'pendientes': pendientes})

# MAR08 y MAR09: Algoritmo de coincidencia recíproca y notificación por correo (RF31-RF32)

def detectar_y_notificar_coincidencias(nueva_permuta):
    compatibles = SolicitudPermuta.objects.filter(
        estado='aprobada',
        ciudad_origen__iexact=nueva_permuta.ciudad_destino,
        ciudad_destino__iexact=nueva_permuta.ciudad_origen
    ).exclude(solicitante=nueva_permuta.solicitante)

    for candidata in compatibles:
        p1, p2 = sorted([nueva_permuta, candidata], key=lambda x: x.id)
        coincidencia, creada = CoincidenciaPermuta.objects.get_or_create(permuta_1=p1, permuta_2=p2)
        if creada:
            enviados_ok = 0
            for func in [p1.solicitante, p2.solicitante]:
                ok = _enviar_correo_seguro(
                    subject="¡Nueva coincidencia compatible en el Banco de Permutas!",
                    message=(
                        f"Hola {func.first_name},\n\n"
                        "Se ha detectado un funcionario con ciudades de origen y destino recíprocas a tu solicitud.\n"
                        "Ingresa al Banco de Permutas en la plataforma para revisar sus datos de contacto y coordinar."
                    ),
                    recipient_list=[func.email],
                )
                if ok:
                    enviados_ok += 1

            if enviados_ok == 0:
                coincidencia.estado = 'Error al notificar'
                coincidencia.save(update_fields=['estado'])


@login_required
@permission_required('permutas.revisar_permuta', raise_exception=True)
def descargar_credencial(request, documento_id):
    from django.http import FileResponse, Http404
    from pathlib import Path

    documento = get_object_or_404(
        DocumentoPermuta,
        pk=documento_id,
    )

    try:
        archivo = documento.archivo.open("rb")
    except (OSError, ValueError):
        raise Http404("Documento no disponible.")

    respuesta = FileResponse(
        archivo,
        as_attachment=True,
        filename=Path(documento.archivo.name).name,
        content_type="application/octet-stream",
    )

    respuesta["Cache-Control"] = "private, no-store"
    respuesta["X-Content-Type-Options"] = "nosniff"

    return respuesta
