from django import forms

from applications.voluntarios.models import Profesional

from .models import AsignacionSolicitud, RevisionSolicitud, Solicitud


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


class AsignacionSolicitudForm(forms.ModelForm):
    class Meta:
        model = AsignacionSolicitud
        fields = ("profesional",)
        labels = {
            "profesional": "Profesional del área",
        }
        widgets = {
            "profesional": forms.Select(),
        }

    def __init__(self, *args, solicitud, **kwargs):
        super().__init__(*args, **kwargs)
        self.solicitud = solicitud

        self.fields["profesional"].queryset = (
            Profesional.objects.filter(
                area_id=solicitud.area_id,
                activo=True,
                usuario__estado_cuenta=True,
                area__estado_area=True,
            )
            .select_related("usuario", "area")
            .order_by("usuario__nombres", "usuario__apellidos")
        )
        self.fields["profesional"].empty_label = (
            "Selecciona un profesional"
        )

    def clean(self):
        datos = super().clean()

        if self.solicitud.estado != Solicitud.Estado.APROBADA:
            raise forms.ValidationError(
                "Solo se pueden asignar solicitudes aprobadas."
            )

        return datos