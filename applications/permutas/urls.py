from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_permutas, name='lista_permutas'),
    path('nueva/', views.crear_solicitud_permuta, name='crear_solicitud_permuta'),
    path('revision/', views.revisar_permutas_admin, name='revisar_permutas_admin'),
    path(
        'documentos/<int:documento_id>/descargar/',
        views.descargar_credencial,
        name='descargar_credencial',
    ),
]