from django.urls import path
from . import views_cuenta

app_name = "cuentas"

urlpatterns = [
    path("login/", views_cuenta.login, name="login"),
    path("registro/", views_cuenta.registro, name="registro"),
    path("perfil/editar/", views_cuenta.editar_perfil, name="editar_perfil"),
    path("perfil/", views_cuenta.perfil, name="perfil"),
]