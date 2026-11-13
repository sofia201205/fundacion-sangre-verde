from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from .views import (
    ActualizarEstadoView,
    AsignarProfesionalView,
    DocumentoDescargaView,
    MisNotificacionesView,
    RegistrarRevisionView,
    SolicitudDetalleView,
    SolicitudesCoordinadorView,
    SolicitudesParaAsignarView,
    solicitudes_asignadas,
    detalle_solicitud,
    registrar_atencion,
    editar_atencion,
    historial_atenciones,
)

app_name = "solicitudes"

urlpatterns = [
    path("coordinador/", SolicitudesCoordinadorView.as_view(), name="coordinador_lista"),
    path("asignadas/", solicitudes_asignadas, name="solicitudes_asignadas"),
    path("asignadas/<int:solicitud_id>/", detalle_solicitud, name="detalle_solicitud"),
    path(
        "asignadas/<int:solicitud_id>/registrar-atencion/",
        registrar_atencion,
        name="registrar_atencion",
    ),
    path(
        "atenciones/<int:atencion_id>/editar/",
        editar_atencion,
        name="editar_atencion",
    ),
    path("historial/", historial_atenciones, name="historial_atenciones"),
    path("ingresar/", LoginView.as_view(template_name="solicitudes/ingresar.html", next_page="solicitudes:coordinador_lista"), name="ingresar"),
    path("salir/", LogoutView.as_view(next_page="core:inicio"), name="salir"),
    path("mis-notificaciones/", MisNotificacionesView.as_view(), name="mis_notificaciones"),
    path("para-asignar/", SolicitudesParaAsignarView.as_view(), name="para_asignar"),
    path("<int:pk>/", SolicitudDetalleView.as_view(), name="solicitud_detalle"),
    path("<int:pk>/documentos/<int:documento_pk>/descargar/", DocumentoDescargaView.as_view(), name="documento_descargar"),
    path("<int:pk>/revision/", RegistrarRevisionView.as_view(), name="registrar_revision"),
    path("<int:pk>/estado/", ActualizarEstadoView.as_view(), name="actualizar_estado"),
    path("<int:pk>/asignar/", AsignarProfesionalView.as_view(), name="asignar_profesional"),
]