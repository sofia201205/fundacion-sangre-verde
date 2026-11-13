
from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    # Administrador de Django
    path('admin/', admin.site.urls),

    # Módulo de voluntariado
    path(
        'voluntarios/',
        include('applications.voluntarios.urls')
    ),
]


