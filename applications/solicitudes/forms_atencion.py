from datetime import datetime

from django import forms
from django.utils import timezone

from .forms import AtencionForm


class AtencionRealizadaForm(AtencionForm):
    """Corregir una atención que ya se realizó: su fecha y hora deben estar en el pasado."""

    def clean(self):
        datos = forms.ModelForm.clean(self)
        fecha = datos.get("fecha_atencion")
        hora = datos.get("hora_atencion")
        if fecha and hora:
            if datetime.combine(fecha, hora) > timezone.localtime().replace(tzinfo=None):
                self.add_error("hora_atencion", "Una atención realizada no puede tener fecha u hora futura.")
        return datos
