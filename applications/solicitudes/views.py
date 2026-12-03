from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AtencionForm
from .models import AsignacionProfesional, Atencion, VinculoProfesional


def _obtener_profesional(request):
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated or not user.is_active:
        raise PermissionDenied

    try:
        vinculo = user.vinculo_profesional
    except VinculoProfesional.DoesNotExist:
        raise PermissionDenied

    usuario_actual = vinculo.usuario
    if not usuario_actual.estado_cuenta:
        raise PermissionDenied

    if usuario_actual.rol.nombre_rol.strip().lower() != "profesional":
        raise PermissionDenied

    return usuario_actual


@login_required
def solicitudes_asignadas(request):
    usuario_actual = _obtener_profesional(request)

    asignaciones = (
        AsignacionProfesional.objects.filter(profesional=usuario_actual)
        .select_related("solicitud", "solicitud__area")
        .prefetch_related(
            Prefetch(
                "solicitud__atenciones",
                queryset=Atencion.objects.filter(activa=True),
                to_attr="atenciones_activas",
            )
        )
        .order_by("-solicitud__fecha_hora_recepcion", "-fecha_asignacion")
    )

    return render(
        request,
        "solicitudes/solicitudes_asignadas.html",
        {"asignaciones": asignaciones},
    )


@login_required
def detalle_solicitud(request, solicitud_id):
    usuario_actual = _obtener_profesional(request)

    asignacion = get_object_or_404(
        AsignacionProfesional.objects.select_related(
            "solicitud",
            "solicitud__area",
            "solicitud__solicitante",
        ),
        solicitud_id=solicitud_id,
        profesional=usuario_actual,
    )

    return render(
        request,
        "solicitudes/detalle_solicitud.html",
        {"solicitud": asignacion.solicitud},
    )


@login_required
def registrar_atencion(request, solicitud_id):
    usuario_actual = _obtener_profesional(request)

    asignacion = get_object_or_404(
        AsignacionProfesional.objects.select_related("solicitud", "solicitud__beneficiario"),
        solicitud_id=solicitud_id,
        profesional=usuario_actual,
    )
    solicitud = asignacion.solicitud

    atencion_activa = Atencion.objects.filter(solicitud=solicitud, activa=True).first()
    if atencion_activa is not None:
        return redirect("solicitudes:editar_atencion", atencion_id=atencion_activa.id_atencion)

    if request.method == "POST":
        form = AtencionForm(request.POST, solicitud=solicitud)
        if form.is_valid():
            try:
                with transaction.atomic():
                    existente = (
                        Atencion.objects.select_for_update()
                        .filter(solicitud=solicitud, activa=True)
                        .first()
                    )
                    if existente is not None:
                        return redirect(
                            "solicitudes:editar_atencion", atencion_id=existente.id_atencion
                        )
                    atencion = form.save(commit=False)
                    atencion.solicitud = solicitud
                    atencion.profesional = usuario_actual
                    atencion.beneficiario = solicitud.beneficiario
                    atencion.activa = True
                    atencion.save()
            except IntegrityError:
                existente = Atencion.objects.filter(solicitud=solicitud, activa=True).first()
                if existente is not None:
                    return redirect(
                        "solicitudes:editar_atencion", atencion_id=existente.id_atencion
                    )
                raise
            return redirect("solicitudes:solicitudes_asignadas")
    else:
        form = AtencionForm(solicitud=solicitud)

    return render(
        request,
        "solicitudes/registrar_atencion.html",
        {"form": form, "solicitud": solicitud},
    )


def _asignacion_vigente(solicitud, profesional):
    return AsignacionProfesional.objects.filter(
        solicitud=solicitud,
        profesional=profesional,
        estado_asignacion__iexact="Asignada",
    ).exists()


def _obtener_atencion_editable(request, atencion_id):
    usuario_actual = _obtener_profesional(request)

    atencion = get_object_or_404(
        Atencion.objects.select_related("solicitud", "solicitud__beneficiario"),
        id_atencion=atencion_id,
        profesional=usuario_actual,
    )
    if not atencion.activa:
        raise PermissionDenied

    if not _asignacion_vigente(atencion.solicitud, usuario_actual):
        raise PermissionDenied

    return usuario_actual, atencion


@login_required
def editar_atencion(request, atencion_id):
    usuario_actual, atencion = _obtener_atencion_editable(request, atencion_id)
    solicitud = atencion.solicitud

    if request.method == "POST":
        form = AtencionForm(request.POST, instance=atencion, solicitud=solicitud)
        if form.is_valid():
            atencion_editada = form.save(commit=False)
            atencion_editada.solicitud = solicitud
            atencion_editada.profesional = usuario_actual
            atencion_editada.beneficiario = solicitud.beneficiario
            atencion_editada.save()
            return redirect("solicitudes:historial_atenciones")
    else:
        form = AtencionForm(instance=atencion, solicitud=solicitud)

    return render(
        request,
        "solicitudes/editar_atencion.html",
        {"form": form, "solicitud": solicitud, "atencion": atencion},
    )


@login_required
def eliminar_atencion(request, atencion_id):
    if request.method != "POST":
        raise PermissionDenied

    usuario_actual, atencion = _obtener_atencion_editable(request, atencion_id)
    atencion.activa = False
    atencion.save(update_fields=["activa"])
    return redirect("solicitudes:historial_atenciones")


@login_required
def historial_atenciones(request):
    usuario_actual = _obtener_profesional(request)

    atenciones = list(
        Atencion.objects.filter(profesional=usuario_actual)
        .select_related("solicitud", "beneficiario")
        .order_by("-fecha_atencion", "-hora_atencion", "-id_atencion")
    )

    solicitud_ids = [a.solicitud_id for a in atenciones if a.activa]
    asignaciones_vigentes = set(
        AsignacionProfesional.objects.filter(
            profesional=usuario_actual,
            solicitud_id__in=solicitud_ids,
            estado_asignacion__iexact="Asignada",
        ).values_list("solicitud_id", flat=True)
    )
    for a in atenciones:
        a.puede_editar = a.activa and a.solicitud_id in asignaciones_vigentes

    return render(
        request,
        "solicitudes/historial_atenciones.html",
        {"atenciones": atenciones},
    )
