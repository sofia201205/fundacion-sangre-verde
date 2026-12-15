from django import forms
from django.contrib import admin

from .models import (
    AsignacionProfesional,
    Atencion,
    Beneficiario,
    SolicitudAtencion,
    VinculoProfesional,
)
from .validadores import normalizar_rut_beneficiario


class BeneficiarioAdminForm(forms.ModelForm):
    class Meta:
        model = Beneficiario
        fields = "__all__"

    def clean_rut(self):
        rut = self.cleaned_data["rut"]
        return normalizar_rut_beneficiario(rut)


@admin.register(Beneficiario)
class BeneficiarioAdmin(admin.ModelAdmin):
    form = BeneficiarioAdminForm


admin.site.register(VinculoProfesional)
admin.site.register(SolicitudAtencion)
admin.site.register(AsignacionProfesional)
admin.site.register(Atencion)