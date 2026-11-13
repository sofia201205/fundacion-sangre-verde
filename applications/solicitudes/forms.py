from django import forms

from applications.voluntarios.models import Profesional

from .models import AsignacionSolicitud, Atencion, Beneficiario, RevisionSolicitud, Solicitud


class AtencionForm(forms.ModelForm):
    class Meta:
        model = Atencion
        fields = ["fecha_atencion", "hora_atencion", "beneficiario", "tipo_atencion"]
        labels = {
            "fecha_atencion": "Fecha",
            "hora_atencion": "Hora",
            "beneficiario": "Persona atendida",
            "tipo_atencion": "Tipo de atencion",
        }
        widgets = {
            "fecha_atencion": forms.DateInput(attrs={"type": "date"}),
            "hora_atencion": forms.TimeInput(attrs={"type": "time"}),
        }

    def __init__(self, *args, **kwargs):
        solicitud = kwargs.pop("solicitud", None)
        super().__init__(*args, **kwargs)
        if solicitud is not None:
            self.fields["beneficiario"].queryset = Beneficiario.objects.filter(
                pk=solicitud.beneficiario_id
            )
            self.fields["beneficiario"].empty_label = None
            self.fields["beneficiario"].initial = solicitud.beneficiario
        self.solicitud = solicitud

    def clean_beneficiario(self):
        beneficiario = self.cleaned_data.get("beneficiario")
        if self.solicitud is not None and beneficiario != self.solicitud.beneficiario:
            raise forms.ValidationError(
                "La persona atendida debe corresponder al beneficiario de la solicitud."
            )
        return beneficiario


class EstadoSolicitudForm(forms.ModelForm):
    class Meta:
        model = Solicitud
        fields = ("estado",)
        labels = {
            "estado": "Estado de la solicitud",
        }
        widgets = {
            "estado": forms.Select(),
            "resultado": forms.Select(),
            "observaciones": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Escribe las observaciones de la revisión",
                }
            ),
        }


class AsignacionSolicitudForm(forms.ModelForm):
    class Meta:
        model = AsignacionSolicitud
        fields = ("profesional",)
        labels = {
            "profesional": "Profesional del area",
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


class RevisionSolicitudForm(forms.ModelForm):
    class Meta:
        model = RevisionSolicitud
        fields = ("resultado", "observaciones")
        labels = {
            "resultado": "Resultado",
            "observaciones": "Observaciones",
        }
        widgets = {
            "resultado": forms.Select(
                choices=[("aprobada", "Aprobada"), ("rechazada", "Rechazada")]
            ),
            "observaciones": forms.Textarea(attrs={"rows": 4}),
        }