from django import template

from ..views import _ya_ocurrio
from ..views_reserva import datos_reserva

register = template.Library()


@register.simple_tag
def estado_reserva(solicitud):
    """Estado de la hora de atención de una solicitud, para la lista "Mis solicitudes"."""
    _, asignacion, atencion = datos_reserva(solicitud)
    if atencion is not None:
        if atencion.realizada:
            return {"estado": "realizada", "atencion": atencion}
        if _ya_ocurrio(atencion):
            return {"estado": "por_confirmar", "atencion": atencion}
        return {"estado": "reservada", "atencion": atencion}
    if asignacion is not None:
        return {"estado": "reservar", "atencion": None}
    return {"estado": "sin_asignar", "atencion": None}
