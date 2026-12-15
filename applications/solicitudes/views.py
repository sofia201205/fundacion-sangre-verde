from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, ListView, TemplateView
from django.views.generic.edit import FormMixin
from django.http import Http404, FileResponse
from django.contrib.auth import get_user_model
from django.contrib.auth.views import LoginView, PasswordResetConfirmView
from django.urls import reverse

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from applications.voluntarios.models import Profesional
from applications.usuarios.models import Usuario

from .forms import AtencionForm, AsignacionSolicitudForm, EstadoSolicitudForm, RevisionSolicitudForm
from .validadores import normalizar_rut_beneficiario
from .notificaciones import enviar_correo_cambio_estado
from .models import (
    AsignacionProfesional,
    AsignacionSolicitud,
    Atencion,
    Beneficiario,
    NotificacionSolicitud,
    SolicitudAtencion,
    VinculoProfesional,
    Solicitud,
    RevisionSolicitud,
)


def _obtener_titular(solicitante):
    """Reutiliza el titular del mismo usuario sin reescribir datos históricos."""
    rut = normalizar_rut_beneficiario(solicitante.rut)
    titulares = Beneficiario.objects.filter(usuario=solicitante)
    actual = titulares.filter(rut=rut).first()
    if actual is not None:
        return actual

    # Los registros anteriores pueden conservar puntos, espacios o una k.
    for anterior in titulares.order_by("pk"):
        try:
            rut_anterior = normalizar_rut_beneficiario(anterior.rut)
        except ValidationError:
            continue
        if rut_anterior == rut:
            return anterior

    titular, _ = Beneficiario.objects.get_or_create(
        usuario=solicitante,
        rut=rut,
        defaults={
            "nombres": solicitante.nombres,
            "apellidos": solicitante.apellidos,
            "tipo_beneficiario": solicitante.tipo_solicitante,
            "vinculo_funcionario": "Titular",
        },
    )
    return titular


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

def _es_coordinador_o_admin(user):
    if not user or not user.is_authenticated:
        return False

    if user.is_superuser:
        return True

    correo = user.email or user.username

    try:
        usuario = Usuario.objects.select_related("rol").get(correo=correo)
    except Usuario.DoesNotExist:
        return False

    if not usuario.estado_cuenta or not usuario.rol:
        return False

    rol = usuario.rol.nombre_rol.strip().lower()

    return rol in ["coordinador de área", "administrador general"]

def _solicitudes_por_area(user, queryset):
    if not _es_coordinador_o_admin(user):
        raise PermissionDenied

    if user.is_superuser:
        return queryset

    usuario = Usuario.objects.select_related(
        "rol", "area_coordinacion"
    ).get(correo=user.email or user.username)

    rol = usuario.rol.nombre_rol.strip().lower()

    if rol == "administrador general":
        return queryset

    if not usuario.area_coordinacion_id:
        return queryset.none()

    return queryset.filter(
        area_id=usuario.area_coordinacion_id
    )

class LoginPorRolView(LoginView):
    template_name = "solicitudes/ingresar.html"

    def get_success_url(self):
        user = self.request.user

        if _es_coordinador_o_admin(user):
            return reverse("solicitudes:coordinador_lista")

        try:
            _obtener_profesional(self.request)
            return reverse("solicitudes:solicitudes_asignadas")
        except PermissionDenied:
            return reverse("core:inicio")

class RecuperarContrasenaConfirmView(PasswordResetConfirmView):

    @transaction.atomic
    def form_valid(self, form):
        respuesta = super().form_valid(form)
        cuenta = self.user

        perfiles = Usuario.objects.filter(
            correo=cuenta.email
        )

        if perfiles.count() == 1 and cuenta.email:
            perfiles.update(
                contrasena_hash=cuenta.password
            )

        return respuesta

def _ya_ocurrio(atencion):
    """Una atención agendada pasa a ser realizada cuando llega su fecha y hora."""
    from datetime import datetime

    from django.utils import timezone

    momento = timezone.make_aware(datetime.combine(atencion.fecha_atencion, atencion.hora_atencion))
    return momento <= timezone.now()


