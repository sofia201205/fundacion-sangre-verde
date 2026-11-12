from django.urls import path
from .views import SolicitudesCoordinadorView

app_name = "solicitudes"

urlpatterns = [
    path(
        "coordinador/",
        SolicitudesCoordinadorView.as_view(),
        name="coordinador_lista",
    ),
]