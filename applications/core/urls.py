from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("informacion/", views.informacion_institucional, name="informacion_institucional"),
    path("informacion/editar/", views.editar_informacion_institucional, name="editar_informacion_institucional"),
    path("contenidos/", views.contenidos_publicos, name="contenidos_publicos"),
    path("haz-tu-aporte/", views.haz_tu_aporte, name="haz_tu_aporte"),
]