def _duracion_cita(profesional, fecha, hora):
    """Minutos que dura una cita: la duración del horario del profesional que incluye esa hora.
    Si la hora está fuera de sus horarios, se considera 1 hora."""
    from .models import DisponibilidadProfesional

    for disponibilidad in DisponibilidadProfesional.objects.filter(
        profesional=profesional, activa=True, dia_semana=fecha.weekday()
    ):
        if disponibilidad.hora_inicio <= hora < disponibilidad.hora_fin:
            return disponibilidad.duracion_minutos
    return 60


def _hora_ocupada(form, profesional, excluir_id=None):
    """Evita que un profesional tenga dos atenciones activas que se superpongan el mismo día."""
    from datetime import datetime, timedelta

    fecha = form.cleaned_data.get("fecha_atencion")
    hora = form.cleaned_data.get("hora_atencion")
    if not fecha or not hora:
        return False

    inicio = datetime.combine(fecha, hora)
    fin = inicio + timedelta(minutes=_duracion_cita(profesional, fecha, hora))
    otras = Atencion.objects.filter(profesional=profesional, activa=True, fecha_atencion=fecha)
    if excluir_id is not None:
        otras = otras.exclude(id_atencion=excluir_id)

    for otra in otras.order_by("hora_atencion"):
        otra_inicio = datetime.combine(fecha, otra.hora_atencion)
        otra_fin = otra_inicio + timedelta(minutes=_duracion_cita(profesional, fecha, otra.hora_atencion))
        if inicio < otra_fin and otra_inicio < fin:
            form.add_error(
                "hora_atencion",
                f"Se cruza con tu atención del {fecha.strftime('%d/%m/%Y')} de "
                f"{otra_inicio.strftime('%H:%M')} a {otra_fin.strftime('%H:%M')} "
                f"(solicitud #{otra.solicitud_id}). Elige otra hora.",
            )
            return True
    return False


def _estado_cita(cita):
    """Un solo nombre para el estado de la atención en todas las páginas del profesional."""
    if cita is None:
        return "Esperando reserva"
    if cita.realizada:
        return "Realizada"
    if _ya_ocurrio(cita):
        return "Por confirmar"
    return "Agendada"


def bloquear_agenda(profesional):
    """Bloquea la agenda del profesional hasta el fin de la transacción.

    Lo usan el profesional (agendar o cambiar una atención) y el solicitante (reservar),
    para que dos personas no tomen la misma hora al mismo tiempo."""
    from applications.usuarios.models import Usuario

    Usuario.objects.select_for_update().filter(pk=profesional.pk).first()


def _fuera_de_horario(form, profesional):
    """La hora elegida debe estar dentro de los horarios configurados en "Mi disponibilidad"."""
    from .models import DisponibilidadProfesional

    fecha = form.cleaned_data.get("fecha_atencion")
    hora = form.cleaned_data.get("hora_atencion")
    if not fecha or not hora:
        return False
    horarios = DisponibilidadProfesional.objects.filter(profesional=profesional, activa=True)
    if not horarios.exists():
        form.add_error(None, "Configura tus horarios en Mi disponibilidad antes de agendar atenciones.")
        return True
    hora = hora.replace(second=0, microsecond=0)
    if any(hora in h.bloques() for h in horarios if h.dia_semana == fecha.weekday()):
        return False
    form.add_error(
        "hora_atencion",
        "Esa hora está fuera de tus horarios de atención. Elige una de tus horas libres.",
    )
    return True


def _selector_de_horas(request, profesional, excluir_id=None):
    """Días con horas libres (próximas dos semanas) y el día elegido con ?dia=AAAA-MM-DD."""
    from datetime import date

    from .views_reserva import horas_libres

    dias = horas_libres(profesional, excluir_id=excluir_id)
    try:
        elegido = date.fromisoformat(request.GET.get("dia", ""))
    except ValueError:
        elegido = None
    dia_actual = next((d for d in dias if d["fecha"] == elegido), dias[0] if dias else None)
    return {"dias_libres": dias, "dia_actual": dia_actual}


class _HoraNoDisponible(Exception):
    """La hora elegida ya no se puede usar (fuera de horario o se cruza con otra)."""


