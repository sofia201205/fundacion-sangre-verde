from django.urls import path
from . import views

app_name = "usuarios"

urlpatterns = [
    path("", views.lista_usuarios, name="lista_usuarios"),
    path("crear/", views.crear_usuario, name="crear_usuario"),
    path("editar/<int:usuario_id>/", views.editar_usuario, name="editar_usuario"),
    path("deshabilitar/<int:usuario_id>/", views.deshabilitar_usuario, name="deshabilitar_usuario"),
]