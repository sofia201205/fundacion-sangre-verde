"""Reserva de horas por el solicitante.

El solicitante elige una hora libre del profesional que el coordinador asignó a su
solicitud. Las horas libres salen de los horarios que el profesional configuró en
"Mi disponibilidad", sin las que ya tienen una atención.
"""
from datetime import date, datetime, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from applications.usuarios.models import Usuario

from .models import (
    AsignacionProfesional,
    Atencion,
    DisponibilidadProfesional,
    Solicitud,
    SolicitudAtencion,
)
from .views import _duracion_cita, _ya_ocurrio, bloquear_agenda

DIAS_A_MOSTRAR = 14


def datos_reserva(solicitud):
    """Profesional asignado y atención activa de una solicitud del solicitante."""
    solicitud_atencion = SolicitudAtencion.objects.filter(solicitud_origen=solicitud).first()
    if solicitud_atencion is None:
        return None, None, None
    asignacion = (
        AsignacionProfesional.objects.filter(
            solicitud=solicitud_atencion, estado_asignacion__iexact="Asignada"
        )
        .select_related("profesional")
        .first()
    )
    atencion = Atencion.objects.filter(solicitud=solicitud_atencion, activa=True).first()
    return solicitud_atencion, asignacion, atencion


def horas_libres(profesional, excluir_id=None, dias=DIAS_A_MOSTRAR):
    """Días con horas libres del profesional, desde hoy y por los próximos `dias` días."""
    hoy = timezone.localdate()
    ahora = timezone.localtime().replace(tzinfo=None)
    hasta = hoy + timedelta(days=dias - 1)

    horarios = list(DisponibilidadProfesional.objects.filter(profesional=profesional, activa=True))
    ocupadas = Atencion.objects.filter(
        profesional=profesional, activa=True, fecha_atencion__range=(hoy, hasta)
    )
    if excluir_id is not None:
        ocupadas = ocupadas.exclude(id_atencion=excluir_id)

    intervalos = {}
    for otra in ocupadas:
        inicio = datetime.combine(otra.fecha_atencion, otra.hora_atencion)
        fin = inicio + timedelta(minutes=_duracion_cita(profesional, otra.fecha_atencion, otra.hora_atencion))
        intervalos.setdefault(otra.fecha_atencion, []).append((inicio, fin))

    resultado = []
    for n in range(dias):
        fecha = hoy + timedelta(days=n)
        horas = []
        for horario in horarios:
            if horario.dia_semana != fecha.weekday():
                continue
            for hora in horario.bloques():
                inicio = datetime.combine(fecha, hora)
                if inicio <= ahora:
                    continue
                fin = inicio + timedelta(minutes=horario.duracion_minutos)
                if any(inicio < o_fin and o_inicio < fin for o_inicio, o_fin in intervalos.get(fecha, [])):
                    continue
                horas.append(hora)
        if horas:
            resultado.append({"fecha": fecha, "horas": sorted(horas)})
    return resultado


def _tipo_sugerido(solicitud_atencion):
    """Primera atención de la solicitud: entrevista inicial; las siguientes: seguimiento."""
    if Atencion.objects.filter(solicitud=solicitud_atencion).exists():
        return "Sesión de seguimiento"
    return "Entrevista inicial"


def _solicitante_actual(request):
    return get_object_or_404(
        Usuario,
        correo=request.user.email,
        estado_cuenta=True,
        rol__nombre_rol__iexact="Solicitante",
    )


def _leer_fecha(texto):
    try:
        return date.fromisoformat(texto or "")
    except ValueError:
        return None


def _leer_hora(texto):
    try:
        return datetime.strptime(texto or "", "%H:%M").time()
    except ValueError:
        return None


@login_required(login_url="/solicitudes/ingresar/")
def reservar_hora(request, pk):
    solicitante = _solicitante_actual(request)
    solicitud = get_object_or_404(Solicitud, pk=pk, solicitante=solicitante)
    solicitud_atencion, asignacion, atencion = datos_reserva(solicitud)

    contexto = {"solicitud": solicitud, "asignacion": asignacion, "atencion": atencion}

    if asignacion is None:
        contexto["estado"] = "sin_asignar"
        return render(request, "solicitudes/reservar_hora.html", contexto)

    profesional = asignacion.profesional
    if atencion is not None and atencion.realizada:
        contexto["estado"] = "realizada"
        return render(request, "solicitudes/reservar_hora.html", contexto)
    if atencion is not None and _ya_ocurrio(atencion):
        # La fecha pasó, pero el profesional todavía no confirma si se realizó.
        contexto["estado"] = "por_confirmar"
        return render(request, "solicitudes/reservar_hora.html", contexto)

    if request.method == "POST":
        fecha = _leer_fecha(request.POST.get("fecha"))
        hora = _leer_hora(request.POST.get("hora"))
        with transaction.atomic():
            # Mismo bloqueo que usa el profesional al agendar o cambiar una atención.
            bloquear_agenda(profesional)
            atencion = Atencion.objects.select_for_update().filter(
                solicitud=solicitud_atencion, activa=True
            ).first()
            if atencion is not None and (atencion.realizada or _ya_ocurrio(atencion)):
                return redirect("solicitudes:reservar_hora", pk=solicitud.pk)
            libres = horas_libres(profesional, excluir_id=atencion.id_atencion if atencion else None)
            disponible = any(d["fecha"] == fecha and hora in d["horas"] for d in libres)
            if not disponible:
                messages.error(request, "Esa hora ya no está disponible. Elige otra, por favor.")
                return redirect("solicitudes:reservar_hora", pk=solicitud.pk)
            if atencion is not None:
                atencion.fecha_atencion = fecha
                atencion.hora_atencion = hora
                atencion.save(update_fields=["fecha_atencion", "hora_atencion"])
            else:
                Atencion.objects.create(
                    solicitud=solicitud_atencion,
                    profesional=profesional,
                    beneficiario=solicitud_atencion.beneficiario,
                    fecha_atencion=fecha,
                    hora_atencion=hora,
                    tipo_atencion=_tipo_sugerido(solicitud_atencion),
                )
        messages.success(request, "Tu hora quedó reservada.")
        return redirect("solicitudes:reservar_hora", pk=solicitud.pk)

    if atencion is not None and request.GET.get("cambiar") != "1":
        contexto["estado"] = "reservada"
        return render(request, "solicitudes/reservar_hora.html", contexto)

    dias = horas_libres(profesional, excluir_id=atencion.id_atencion if atencion else None)
    elegido = _leer_fecha(request.GET.get("dia"))
    dia_actual = next((d for d in dias if d["fecha"] == elegido), dias[0] if dias else None)
    contexto.update(
        {
            "estado": "elegir",
            "cambiando": atencion is not None,
            "dias": dias,
            "dia_actual": dia_actual,
        }
    )
    return render(request, "solicitudes/reservar_hora.html", contexto)