def _errores_de(form):
    return " ".join(str(e) for errores in form.errors.values() for e in errores)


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
    asignaciones = list(asignaciones)
    pendientes, agendadas, atendidas = [], [], []
    for a in asignaciones:
        a.cita = a.solicitud.atenciones_activas[0] if a.solicitud.atenciones_activas else None
        a.estado = _estado_cita(a.cita)
        if a.cita is None:
            pendientes.append(a)
        elif a.cita.realizada:
            atendidas.append(a)
        else:
            a.cita.por_confirmar = a.estado == "Por confirmar"
            agendadas.append(a)
    # Orden por urgencia: por confirmar (ya pasaron), agendadas (la más próxima primero)
    # y esperando reserva (la que lleva más tiempo esperando primero).
    agendadas.sort(key=lambda a: (a.cita.fecha_atencion, a.cita.hora_atencion))
    pendientes.sort(key=lambda a: a.solicitud.fecha_hora_recepcion)
    por_confirmar = [a for a in agendadas if a.cita.por_confirmar]
    solo_agendadas = [a for a in agendadas if not a.cita.por_confirmar]
    from django.utils import timezone

    hoy = timezone.localdate()
    for a in solo_agendadas:
        dias = (a.cita.fecha_atencion - hoy).days
        a.cita.cuando = "Hoy" if dias == 0 else "Mañana" if dias == 1 else ""

    return render(
        request,
        "solicitudes/solicitudes_asignadas.html",
        {
            "asignaciones": asignaciones,
            "pendientes": pendientes,
            "agendadas": agendadas,
            "atendidas": atendidas,
            "por_atender": len(pendientes) + len(agendadas),
            "por_confirmar": por_confirmar,
            "solo_agendadas": solo_agendadas,
        },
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

    solicitud = asignacion.solicitud
    atenciones = list(
        Atencion.objects.filter(solicitud=solicitud, profesional=usuario_actual)
        .order_by("-fecha_atencion", "-hora_atencion", "-id_atencion")
    )
    atencion_activa = Atencion.objects.filter(solicitud=solicitud, activa=True).first()
    asignacion_vigente = asignacion.estado_asignacion.lower() == "asignada"

    contexto_horas = _selector_de_horas(request, usuario_actual) if atencion_activa is None else {}

    return render(
        request,
        "solicitudes/detalle_solicitud.html",
        {
            "solicitud": solicitud,
            "atenciones": atenciones,
            "atencion_activa": atencion_activa,
            "cita_agendada": atencion_activa is not None and not atencion_activa.realizada,
            "por_confirmar": (
                atencion_activa is not None
                and not atencion_activa.realizada
                and _ya_ocurrio(atencion_activa)
            ),
            "estado": _estado_cita(atencion_activa),
            **contexto_horas,
            "abrir_agendar": "dia" in request.GET,
            "tipo_sugerido": "Sesión de seguimiento" if atenciones else "Entrevista inicial",
            "tipos_atencion": [
                "Entrevista inicial",
                "Sesión de seguimiento",
                "Orientación familiar",
                "Visita domiciliaria",
                "Atención telefónica",
                "Asesoría legal",
                "Cierre del caso",
            ],
            "puede_registrar": asignacion_vigente and atencion_activa is None,
            "puede_editar": (
                asignacion_vigente
                and atencion_activa is not None
                and atencion_activa.profesional_id == usuario_actual.pk
            ),
        },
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

    if request.method != "POST":
        return redirect("solicitudes:detalle_solicitud", solicitud_id=solicitud.id_solicitud)

    if request.method == "POST":
        form = AtencionForm(request.POST, solicitud=solicitud)
        if form.is_valid():
            try:
                with transaction.atomic():
                    bloquear_agenda(usuario_actual)
                    if _fuera_de_horario(form, usuario_actual) or _hora_ocupada(form, usuario_actual):
                        raise _HoraNoDisponible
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
            except _HoraNoDisponible:
                pass
            except IntegrityError:
                existente = Atencion.objects.filter(solicitud=solicitud, activa=True).first()
                if existente is not None:
                    return redirect(
                        "solicitudes:editar_atencion", atencion_id=existente.id_atencion
                    )
                raise
            else:
                messages.success(request, "La atención quedó agendada.")
                return redirect("solicitudes:detalle_solicitud", solicitud_id=solicitud.id_solicitud)

    messages.error(request, _errores_de(form) or "Revisa los datos de la atención.")
    url = reverse("solicitudes:detalle_solicitud", args=[solicitud.id_solicitud])
    dia = request.POST.get("fecha_atencion", "")
    return redirect(f"{url}?dia={dia}" if dia else url)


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

    if atencion.realizada:
        # Corregir una atención realizada: misma página de siempre, con fecha y hora en el pasado.
        from .forms_atencion import AtencionRealizadaForm

        if request.method == "POST":
            form = AtencionRealizadaForm(request.POST, instance=atencion, solicitud=solicitud)
            if form.is_valid():
                with transaction.atomic():
                    bloquear_agenda(usuario_actual)
                    libre = not _hora_ocupada(form, usuario_actual, excluir_id=atencion.id_atencion)
                    if libre:
                        atencion_editada = form.save(commit=False)
                        atencion_editada.solicitud = solicitud
                        atencion_editada.profesional = usuario_actual
                        atencion_editada.beneficiario = solicitud.beneficiario
                        atencion_editada.save()
                if libre:
                    messages.success(request, "La atención quedó actualizada.")
                    return redirect("solicitudes:historial_atenciones")
        else:
            form = AtencionRealizadaForm(instance=atencion, solicitud=solicitud)
        return render(
            request,
            "solicitudes/editar_atencion.html",
            {"form": form, "solicitud": solicitud, "atencion": atencion, "realizada": True},
        )

    if request.method == "POST":
        form = AtencionForm(request.POST, instance=atencion, solicitud=solicitud)
        if form.is_valid():
            with transaction.atomic():
                bloquear_agenda(usuario_actual)
                libre = not _fuera_de_horario(form, usuario_actual) and not _hora_ocupada(
                    form, usuario_actual, excluir_id=atencion.id_atencion
                )
                if libre:
                    atencion_editada = form.save(commit=False)
                    atencion_editada.solicitud = solicitud
                    atencion_editada.profesional = usuario_actual
                    atencion_editada.beneficiario = solicitud.beneficiario
                    atencion_editada.save()
            if libre:
                messages.success(request, "La fecha y hora de la atención quedaron actualizadas.")
                return redirect("solicitudes:detalle_solicitud", solicitud_id=solicitud.id_solicitud)
    else:
        form = AtencionForm(instance=atencion, solicitud=solicitud)

    return render(
        request,
        "solicitudes/editar_atencion.html",
        {
            "form": form,
            "solicitud": solicitud,
            "atencion": atencion,
            **_selector_de_horas(request, usuario_actual, excluir_id=atencion.id_atencion),
        },
    )


@login_required
def eliminar_atencion(request, atencion_id):
    if request.method != "POST":
        raise PermissionDenied

    usuario_actual, atencion = _obtener_atencion_editable(request, atencion_id)
    atencion.activa = False
    atencion.save(update_fields=["activa"])
    messages.success(request, "La atención quedó anulada. Puedes agendar una nueva.")
    return redirect("solicitudes:detalle_solicitud", solicitud_id=atencion.solicitud_id)


@login_required
def confirmar_atencion(request, atencion_id):
    """El profesional confirma que la atención se realizó (solo cuando ya pasó su fecha y hora)."""
    from django.contrib import messages
    from django.utils import timezone

    if request.method != "POST":
        raise PermissionDenied

    usuario_actual, atencion = _obtener_atencion_editable(request, atencion_id)
    if not atencion.realizada:
        if not _ya_ocurrio(atencion):
            messages.error(request, "Solo puedes confirmar una atención después de su fecha y hora.")
        else:
            atencion.realizada = True
            atencion.fecha_confirmacion = timezone.now()
            atencion.save(update_fields=["realizada", "fecha_confirmacion"])
            messages.success(request, "La atención quedó confirmada como realizada.")
    if request.POST.get("volver") == "lista":
        return redirect("solicitudes:solicitudes_asignadas")
    return redirect("solicitudes:detalle_solicitud", solicitud_id=atencion.solicitud_id)


@login_required
def atencion_no_realizada(request, atencion_id):
    """La fecha pasó y la atención no se hizo (por ejemplo, la persona no llegó).
    Se anula y la persona puede reservar una nueva hora."""
    if request.method != "POST":
        raise PermissionDenied

    usuario_actual, atencion = _obtener_atencion_editable(request, atencion_id)
    if atencion.realizada:
        messages.error(request, "Esta atención ya está confirmada como realizada.")
    elif not _ya_ocurrio(atencion):
        messages.error(request, "Solo puedes marcarla como no realizada después de su fecha y hora.")
    else:
        atencion.activa = False
        atencion.no_realizada = True
        atencion.save(update_fields=["activa", "no_realizada"])
        messages.success(
            request,
            "La atención quedó registrada como no realizada. La persona puede reservar una nueva hora.",
        )
    return redirect("solicitudes:detalle_solicitud", solicitud_id=atencion.solicitud_id)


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
    solicitudes_con_detalle = set(
        AsignacionProfesional.objects.filter(
            profesional=usuario_actual,
            solicitud_id__in=[a.solicitud_id for a in atenciones],
        ).values_list("solicitud_id", flat=True)
    )
    for a in atenciones:
        a.puede_ver_detalle = a.solicitud_id in solicitudes_con_detalle
        a.puede_editar = a.activa and a.solicitud_id in asignaciones_vigentes

    realizadas = [a for a in atenciones if a.activa and a.realizada]
    meses = []
    for a in realizadas:
        clave = a.fecha_atencion.strftime("%Y-%m")
        if clave not in [m["clave"] for m in meses]:
            meses.append({"clave": clave, "fecha": a.fecha_atencion.replace(day=1)})
    mes = request.GET.get("mes", "")
    if mes in [m["clave"] for m in meses]:
        realizadas_mostradas = [a for a in realizadas if a.fecha_atencion.strftime("%Y-%m") == mes]
    else:
        mes = ""
        realizadas_mostradas = realizadas

    return render(
        request,
        "solicitudes/historial_atenciones.html",
        {
            "realizadas": realizadas_mostradas,
            "total_realizadas": len(realizadas),
            "meses": meses,
            "mes": mes,
            "n_por_confirmar": sum(1 for a in atenciones if a.activa and not a.realizada and _ya_ocurrio(a)),
            "anuladas": [a for a in atenciones if not a.activa],
        },
    )


class SolicitudesCoordinadorView(LoginRequiredMixin, ListView):
    model = Solicitud
    template_name = "solicitudes/coordinador_lista.html"
    context_object_name = "solicitudes"
    login_url = "/solicitudes/ingresar/"
    paginate_by = 10

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        if not _es_coordinador_o_admin(request.user):
            raise PermissionDenied

        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        queryset = (
            Solicitud.objects
            .select_related("solicitante", "area")
            .order_by("-fecha_solicitud", "-id")
        )

        return _solicitudes_por_area(
            self.request.user, queryset
        )



class SolicitudesParaAsignarView(SolicitudesCoordinadorView):
    permission_required = (
        "solicitudes.view_solicitud",
        "solicitudes.change_solicitud",
    )

    def get_queryset(self):
        return super().get_queryset().filter(
            estado=Solicitud.Estado.APROBADA, 
            asignacion__isnull=True,
        )


class SolicitudDetalleView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    DetailView,
):
    model = Solicitud
    template_name = "solicitudes/solicitud_detalle.html"
    context_object_name = "solicitud"
    permission_required = "solicitudes.view_solicitud"
    login_url = "/solicitudes/ingresar/"
    http_method_names = ["get", "head", "options"]

    def get_queryset(self):
        queryset = (
            super()
            .get_queryset()
            .select_related(
                "revision__revisado_por",
                "asignacion__profesional__usuario",
                "asignacion__profesional__area",
                "asignacion__asignado_por",
            )
            .prefetch_related("documentos")
        )

        return _solicitudes_por_area(
            self.request.user, queryset
        )


class DocumentoDescargaView(SolicitudDetalleView):
    def get(self, request, *args, **kwargs):
        solicitud = self.get_object()
        documento = get_object_or_404(
            solicitud.documentos,
            pk=kwargs["documento_pk"],
        )

        try:
            archivo = documento.archivo.open("rb")
        except (OSError, ValueError):
            raise Http404("El archivo no está disponible.")

        respuesta = FileResponse(
            archivo,
            as_attachment=True,
            filename=documento.archivo.name.rsplit("/", 1)[-1],
            content_type="application/octet-stream",
        )
        respuesta["Cache-Control"] = "private, no-store"
        return respuesta


class RegistrarRevisionView(SolicitudDetalleView):
    template_name = "solicitudes/registrar_revision.html"
    permission_required = (
        "solicitudes.view_solicitud",
        "solicitudes.change_solicitud",
    )
    http_method_names = ["get", "post", "head", "options"]

    def obtener_formulario(self, datos=None):
        revision = RevisionSolicitud.objects.filter(
            solicitud=self.object
        ).first()

        return RevisionSolicitudForm(
            data=datos,
            instance=revision,
        )

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)

        if "form" not in contexto:
            contexto["form"] = self.obtener_formulario()

        return contexto

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        formulario = self.obtener_formulario(request.POST)

        if formulario.is_valid():
            with transaction.atomic():
                solicitud = get_object_or_404(
                    self.get_queryset().select_for_update(
                        of=("self",)
                    ),
                    pk=self.object.pk,
                )

                RevisionSolicitud.objects.update_or_create(
                    solicitud=solicitud,
                    defaults={
                        "resultado": formulario.cleaned_data["resultado"],
                        "observaciones": formulario.cleaned_data["observaciones"],
                        "revisado_por": request.user,
                    },
                )

                nuevo_estado = formulario.cleaned_data["resultado"]

                if solicitud.estado != nuevo_estado:
                    solicitud.estado = nuevo_estado
                    solicitud.save(update_fields=["estado"])

                    NotificacionSolicitud.objects.create(
                        solicitud=solicitud,
                        destinatario=solicitud.solicitante,
                        estado=nuevo_estado,
                        mensaje=(
                            f"Tu solicitud #{solicitud.pk} "
                            f"cambió de estado a "
                            f"{solicitud.get_estado_display()}."
                        ),
                    )
                    enviar_correo_cambio_estado(solicitud)

            return redirect(
                "solicitudes:solicitud_detalle",
                pk=self.object.pk,
            )

        return self.render_to_response(
            self.get_context_data(form=formulario)
        )


