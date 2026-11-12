from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import TemplateView

from .forms import AtencionForm
from .models import AsignacionProfesional, Atencion, VinculoProfesional


def _obtener_profesional(request):
    try:
        vinculo = request.user.vinculo_profesional
    except VinculoProfesional.DoesNotExist:
        raise PermissionDenied

    usuario_actual = vinculo.usuario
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


@login_required
def editar_atencion(request, atencion_id):
    usuario_actual = _obtener_profesional(request)

    atencion = get_object_or_404(
        Atencion.objects.select_related("solicitud", "solicitud__beneficiario"),
        id_atencion=atencion_id,
        profesional=usuario_actual,
    )
    if not atencion.activa:
        raise PermissionDenied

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
def historial_atenciones(request):
    usuario_actual = _obtener_profesional(request)

    atenciones = (
        Atencion.objects.filter(profesional=usuario_actual)
        .select_related("solicitud", "beneficiario")
        .order_by("-fecha_atencion", "-hora_atencion", "-id_atencion")
    )

    return render(
        request,
        "solicitudes/historial_atenciones.html",
        {"atenciones": atenciones},
    )


class SolicitudesCoordinadorView(TemplateView):
    template_name = "solicitudes/coordinador_lista.html"