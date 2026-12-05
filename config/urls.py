
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Administrador de Django
    path('admin/', admin.site.urls),

    # Módulos del sistema
    path('donaciones/', include('applications.donaciones.urls')),
    path('permutas/', include('applications.permutas.urls')),
    path("usuarios/", include("applications.usuarios.urls")),
    path("solicitudes/", include("applications.solicitudes.urls")),
    path("", include("applications.core.urls")),

    # Módulo de voluntariado
    path(
        'voluntarios/',
        include('applications.voluntarios.urls')
    ),
]
