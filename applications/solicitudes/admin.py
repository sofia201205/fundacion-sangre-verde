from django.contrib import admin

from .models import (
    AsignacionProfesional,
    Atencion,
    Beneficiario,
    SolicitudAtencion,
    VinculoProfesional,
)

admin.site.register(VinculoProfesional)
admin.site.register(Beneficiario)
admin.site.register(SolicitudAtencion)
admin.site.register(AsignacionProfesional)
admin.site.register(Atencion)