class MisNotificacionesView(LoginRequiredMixin, ListView):
    model = NotificacionSolicitud
    template_name = "solicitudes/mis_notificaciones.html"
    context_object_name = "notificaciones"
    login_url = "/solicitudes/ingresar/"
    http_method_names = ["get", "head", "options"]
    paginate_by = 20

    def get_queryset(self):
        from applications.usuarios.models import Usuario

        usuario = Usuario.objects.filter(
            correo=self.request.user.email
        ).first()

        if usuario is None:
            return NotificacionSolicitud.objects.none()

        return (
            NotificacionSolicitud.objects.filter(
                destinatario=usuario,
                destinatario__estado_cuenta=True,
            )
            .select_related("solicitud")
            .order_by("-fecha_creacion", "-pk")
        )

    def dispatch(self, request, *args, **kwargs):
        respuesta = super().dispatch(request, *args, **kwargs)
        respuesta["Cache-Control"] = "private, no-store"
        return respuesta


class AsignarProfesionalView(SolicitudDetalleView):
    template_name = "solicitudes/asignar_profesional.html"
    permission_required = (
        "solicitudes.view_solicitud",
        "solicitudes.change_solicitud",
    )
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        return super().get_queryset().filter(
            estado=Solicitud.Estado.APROBADA,
        )

    def obtener_formulario(self, datos=None):
        asignacion = AsignacionSolicitud.objects.filter(
            solicitud=self.object,
        ).first()

        return AsignacionSolicitudForm(
            data=datos,
            instance=asignacion,
            solicitud=self.object,
        )

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)

        if "form" not in contexto:
            contexto["form"] = self.obtener_formulario()

        return contexto

    def post(self, request, *args, **kwargs):
        with transaction.atomic():
            self.object = get_object_or_404(
                self.get_queryset().select_for_update(
                    of=("self",)
                ),
                pk=kwargs["pk"],
            )
            formulario = self.obtener_formulario(request.POST)

            if formulario.is_valid():
                profesional_elegido = formulario.cleaned_data[
                    "profesional"
                ]

                profesional = (
                    Profesional.objects.select_for_update()
                    .filter(
                        pk=profesional_elegido.pk,
                        area_id=self.object.area_id,
                        activo=True,
                        usuario__estado_cuenta=True,
                    )
                    .first()
                )

                if profesional is None:
                    formulario.add_error(
                        "profesional",
                        "El profesional ya no está disponible "
                        "para esta área.",
                    )
                else:
                    asignador = Usuario.objects.filter(
                        correo=request.user.email,
                        estado_cuenta=True,
                    ).first()

                    if asignador is None:
                        formulario.add_error(
                            None,
                            "La cuenta debe tener un perfil de usuario asociado.",
                        )
                    else:
                        solicitante = self.object.solicitante
                        if (
                            self.object.beneficiario_registrado is None
                            and self.object.beneficiario.rstrip(" .").casefold() != str(solicitante).rstrip(" .").casefold()
                        ):
                            formulario.add_error(
                                None,
                                "Faltan los datos personales del beneficiario"
                            )
                        else:
                            beneficiario = self.object.beneficiario_registrado

                            if beneficiario is None:
                                try:
                                    beneficiario = _obtener_titular(solicitante)
                                except ValidationError as error:
                                    formulario.add_error(None, error)
                                    return self.render_to_response(
                                        self.get_context_data(form=formulario)
                                    )
                            solicitud_atencion, _ = SolicitudAtencion.objects.get_or_create(
                                solicitud_origen=self.object,
                                defaults={
                                    "solicitante": solicitante,
                                    "beneficiario": beneficiario,
                                    "area": self.object.area,
                                    "motivo_consulta": self.object.motivo,
                                    "antecedentes": self.object.antecedentes,
                                    "fecha_hora_recepcion": self.object.fecha_solicitud,
                                    "estado_actual": self.object.estado,
                                },
                            )
                            if Atencion.objects.filter(
                                solicitud=solicitud_atencion
                            ).exists():
                                formulario.add_error(
                                    None,
                                    "La solicitud ya tiene atenciones registradas.",
                                )
                            else:
                                AsignacionSolicitud.objects.update_or_create(
                                    solicitud=self.object,
                                    defaults={
                                        "profesional": profesional,
                                        "asignado_por": request.user,
                                    },
                                )
                                AsignacionProfesional.objects.update_or_create(
                                    solicitud=solicitud_atencion,
                                    defaults={
                                        "profesional": profesional.usuario,
                                        "asignador": asignador,
                                        "fecha_asignacion": self.object.fecha_solicitud.date(),
                                        "estado_asignacion": "Asignada",
                                    },
                                )

                                return redirect(
                                    "solicitudes:solicitud_detalle",
                                    pk=self.object.pk,
                                )

        return self.render_to_response(
            self.get_context_data(form=formulario)
        )


