from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import DetailView, ListView, TemplateView
from django.views.generic.edit import FormMixin
from django.http import Http404, FileResponse
from django.contrib.auth import get_user_model
from django.contrib.auth.views import LoginView
from django.urls import reverse

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from applications.voluntarios.models import Profesional
from applications.usuarios.models import Usuario

from .forms import AtencionForm, AsignacionSolicitudForm, EstadoSolicitudForm, RevisionSolicitudForm
from .models import AsignacionProfesional, Atencion, Beneficiario, NotificacionSolicitud, SolicitudAtencion, VinculoProfesional, Solicitud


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


class SolicitudesCoordinadorView(LoginRequiredMixin, ListView):
    model = Solicitud
    template_name = "solicitudes/coordinador_lista.html"
    context_object_name = "solicitudes"
    login_url = "/solicitudes/ingresar/"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()

        if not _es_coordinador_o_admin(request.user):
            raise PermissionDenied

        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return (
            Solicitud.objects
            .select_related("solicitante", "area")
            .order_by("-fecha_solicitud", "-id")
        )



class SolicitudesParaAsignarView(SolicitudesCoordinadorView):
    permission_required = (
        "solicitudes.view_solicitud",
        "solicitudes.change_solicitud",
    )

    def get_queryset(self):
        return super().get_queryset().filter(
            estado=Solicitud.Estado.APROBADA,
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
        return (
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
                        "observaciones": formulario.cleaned_data[
                            "observaciones"
                        ],
                        "revisado_por": request.user,
                    },
                )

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
                        area__estado_area=True,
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
                    AsignacionSolicitud.objects.update_or_create(
                        solicitud=self.object,
                        defaults={
                            "profesional": profesional,
                            "asignado_por": request.user,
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
            solicitud = formulario.save(commit=False)
            solicitud.save(update_fields=["estado"])

            return redirect(
                "solicitudes:solicitud_detalle",
                pk=solicitud.pk,
            )

        return self.render_to_response(
            self.get_context_data(form=formulario)
        )