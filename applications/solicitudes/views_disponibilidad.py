import calendar
from datetime import date

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms_disponibilidad import DisponibilidadForm
from .models import Atencion, DisponibilidadProfesional
from .views import _obtener_profesional

MESES = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]


def _leer_mes(valor, hoy):
    """Convierte '2026-12' en (2026, 12). Si no es válido, usa el mes actual."""
    try:
        anio, mes = (int(x) for x in valor.split("-"))
        if 1 <= mes <= 12 and 2000 <= anio <= 2100:
            return anio, mes
    except (AttributeError, ValueError):
        pass
    return hoy.year, hoy.month


def _leer_dia(valor):
    try:
        return date.fromisoformat(valor)
    except (TypeError, ValueError):
        return None


def _armar_calendario(profesional, disponibilidades, anio, mes, hoy, dia_seleccionado):
    """Arma las semanas del mes con los días que tienen atenciones y disponibilidad."""
    semanas_fechas = calendar.Calendar(firstweekday=0).monthdatescalendar(anio, mes)
    primer_dia = semanas_fechas[0][0]
    ultimo_dia = semanas_fechas[-1][-1]

    citas_por_dia = {}
    for atencion in Atencion.objects.filter(
        profesional=profesional,
        activa=True,
        fecha_atencion__range=(primer_dia, ultimo_dia),
    ).only("fecha_atencion"):
        citas_por_dia[atencion.fecha_atencion] = citas_por_dia.get(atencion.fecha_atencion, 0) + 1

    dias_con_horario = {d.dia_semana for d in disponibilidades}

    semanas = []
    for semana in semanas_fechas:
        fila = []
        for fecha in semana:
            fila.append(
                {
                    "fecha": fecha,
                    "en_mes": fecha.month == mes,
                    "es_hoy": fecha == hoy,
                    "disponible": fecha.weekday() in dias_con_horario,
                    "citas": citas_por_dia.get(fecha, 0),
                    "seleccionado": fecha == dia_seleccionado,
                }
            )
        semanas.append(fila)
    return semanas


@login_required
def mi_disponibilidad(request):
    """Permite al profesional ver y agregar sus horarios de atención y revisar su calendario."""
    profesional = _obtener_profesional(request)

    if request.method == "POST":
        form = DisponibilidadForm(request.POST, profesional=profesional)
        if form.is_valid():
            disponibilidad = form.save(commit=False)
            disponibilidad.profesional = profesional
            disponibilidad.save()
            return redirect("solicitudes:mi_disponibilidad")
    else:
        form = DisponibilidadForm(profesional=profesional)

    disponibilidades = list(
        DisponibilidadProfesional.objects.filter(profesional=profesional, activa=True)
    )

    dias = []
    for valor, nombre in DisponibilidadProfesional.DiaSemana.choices:
        bloques = [d for d in disponibilidades if d.dia_semana == valor]
        dias.append({"nombre": nombre, "bloques": bloques})

    total_horas = sum(len(d.bloques()) for d in disponibilidades)

    # ---- Calendario del mes ----
    hoy = timezone.localdate()
    dia_seleccionado = _leer_dia(request.GET.get("dia"))
    if dia_seleccionado:
        anio, mes = dia_seleccionado.year, dia_seleccionado.month
    else:
        anio, mes = _leer_mes(request.GET.get("mes"), hoy)

    semanas = _armar_calendario(profesional, disponibilidades, anio, mes, hoy, dia_seleccionado)
    mes_anterior = f"{anio - 1}-12" if mes == 1 else f"{anio}-{mes - 1:02d}"
    mes_siguiente = f"{anio + 1}-01" if mes == 12 else f"{anio}-{mes + 1:02d}"

    detalle_dia = None
    if dia_seleccionado:
        horas_disponibles = []
        for d in disponibilidades:
            if d.dia_semana == dia_seleccionado.weekday():
                horas_disponibles.extend(d.bloques())
        atenciones_dia = list(
            Atencion.objects.filter(
                profesional=profesional, activa=True, fecha_atencion=dia_seleccionado
            )
            .select_related("solicitud", "beneficiario")
            .order_by("hora_atencion")
        )
        horas_ocupadas = {a.hora_atencion.replace(second=0, microsecond=0) for a in atenciones_dia}
        detalle_dia = {
            "fecha": dia_seleccionado,
            "nombre_dia": DisponibilidadProfesional.DiaSemana(dia_seleccionado.weekday()).label,
            "atenciones": atenciones_dia,
            "horas": [
                {"hora": h, "ocupada": h in horas_ocupadas} for h in sorted(horas_disponibles)
            ],
        }

    return render(
        request,
        "solicitudes/mi_disponibilidad.html",
        {
            "form": form,
            "dias": dias,
            "total_horas": total_horas,
            "hay_disponibilidad": bool(disponibilidades),
            "semanas": semanas,
            "nombre_mes": f"{MESES[mes - 1]} {anio}",
            "mes_anterior": mes_anterior,
            "mes_siguiente": mes_siguiente,
            "dias_semana_cortos": ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"],
            "detalle_dia": detalle_dia,
        },
    )


@login_required
def eliminar_disponibilidad(request, disponibilidad_id):
    if request.method != "POST":
        raise PermissionDenied

    profesional = _obtener_profesional(request)
    disponibilidad = get_object_or_404(
        DisponibilidadProfesional,
        id_disponibilidad=disponibilidad_id,
        profesional=profesional,
        activa=True,
    )
    disponibilidad.activa = False
    disponibilidad.save(update_fields=["activa"])
    return redirect("solicitudes:mi_disponibilidad")