class ActualizarEstadoView(SolicitudDetalleView):
    template_name = "solicitudes/actualizar_estado.html"
    permission_required = (
        "solicitudes.view_solicitud",
        "solicitudes.change_solicitud",
    )
    http_method_names = ["get", "post", "head", "options"]

    def obtener_formulario(self, datos=None):
        return EstadoSolicitudForm(
            data=datos,
            instance=self.object,
        )

    def get_context_data(self, **kwargs):
        contexto = super().get_context_data(**kwargs)

        if "form" not in contexto:
            contexto["form"] = self.obtener_formulario()

        return contexto

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        formulario = self.obtener_formulario(request.POST)

        if formulario.is_valid():
            nuevo_estado = formulario.cleaned_data["estado"]

            with transaction.atomic():
                solicitud = get_object_or_404(
                    self.get_queryset().select_for_update(of=("self",)),
                    pk=self.object.pk,
                )

                if solicitud.estado != nuevo_estado:
                    solicitud.estado = nuevo_estado
                    solicitud.save(update_fields=["estado"])

                    NotificacionSolicitud.objects.create(
                        solicitud=solicitud,
                        destinatario=solicitud.solicitante,
                        estado=nuevo_estado,
                        mensaje=(
                            f"Tu solicitud #{solicitud.pk} "
                            f"cambió de estado a "
                            f"{solicitud.get_estado_display()}."
                        ),
                    )
                    enviar_correo_cambio_estado(solicitud)

            return redirect(
                "solicitudes:solicitud_detalle",
                pk=solicitud.pk,
            )

        return self.render_to_response(
            self.get_context_data(form=formulario)
        )

