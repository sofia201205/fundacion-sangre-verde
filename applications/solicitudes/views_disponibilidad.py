import calendar
from datetime import date, datetime, timedelta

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
DIAS_CORTOS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]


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


def _nombre_dia(fecha):
    return DisponibilidadProfesional.DiaSemana(fecha.weekday()).label


def _texto_horario(bloques):
    """'9:00 a 13:00 y 15:00 a 18:00' a partir de los horarios de un día."""
    partes = [
        f"{b.hora_inicio.strftime('%H:%M')} a {b.hora_fin.strftime('%H:%M')}"
        for b in sorted(bloques, key=lambda b: b.hora_inicio)
    ]
    if len(partes) <= 1:
        return "".join(partes)
    return ", ".join(partes[:-1]) + " y " + partes[-1]


def _resumen(fechas, profesional, disponibilidades):
    """Para cada fecha: su horario, sus citas (con el paciente) y las horas libres."""
    atenciones = (
        Atencion.objects.filter(
            profesional=profesional, activa=True, fecha_atencion__range=(fechas[0], fechas[-1])
        )
        .select_related("solicitud", "solicitud__area", "beneficiario")
        .order_by("hora_atencion")
    )
    ahora = timezone.now()
    citas_por_fecha = {}
    for atencion in atenciones:
        momento = timezone.make_aware(datetime.combine(atencion.fecha_atencion, atencion.hora_atencion))
        if atencion.realizada:
            atencion.estado_cita = "Realizada"
        elif momento <= ahora:
            atencion.estado_cita = "Por confirmar"
        else:
            atencion.estado_cita = "Agendada"
        citas_por_fecha.setdefault(atencion.fecha_atencion, []).append(atencion)

    ahora_local = timezone.localtime().replace(tzinfo=None)
    hoy = ahora_local.date()

    dias = []
    for fecha in fechas:
        bloques = [d for d in disponibilidades if d.dia_semana == fecha.weekday()]
        horas = sorted({h for b in bloques for h in b.bloques()})
        citas = citas_por_fecha.get(fecha, [])
        # Puede haber más de una cita a la misma hora (datos antiguos): se muestran todas.
        por_hora = {}
        for cita in citas:
            por_hora.setdefault(cita.hora_atencion.replace(second=0, microsecond=0), []).append(cita)

        duracion = {h: b.duracion_minutos for b in bloques for h in b.bloques()}
        intervalos = []
        for cita in citas:
            inicio_cita = datetime.combine(fecha, cita.hora_atencion)
            intervalos.append((inicio_cita, inicio_cita + timedelta(minutes=duracion.get(cita.hora_atencion, 60))))

        def esta_libre(h):
            """Una hora está libre si todavía no pasa y no se cruza con ninguna cita."""
            inicio = datetime.combine(fecha, h)
            fin = inicio + timedelta(minutes=duracion.get(h, 60))
            if inicio <= ahora_local:
                return False
            return not any(inicio < c_fin and c_inicio < fin for c_inicio, c_fin in intervalos)

        libres = [h for h in horas if esta_libre(h)]
        todas = sorted(set(libres) | set(por_hora))
        filas = [{"hora": h, "atenciones": por_hora.get(h, [])} for h in todas]

        # Para que el día se lea fácil, las horas libres seguidas se juntan en un solo tramo.
        fin_de = {h: (datetime.combine(fecha, h) + timedelta(minutes=duracion[h])).time() for h in duracion}
        tramos = []
        for fila in filas:
            if fila["atenciones"]:
                tramos.append({"tipo": "cita", "hora": fila["hora"], "atenciones": fila["atenciones"]})
                continue
            fin = fin_de.get(fila["hora"], fila["hora"])
            anterior = tramos[-1] if tramos else None
            if anterior and anterior["tipo"] == "libre" and anterior["hasta"] == fila["hora"]:
                anterior["hasta"] = fin
                anterior["cantidad"] += 1
            else:
                tramos.append({"tipo": "libre", "hora": fila["hora"], "hasta": fin, "cantidad": 1})

        dias.append(
            {
                "fecha": fecha,
                "nombre_dia": _nombre_dia(fecha),
                "horario": _texto_horario(bloques),
                "filas": filas,
                "tramos": tramos,
                "citas": citas,
                "libres": len(libres),
                "pasado": fecha < hoy,
            }
        )
    return dias


