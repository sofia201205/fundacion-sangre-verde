from django.urls import path

from . import views

app_name = "solicitudes"

urlpatterns = [
    path("asignadas/", views.solicitudes_asignadas, name="solicitudes_asignadas"),
    path("asignadas/<int:solicitud_id>/", views.detalle_solicitud, name="detalle_solicitud"),
    path(
        "asignadas/<int:solicitud_id>/registrar-atencion/",
        views.registrar_atencion,
        name="registrar_atencion",
    ),
    path(
        "atenciones/<int:atencion_id>/editar/",
        views.editar_atencion,
        name="editar_atencion",
    ),
    path(
        "atenciones/<int:atencion_id>/eliminar/",
        views.eliminar_atencion,
        name="eliminar_atencion",
    ),
    path("historial/", views.historial_atenciones, name="historial_atenciones"),
]