@login_required(login_url="/solicitudes/ingresar/")
def mis_solicitudes(request):
    solicitante = get_object_or_404(
        Usuario,
        correo=request.user.email,
        estado_cuenta=True,
        rol__nombre_rol__iexact="Solicitante",
    )

    solicitudes = Solicitud.objects.filter(
        solicitante=solicitante
    ).select_related("area").order_by("-fecha_solicitud")

    return render(
        request,
        "solicitudes/mis_solicitudes.html",
        {"solicitudes": solicitudes},
    )

@login_required(login_url="/solicitudes/ingresar/")
def nueva_solicitud(request):
    from .forms import NuevaSolicitudForm
    from .models import Beneficiario, DocumentoSolicitud

    solicitante = get_object_or_404(
        Usuario,
        correo=request.user.email,
        estado_cuenta=True,
        rol__nombre_rol__iexact="Solicitante",
    )

    if request.method == "POST":
        form = NuevaSolicitudForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            with transaction.atomic():
                solicitud = form.save(commit=False)
                solicitud.solicitante = solicitante
                solicitud.estado = Solicitud.Estado.RECIBIDA

                if form.cleaned_data["tipo_beneficiario"] == "familiar":
                    beneficiario, _ = Beneficiario.objects.get_or_create(
                        rut=form.cleaned_data["rut_familiar"],
                        funcionario_titular=solicitante,
                        defaults={
                            "nombres": form.cleaned_data["nombres_familiar"],
                            "apellidos": form.cleaned_data["apellidos_familiar"],
                            "tipo_beneficiario": "Familiar",
                            "vinculo_funcionario": form.cleaned_data["vinculo_familiar"],
                        },
                    )
                else:
                    try:
                        beneficiario = _obtener_titular(solicitante)
                    except ValidationError as error:
                        form.add_error(None, error)
                        return render(
                            request,
                            "solicitudes/nueva_solicitud.html",
                            {"form": form},
                        )

                solicitud.beneficiario = str(beneficiario)
                solicitud.beneficiario_registrado = beneficiario
                solicitud.save()

                for archivo in form.cleaned_data["archivos"]:
                    DocumentoSolicitud.objects.create(
                        solicitud=solicitud,
                        nombre=archivo.name,
                        archivo=archivo,
                    )

            return redirect(
                "solicitudes:comprobante_solicitud",
                pk=solicitud.pk,
            )
    else:
        form = NuevaSolicitudForm()

    return render(
        request,
        "solicitudes/nueva_solicitud.html",
        {"form": form},
    )


@login_required(login_url="/solicitudes/ingresar/")
def comprobante_solicitud(request, pk):
    solicitante = get_object_or_404(
        Usuario,
        correo=request.user.email,
        estado_cuenta=True,
        rol__nombre_rol__iexact="Solicitante",
    )

    solicitud = get_object_or_404(
        Solicitud.objects.select_related("area"),
        pk=pk,
        solicitante=solicitante,
    )

    return render(
        request,
        "solicitudes/comprobante_solicitud.html",
        {"solicitud": solicitud},
    )


@login_required(login_url="/solicitudes/ingresar/")
def acceso_solicitudes(request):

    if _es_coordinador_o_admin(request.user):
        return redirect("solicitudes:coordinador_lista")

    try:
        _obtener_profesional(request)
        return redirect("solicitudes:solicitudes_asignadas")
    except PermissionDenied:
        pass

    if Usuario.objects.filter(
        correo=request.user.email,
        estado_cuenta=True,
        rol__nombre_rol__iexact="Solicitante",
    ).exists():
        return redirect("solicitudes:mis_solicitudes")

    raise PermissionDenied