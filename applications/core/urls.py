from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("informacion/", views.informacion_institucional, name="informacion_institucional"),
    path("contenidos/", views.contenidos_publicos, name="contenidos_publicos"),
]