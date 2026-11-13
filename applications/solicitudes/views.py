from django.contrib.auth.mixins import (
    LoginRequiredMixin,
    PermissionRequiredMixin,
)
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.views.generic import DetailView, ListView

from .models import AccesoSolicitudes, Solicitud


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
        return super().get_queryset().prefetch_related("documentos")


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