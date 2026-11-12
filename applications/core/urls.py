from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("informacion/", views.informacion_institucional, name="informacion_institucional"),
]