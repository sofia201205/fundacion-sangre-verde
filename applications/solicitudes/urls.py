from django.urls import path
from . import views

app_name = "solicitudes"

urlpatterns = [
    path("", views.solicitud_atencion, name="solicitud_atencion"),
]