def _armar_calendario(profesional, disponibilidades, anio, mes, hoy, dia_seleccionado):
    """Arma las semanas del mes con los días que tienen citas y los días que se atiende."""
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


def _proximo_dia_de_atencion(hoy, disponibilidades):
    """Al entrar sin elegir día: hoy si se atiende hoy; si no, el próximo día que se atiende."""
    dias_que_atiende = {d.dia_semana for d in disponibilidades}
    for n in range(7):
        fecha = hoy + timedelta(days=n)
        if fecha.weekday() in dias_que_atiende:
            return fecha
    return hoy


@login_required
def mi_disponibilidad(request):
    """Agenda del profesional (calendario + resumen) y configuración de sus horarios."""
    profesional = _obtener_profesional(request)

    if request.method == "POST":
        form = DisponibilidadForm(request.POST, profesional=profesional)
        if form.is_valid():
            form.guardar(profesional)
            return redirect("solicitudes:mi_disponibilidad")
    else:
        form = DisponibilidadForm(profesional=profesional)

    disponibilidades = list(
        DisponibilidadProfesional.objects.filter(profesional=profesional, activa=True)
    )

    # ---- Mi agenda: día elegido, calendario chico y resumen ----
    hoy = timezone.localdate()
    dia_seleccionado = _leer_dia(request.GET.get("dia")) or _proximo_dia_de_atencion(hoy, disponibilidades)
    if request.GET.get("mes") and not request.GET.get("dia"):
        anio, mes = _leer_mes(request.GET.get("mes"), hoy)
    else:
        anio, mes = dia_seleccionado.year, dia_seleccionado.month

    vista = "semana" if request.GET.get("vista") == "semana" else "dia"

    semanas = _armar_calendario(profesional, disponibilidades, anio, mes, hoy, dia_seleccionado)
    mes_anterior = f"{anio - 1}-12" if mes == 1 else f"{anio}-{mes - 1:02d}"
    mes_siguiente = f"{anio + 1}-01" if mes == 12 else f"{anio}-{mes + 1:02d}"

    if vista == "semana":
        lunes = dia_seleccionado - timedelta(days=dia_seleccionado.weekday())
        resumen = _resumen([lunes + timedelta(days=i) for i in range(7)], profesional, disponibilidades)
        domingo = lunes + timedelta(days=6)
        titulo_resumen = (
            f"Semana del {lunes.day} de {MESES[lunes.month - 1].lower()} "
            f"al {domingo.day} de {MESES[domingo.month - 1].lower()}"
        )
    else:
        resumen = _resumen([dia_seleccionado], profesional, disponibilidades)
        titulo_resumen = (
            f"{_nombre_dia(dia_seleccionado)} {dia_seleccionado.day} de "
            f"{MESES[dia_seleccionado.month - 1].lower()}"
        )

    total_citas = sum(len(d["citas"]) for d in resumen)
    total_libres = sum(d["libres"] for d in resumen)

    # ---- Mis horarios de atención ----
    horarios = sorted(disponibilidades, key=lambda d: (d.dia_semana, d.hora_inicio))

    return render(
        request,
        "solicitudes/mi_disponibilidad.html",
        {
            "form": form,
            "horarios": horarios,
            "hay_disponibilidad": bool(disponibilidades),
            "hoy": hoy,
            "dia_seleccionado": dia_seleccionado,
            "vista": vista,
            "semanas": semanas,
            "nombre_mes": f"{MESES[mes - 1]} {anio}",
            "mes_anterior": mes_anterior,
            "mes_siguiente": mes_siguiente,
            "dias_semana_cortos": DIAS_CORTOS,
            "resumen": resumen,
            "titulo_resumen": titulo_resumen,
            "total_citas": total_citas,
            "total_libres": total_libres,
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
