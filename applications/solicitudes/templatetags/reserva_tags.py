from django import template

from ..views_reserva import datos_reserva

register = template.Library()


@register.simple_tag
def estado_reserva(solicitud):
    """Estado de la hora de atención de una solicitud, para la lista "Mis solicitudes"."""
    _, asignacion, atencion = datos_reserva(solicitud)
    if atencion is not None:
        return {"estado": "realizada" if atencion.realizada else "reservada", "atencion": atencion}
    if asignacion is not None:
        return {"estado": "reservar", "atencion": None}
    return {"estado": "sin_asignar", "atencion": None}
