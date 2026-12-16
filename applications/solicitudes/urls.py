from django.contrib.auth.views import (
    LogoutView,
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetCompleteView,
)
from django.urls import path
from .views_reserva import reservar_hora
from .views_disponibilidad import eliminar_disponibilidad, mi_disponibilidad
from .views import (
    atencion_no_realizada,
    LoginPorRolView,
    RecuperarContrasenaConfirmView,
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
    eliminar_atencion,
    confirmar_atencion,
    historial_atenciones,
    mis_solicitudes,
    nueva_solicitud,
    comprobante_solicitud,
    acceso_solicitudes,
)

app_name = "solicitudes"

urlpatterns = [
    path("", acceso_solicitudes, name="acceso_solicitudes"),
    path("mis-solicitudes/", mis_solicitudes, name="mis_solicitudes"),
    path("nueva/", nueva_solicitud, name="nueva_solicitud"),
    path(
        "comprobante/<int:pk>/",
        comprobante_solicitud,
        name="comprobante_solicitud",
    ),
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
    path(
        "atenciones/<int:atencion_id>/eliminar/",
        eliminar_atencion,
        name="eliminar_atencion",
    ),
    path(
        "atenciones/<int:atencion_id>/confirmar/",
        confirmar_atencion,
        name="confirmar_atencion",
    ),
    path(
        "atenciones/<int:atencion_id>/no-realizada/",
        atencion_no_realizada,
        name="atencion_no_realizada",
    ),
    path("disponibilidad/", mi_disponibilidad, name="mi_disponibilidad"),
    path(
        "disponibilidad/<int:disponibilidad_id>/eliminar/",
        eliminar_disponibilidad,
        name="eliminar_disponibilidad",
    ),
    path("historial/", historial_atenciones, name="historial_atenciones"),
    path("ingresar/", LoginPorRolView.as_view(), name="ingresar"),

    # Recuperacion de contrasena
    path(
        "recuperar-contrasena/",
        PasswordResetView.as_view(
            template_name="solicitudes/recuperar_contrasena.html",
            email_template_name="solicitudes/recuperar_contrasena_email.html",
            success_url="/solicitudes/recuperar-contrasena/enviado/",
        ),
        name="password_reset",
    ),
    path(
        "recuperar-contrasena/enviado/",
        PasswordResetDoneView.as_view(
            template_name="solicitudes/recuperar_contrasena_enviado.html",
        ),
        name="password_reset_done",
    ),
    path(
        "recuperar-contrasena/<uidb64>/<token>/",
        RecuperarContrasenaConfirmView.as_view(
            template_name="solicitudes/nueva_contrasena.html",
            success_url="/solicitudes/recuperar-contrasena/completado/",
        ),
        name="password_reset_confirm",
    ),
    path(
        "recuperar-contrasena/completado/",
        PasswordResetCompleteView.as_view(
            template_name="solicitudes/contrasena_actualizada.html",
        ),
        name="password_reset_complete",
    ),

    path("salir/", LogoutView.as_view(next_page="core:inicio"), name="salir"),
    path("mis-notificaciones/", MisNotificacionesView.as_view(), name="mis_notificaciones"),
    path("para-asignar/", SolicitudesParaAsignarView.as_view(), name="para_asignar"),
    path("<int:pk>/reservar-hora/", reservar_hora, name="reservar_hora"),
    path("<int:pk>/", SolicitudDetalleView.as_view(), name="solicitud_detalle"),
    path("<int:pk>/documentos/<int:documento_pk>/descargar/", DocumentoDescargaView.as_view(), name="documento_descargar"),
    path("<int:pk>/revision/", RegistrarRevisionView.as_view(), name="registrar_revision"),
    path("<int:pk>/estado/", ActualizarEstadoView.as_view(), name="actualizar_estado"),
    path("<int:pk>/asignar/", AsignarProfesionalView.as_view(), name="asignar_profesional"),
]
