from django.urls import path
from . import views

app_name = "usuarios"

urlpatterns = [
    path("", views.lista_usuarios, name="lista_usuarios"),
    path("crear/", views.crear_usuario, name="crear_usuario"),
    path("registro/", views.registrar_cuenta, name="registrar_cuenta"),
    path("editar/<int:usuario_id>/", views.editar_usuario, name="editar_usuario"),
    path("deshabilitar/<int:usuario_id>/", views.deshabilitar_usuario, name="deshabilitar_usuario"),
    path("habilitar/<int:usuario_id>/", views.habilitar_usuario, name="habilitar_usuario"),
    path("perfil/", views.perfil_usuario, name="perfil_usuario"),
    path("perfil/editar/", views.editar_perfil_usuario, name="editar_perfil_usuario"),

]