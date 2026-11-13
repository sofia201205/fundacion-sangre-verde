from django.contrib.auth.views import LoginView
from django.urls import path

from .views import (
    ActualizarEstadoView,
    DocumentoDescargaView,
    RegistrarRevisionView,
    SolicitudDetalleView,
    SolicitudesCoordinadorView,
)

app_name = "solicitudes"

urlpatterns = [
    path(
        "coordinador/",
        SolicitudesCoordinadorView.as_view(),
        name="coordinador_lista",
    ),
    path(
        "ingresar/",
        LoginView.as_view(
            template_name="solicitudes/ingresar.html",
            next_page="solicitudes:coordinador_lista",
        ),
        name="ingresar",
    ),
    path(
        "<int:pk>/",
        SolicitudDetalleView.as_view(),
        name="solicitud_detalle",
    ),
    path(
        "<int:pk>/documentos/<int:documento_pk>/descargar/",
        DocumentoDescargaView.as_view(),
        name="documento_descargar",
    ),
    path(
        "<int:pk>/revision/",
        RegistrarRevisionView.as_view(),
        name="registrar_revision",
    ),
    path(
        "<int:pk>/estado/",
        ActualizarEstadoView.as_view(),
        name="actualizar_estado",
    ),
]