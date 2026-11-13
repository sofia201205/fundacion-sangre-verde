from django import forms

from .models import RevisionSolicitud, Solicitud


class RevisionSolicitudForm(forms.ModelForm):
    class Meta:
        model = RevisionSolicitud
        fields = ("resultado", "observaciones")
        labels = {
            "resultado": "Resultado de la revisión",
            "observaciones": "Observaciones",
        }
        widgets = {
            "resultado": forms.Select(),
            "observaciones": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Escribe las observaciones de la revisión",
                }
            ),
        }


class EstadoSolicitudForm(forms.ModelForm):
    class Meta:
        model = Solicitud
        fields = ("estado",)
        labels = {
            "estado": "Estado de la solicitud",
        }
        widgets = {
            "estado": forms.Select(),
        }