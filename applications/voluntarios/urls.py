
from django.urls import path
from . import views


urlpatterns = [

    # Presentar postulación
    path(
        "postular/",
        views.presentar_postulacion,
        name="presentar_postulacion"
    ),

    # Confirmación de postulación
    path(
        "postulacion-exitosa/",
        views.postulacion_exitosa,
        name="postulacion_exitosa"
    ),

    # Consultar postulaciones
    path(
        "consultar/",
        views.consultar_postulaciones,
        name="consultar_postulaciones"
    ),

    # Evaluar una postulación
    path(
        "evaluar/<int:id_postulacion>/",
        views.evaluar_postulacion,
        name="evaluar_postulacion"
    ),

    # Consultar documentos adjuntos
    path(
        "documento/<int:id_documento>/",
        views.ver_documento_postulacion,
        name="ver_documento_postulacion"
    ),

]
