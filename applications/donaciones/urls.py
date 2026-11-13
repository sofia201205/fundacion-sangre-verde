from django.urls import path
from . import views

urlpatterns = [
    path('aportante-mensual/', views.registrar_aportante_mensual, name='registrar_aportante_mensual'),
    path('cancelar-recordatorio/<uuid:token>/', views.cancelar_recordatorio, name='cancelar_recordatorio'),
]
