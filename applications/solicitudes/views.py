from django.views.generic import TemplateView


class SolicitudesCoordinadorView(TemplateView):
    template_name = "solicitudes/coordinador_lista.html"