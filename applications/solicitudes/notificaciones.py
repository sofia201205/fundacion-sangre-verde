from functools import partial

from django.core.mail import send_mail
from django.db import transaction


def enviar_correo_cambio_estado(solicitud):
    """Notifica al solicitante después de confirmar el cambio de estado."""

    destinatario = solicitud.solicitante.correo

    if not destinatario:
        return

    asunto = (
        f"Fundación Sangre Verde - "
        f"Actualización de solicitud N.º {solicitud.pk}"
    )

    mensaje = (
        "Estimado/a solicitante:\n\n"
        "Le informamos que su solicitud de atención "
        "ha cambiado de estado.\n\n"
        f"Número de solicitud: {solicitud.pk}\n"
        f"Estado actualizado: {solicitud.get_estado_display()}\n\n"
        "Puede consultar más información ingresando "
        "a la sección Mis solicitudes de la plataforma.\n\n"
        "Atentamente,\n"
        "Fundación Sangre Verde"
    )

    transaction.on_commit(
        partial(
            send_mail,
            subject=asunto,
            message=mensaje,
            from_email=None,
            recipient_list=[destinatario],
            fail_silently=False,
        ),
        robust=True,
    )