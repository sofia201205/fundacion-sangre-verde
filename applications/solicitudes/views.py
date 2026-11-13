from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.db import transaction
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import DetailView, ListView

from applications.voluntarios.models import Profesional

from .forms import (
    AsignacionSolicitudForm,
    EstadoSolicitudForm,
    RevisionSolicitudForm,
)
from .models import (
    AccesoSolicitudes,
    AsignacionSolicitud,
    NotificacionSolicitud,
    RevisionSolicitud,
    Solicitud,
)


class AccesoPorAreaMixin:
    def get_queryset(self):
        solicitudes = (
            super()
            .get_queryset()
            .select_related("solicitante", "area")
        )

        usuario = self.request.user

        if not usuario.is_authenticated:
            return solicitudes.none()

        if usuario.is_superuser:
            return solicitudes

        acceso = AccesoSolicitudes.objects.filter(
            usuario=usuario
        ).first()

        if acceso is None:
            return solicitudes.none()

        if acceso.todas_las_areas:
            return solicitudes

        if acceso.area_id is None:
            return solicitudes.none()

        return solicitudes.filter(area_id=acceso.area_id)

    def dispatch(self, request, *args, **kwargs):
        respuesta = super().dispatch(request, *args, **kwargs)
        respuesta["Cache-Control"] = "private, no-store"
        return respuesta


class SolicitudesCoordinadorView(
    LoginRequiredMixin,
    PermissionRequiredMixin,
    AccesoPorAreaMixin,
    ListView,
):
    model = Solicitud
    template_name = "solicitudes/lista_solicitudes.html"
    context_object_name = "solicitudes"
    permission_required = "solicitudes.view_solicitud"
    login_url = "/solicitudes/ingresar/"
    http_method_names = ["get", "head", "options"]
    ordering = ["-fecha_solicitud"]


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
    AccesoPorAreaMixin,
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
                    self.get_queryset().select_for_update(
                        of=("self",)
                    ),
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
                            f"Tu solicitud N.º {solicitud.pk} "
                            f"cambió de estado a "
                            f"{solicitud.get_estado_display()}."
                        ),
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
        return (
            NotificacionSolicitud.objects.filter(
                destinatario__cuenta=self.request.user,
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
                    Profesional.objects.select_for_update(
                        of=("self",)
                    )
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