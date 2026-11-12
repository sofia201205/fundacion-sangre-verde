from django.urls import path
from .views import SolicitudesCoordinadorView, solicitudes_asignadas, detalle_solicitud, registrar_atencion, editar_atencion, historial_atenciones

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
]