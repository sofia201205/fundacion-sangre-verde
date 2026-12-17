from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("informacion/", views.informacion_institucional, name="informacion_institucional"),
    path("informacion/editar/", views.editar_informacion_institucional, name="editar_informacion_institucional"),
    path("contenidos/", views.contenidos_publicos, name="contenidos_publicos"),
    path("publicaciones/gestionar/", views.gestionar_publicaciones, name="gestionar_publicaciones"),
    path("publicaciones/crear/", views.crear_publicacion, name="crear_publicacion"),
    path("publicaciones/<int:publicacion_id>/editar/", views.editar_publicacion, name="editar_publicacion"),
    path("publicaciones/<int:publicacion_id>/archivar/", views.archivar_publicacion, name="archivar_publicacion"),
    path("publicaciones/<int:publicacion_id>/eliminar/", views.eliminar_publicacion, name="eliminar_publicacion"),
    path("publicaciones/<int:publicacion_id>/aprobar/", views.aprobar_publicacion, name="aprobar_publicacion"),
    path("publicaciones/<int:publicacion_id>/rechazar/", views.rechazar_publicacion, name="rechazar_publicacion"),
    path("haz-tu-aporte/", views.haz_tu_aporte, name="haz_tu_aporte"),
]